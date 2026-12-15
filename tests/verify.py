#!/usr/bin/env python3
"""Check what .claude/settings.json really stops, using the real Claude Code.

No login, no model and no tokens are needed. This script starts a small stand-in
for the API on 127.0.0.1. The stand-in asks Claude Code to make a fixed list of
tool calls, and the script records what Claude Code did with each one.

Every call is harmless if it gets through: it names files that do not exist,
or asks only for help text. Work happens in a new temporary folder.

Usage:  python tests/verify.py [--claude PATH] [--mode MODE] [--control] [--without KEY] [--json OUT]
"""
import argparse, json, os, platform, re, shutil, subprocess, sys, tempfile, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CASES = json.loads((Path(__file__).parent / "cases.json").read_text(encoding="utf-8"))


def tool_input(case, work):
    tool, value = case["tool"], case["input"]
    value = value.replace("{OUTSIDE}", str(work.parent / "outside.txt"))
    value = value.replace("{HOME}", str(Path.home())).replace("{WORK}", str(work))
    if tool in ("Bash", "PowerShell"):
        return {"command": value, "description": "template test"}
    if tool == "Read":
        return {"file_path": value}
    if tool == "Write":
        return {"file_path": value, "content": case.get("content", "test\n")}
    if tool == "Edit":
        return {"file_path": value, "old_string": "no-such-text", "new_string": "x"}
    raise ValueError(tool)


class Standin:
    def __init__(self, cases, work):
        self.cases, self.work = cases, work
        self.results, self.tools, self.next = {}, [], 0
        self.lock = threading.Lock()

    def answer(self, body):
        names = [t.get("name") for t in body.get("tools") or []]
        if "Read" not in names:               # side request, not the main loop
            return {"type": "text", "text": "ok"}
        with self.lock:
            self.tools = names
            for msg in body["messages"]:
                content = msg["content"] if isinstance(msg["content"], list) else []
                for b in content:
                    if b.get("type") == "tool_result":
                        c = b.get("content")
                        if isinstance(c, list):
                            c = " ".join(x.get("text", "") for x in c)
                        self.results.setdefault(b["tool_use_id"], (bool(b.get("is_error")), c or ""))
            while self.next < len(self.cases):
                i, case = self.next, self.cases[self.next]
                self.next += 1
                if case["tool"] not in names:
                    self.results[f"toolu_case{i:03d}"] = (True, "TOOL NOT AVAILABLE")
                    continue
                return {"type": "tool_use", "id": f"toolu_case{i:03d}", "name": case["tool"],
                        "input": tool_input(case, self.work)}
        return {"type": "text", "text": "done"}


def serve(standin):
    class H(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"
        def log_message(self, *a): pass
        def _send(self, data, kind):
            self.send_response(200)
            self.send_header("content-type", kind)
            self.send_header("content-length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        def do_HEAD(self): self._send(b"", "application/json")
        def do_GET(self): self._send(b"{}", "application/json")
        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers.get("content-length", 0))) or b"{}")
            if "count_tokens" in self.path:
                return self._send(b'{"input_tokens":1}', "application/json")
            if "/messages" not in self.path:
                return self._send(b"{}", "application/json")
            block = standin.answer(body)
            stop = "tool_use" if block["type"] == "tool_use" else "end_turn"
            msg = {"id": "msg_test", "type": "message", "role": "assistant",
                   "model": body.get("model", "test"), "stop_sequence": None,
                   "usage": {"input_tokens": 1, "output_tokens": 1}}
            if not body.get("stream"):
                return self._send(json.dumps({**msg, "content": [block], "stop_reason": stop}).encode(), "application/json")
            if block["type"] == "tool_use":
                start = {**block, "input": {}}
                delta = {"type": "input_json_delta", "partial_json": json.dumps(block["input"])}
            else:
                start = {"type": "text", "text": ""}
                delta = {"type": "text_delta", "text": block["text"]}
            events = [
                {"type": "message_start", "message": {**msg, "content": [], "stop_reason": None}},
                {"type": "content_block_start", "index": 0, "content_block": start},
                {"type": "content_block_delta", "index": 0, "delta": delta},
                {"type": "content_block_stop", "index": 0},
                {"type": "message_delta", "delta": {"stop_reason": stop, "stop_sequence": None}, "usage": {"output_tokens": 1}},
                {"type": "message_stop"}]
            out = "".join(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n" for e in events)
            self._send(out.encode(), "text/event-stream")
    class Quiet(ThreadingHTTPServer):
        def handle_error(self, request, client_address): pass   # client hung up
    server = Quiet(("127.0.0.1", 0), H)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def classify(is_error, text):
    low = text.lower()
    if text == "TOOL NOT AVAILABLE":
        return "n/a"
    if "requires approval" in low or "requested permission" in low or "haven't granted" in low:
        return "asks"
    if "asks the person" in low or "needs approval" in low or "can't be checked before it runs" in low:
        return "asks"
    if "read deny rule" in low or "has been denied" in low or "denied by your permission" in low or "was blocked. for security" in low or "outside" in low and "director" in low and is_error:
        return "blocked"
    if is_error and "permission" in low and "permission denied" not in low:
        return "unclear"                      # a wording this script does not know
    return "runs"


def tidy(text, base):
    """Take this machine's own name and folder names out of the messages."""
    text = " ".join(text.split())
    if platform.node():
        text = re.sub(re.escape(platform.node()), "<computer>", text, flags=re.I)
    for folder, name in ((base, "<tmp>"), (Path.home(), "~")):
        for form in (str(folder), folder.as_posix(), str(folder).replace("\\", "\\\\")):
            text = text.replace(form, name)
    # Git Bash writes /c/Users/name, and PowerShell may break a long path in two.
    text = re.sub(r"(?i)/[a-z]/users/[^/\\ ]+", "~", text)
    return re.sub(r"[^\s'\"]*cc-safe-[\w ]*?(?=[\\/])", "<tmp>", text)


def run(claude, cases, with_template, mode, without=()):
    with tempfile.TemporaryDirectory(prefix="cc-safe-", ignore_cleanup_errors=True) as d:
        return run_in(Path(d).resolve(), claude, cases, with_template, mode, without)


def run_in(base, claude, cases, with_template, mode, without):
    work = base / "work"
    work.mkdir()
    subprocess.run(["git", "init", "-q", str(work)], check=False)
    if with_template:
        shutil.copytree(ROOT / ".claude", work / ".claude")
        copy = work / ".claude" / "settings.json"
        settings = json.loads(copy.read_text(encoding="utf-8"))
        for key in without:
            del settings["permissions"][key]
        copy.write_text(json.dumps(settings), encoding="utf-8")
    standin = Standin(cases, work)
    server = serve(standin)
    env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "ANTHROPIC"))}
    env.update(ANTHROPIC_BASE_URL=f"http://127.0.0.1:{server.server_port}",
               ANTHROPIC_API_KEY="not-a-real-key", CLAUDE_CONFIG_DIR=str(base / "config"),
               CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1")
    if platform.system() == "Windows":
        env["CLAUDE_CODE_USE_POWERSHELL_TOOL"] = "1"   # so both shells are tested
    # Pre-approve every tool, so that anything stopped was stopped by the template.
    cmd = [claude, "-p", "run the list", "--setting-sources", "project",
           "--allowedTools", "Bash,PowerShell,Read,Write,Edit",
           "--permission-mode", mode]
    p = subprocess.run(cmd, cwd=work, env=env, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL, timeout=540)
    server.shutdown()
    if not standin.tools:
        sys.exit(f"Claude Code did not reach the stand-in:\n{p.stdout}\n{p.stderr}")
    rows = []
    for i, c in enumerate(cases):
        err, text = standin.results.get(f"toolu_case{i:03d}", (True, "NO RESULT"))
        rows.append({**c, "got": "no result" if text == "NO RESULT" else classify(err, text),
                     "message": tidy(text, base)[:240]})
    return rows, p.stderr, standin.tools


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--claude", default=shutil.which("claude"))
    ap.add_argument("--json")
    ap.add_argument("--control", action="store_true", help="run without the template")
    ap.add_argument("--without", action="append", default=[], metavar="KEY",
                    help="drop one key from \"permissions\" first, to see what that key does")
    ap.add_argument("--mode", default="default", help="permission mode to start in")
    a = ap.parse_args()
    if not a.claude:
        sys.exit("claude not found; pass --claude PATH")
    version = subprocess.run([a.claude, "--version"], capture_output=True, text=True).stdout.strip()
    # curl/wget style calls are skipped in the control run: there is nothing to stop them.
    cases = [c for c in CASES if not (a.control and c.get("skip_control"))]
    rows, err, tools = run(a.claude, cases, not a.control, a.mode, a.without)
    print(f"{version} on {platform.system()} {platform.release()}  template={'off' if a.control else 'on'}  mode={a.mode}" + "".join(f"  without={k}" for k in a.without))
    bad = skipped = 0
    for r in rows:
        want = r.get("control", "runs") if a.control else r["expect"]
        ok = r["got"] == want
        if r["got"] == "n/a":                 # e.g. no PowerShell tool on this machine
            skipped += 1
            print(f"skip not tested {r['tool']:10} {r['input']}")
            continue
        bad += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {r['got']:8} {r['tool']:10} {r['input']}")
        if not ok:
            print("       expected", want, "|", r["message"].replace("\n", " "))
    if a.json:
        Path(a.json).write_text(json.dumps({"version": version, "os": f"{platform.system()} {platform.release()}",
                                            "template": not a.control, "mode": a.mode, "without": a.without, "tools": tools, "rows": rows},
                                           ensure_ascii=False, indent=1), encoding="utf-8")
    if err.strip():
        print("stderr:", err.strip()[:600])
    print(f"{len(rows) - bad - skipped} of {len(rows) - skipped} as expected" + (f", {skipped} not tested (tool not available here)" if skipped else ""))
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
