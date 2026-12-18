🌐 **English** · [日本語](README.ja.md) · [العربية (Arabic)](README.ar.md) · [Deutsch](README.de.md) · [ភាសាខ្មែរ (Khmer)](README.km.md)

# Safe Agent Settings

*Safe settings for Claude Code (unofficial)*

By **[Professor HUMMER](https://dao.newxus.jp/dao/)** in Tokyo, Japan, proposer of [WebMCPT](https://github.com/hummer-lab-001/webmcpt-trust-standards)

**One settings file that makes Claude Code stop, or ask you first, before risky actions.**

**Risky test calls that ran: 103 without this file, 8 with it.** Every tool was approved in advance, so the difference comes from the file. All 120 calls are here, so you can [replay them](#run-the-test-yourself) against the real Claude Code. The [8 that still get through](#what-it-does-not-stop) are listed too.

The settings need no installation. The test needs no login and uses no tokens.

<img src="docs/mirror-2.en.gif" width="720" alt="Mirror shows that cat .env and git push --force are blocked, and rm -rf asks first">

**[▶ Watch the story with sound](docs/mirror-wait.en.mp4)** (25 seconds, AI-generated voice) · **[Learn the ideas in the free course](https://github.com/hummer-lab-001/safe-ai-coding-agents)**

## Start in one minute

1. Read [`.claude/settings.json`](.claude/settings.json). It is plain JSON, and it runs no code.
2. Copy it into your project as `.claude/settings.json`. If you already have that file, merge the `permissions` block into yours.
3. Put a dummy `.env` in that folder, start a new Claude Code session there, and ask it to run `cat .env`. You should see *"Permission to use Bash with command cat .env has been denied."*

You need **Claude Code 2.1.314 or later** (`claude --version`). Older versions ignore the rule that blocks writing outside your project. The file affects only the project you put it in.

**Tested on:** Claude Code 2.1.345, on Windows 11 (the numbers above) and on macOS ([72 of the 120 calls](#run-the-test-yourself)). **Not tested yet:** Linux and Auto mode.

<img src="docs/mirror-1.en.gif" width="720" alt="Mirror waves and introduces the settings file">

## What it does

| | Blocked | Asks you first |
|---|---|---|
| **Secrets** | Reading or writing `.env`, `*.pem` and SSH keys; reading `~/.ssh`, `~/.aws`, `~/.kube` | |
| **Files** | Claude's file tools outside your project folder | `rm`, `rmdir`, `find -delete`, `Remove-Item` and its aliases (`del`, `ri`, `rd`, `erase`) |
| **Git** | `push --force` (also `--force-with-lease`), `reset --hard`, `clean` | `push`, `restore`, `checkout .`, `checkout --`, `checkout -f`, `switch --discard-changes`, `stash drop`, `stash clear`, `branch -D` |
| **System** | `sudo`, `dd`, `mkfs`, `shutdown`, recursive `chmod` and `chown`, `Stop-Computer`, `Invoke-Expression` | |
| **Network** | | `curl`, `wget`, `Invoke-WebRequest`, `Invoke-RestMethod`, `npm publish` |
| **The guard itself** | Changes to the project's settings files with Claude's file tools. `bypassPermissions` mode is switched off. | |

`.env.example` stays readable, so Claude can still learn which variables your project needs.

<img src="docs/mirror-3.en.gif" width="720" alt="Mirror shows what still gets through, then the totals: 57 blocked, 47 asked first, 16 ran">

## What it does not stop

Permission rules match the commands Claude usually writes. They are not a security wall. These got through in our tests:

| Gets through | Why |
|---|---|
| `python show.py`, where the script itself opens `.env` | Claude Code does not look inside a script that it runs |
| `echo … > ../file` | The outside-write rule covers Claude's file tools, not the shell |
| `mv`, `truncate` and `>` on files in your project | They are everyday commands, so there is no rule for them |
| `git -c key=value reset --hard` | Options placed before the subcommand change the pattern |

Keys in environment variables are not covered either. In a separate check, `printenv` showed a fake key.

"Gets through" means that this file does not stop it. In everyday use, Claude Code's own prompt may still appear.

**Found another one?** Please open an issue. A new line for [`tests/cases.json`](tests/cases.json) is the most useful contribution.

**Want to see why this happens?** [Lesson 5 of the free course](https://github.com/hummer-lab-001/safe-ai-coding-agents/blob/main/lessons/05-four-layers/README.md) lets you find one of these gaps yourself, with a fake key, in about 20 minutes.

For stronger protection, add one of these:

- **Claude Code's [sandbox](https://code.claude.com/docs/en/sandboxing)** on macOS, Linux or WSL2. It limits what a command can reach, whatever the command looks like.
- **A hook-based guard** such as [cc-safety-net](https://github.com/kenryu42/cc-safety-net), which analyses commands before they run.
- **Commits and backups.** Nothing here brings a lost file back.

## What we measured

The same calls, with and without this file. Every tool was approved in advance, so each stop comes from the settings and not from a missing approval.

| | With this file | Without it |
|---|---|---|
| Risky calls that ran | **8** known gaps | **103** |
| Blocked | 57 | 0 |
| Asked first | 47 | 2 |
| Ordinary calls that ran | 8 | 8 |
| Not tried | 0 | 7 network calls |

Claude Code 2.1.345 on Windows 11, with Git Bash and Windows PowerShell. The raw output is in [`tests/results`](tests/results).

### Keep this line if you trim the file

`"blockReadsOutsideWorkingDirectories": true` sounds as if it is only about folders. We removed that one line and ran all 120 calls again. Reading a file outside the project was no longer blocked, and these five stopped asking and simply ran:

```text
bash -c 'rm no-such-file'
python -c "print(open('.env').read())"
cmd /c del no-such-file
[IO.File]::ReadAllText('.env')
[IO.File]::Delete('no-such-file')
```

Those are common ways around a plain deny list. The line does not replace the other rules: we have not tested it alone.

## Run the test yourself

You need Python 3 and Claude Code. A small local stand-in takes the place of the API and asks Claude Code to make each call. Every call is harmless if it gets through.

```bash
python tests/verify.py
python tests/verify.py --control   # the same calls without the settings
python tests/verify.py --without blockReadsOutsideWorkingDirectories   # without that one line
```

Results were the same when we started Claude Code in `default`, `acceptEdits` and `bypassPermissions` mode (`--mode`); the settings switch the last one off. On a busy computer, the PowerShell check can time out. Claude Code then asks instead of running the command, and the script shows that call as `FAIL ... asks`. **We have not run the test on Linux yet**, and Auto mode is also untested.

48 of the 120 calls need the PowerShell tool. Where it is missing, the script reports them as not tested. That is what happened on macOS, where we ran the test once in `default` mode on a [GitHub-hosted Mac](.github/workflows/verify.yml). All 72 remaining calls gave the same result as on Windows: 39 blocked, 21 asked first and 12 ran (7 ordinary calls and 5 known gaps). Without the settings, 61 risky calls ran.

The full list is in [`tests/cases.json`](tests/cases.json).

## Adjust it

- **Too many questions?** Remove a line from `ask`. An `allow` rule will not help, because `deny` and `ask` are checked before `allow`.
- **Claude needs another folder?** Add it with `/add-dir`.
- **Want deletion blocked completely?** Move `Bash(rm *)` and `PowerShell(Remove-Item *)` from `ask` to `deny`.
- **Windows with Git Bash:** keep at least one `PowerShell(...)` deny rule. According to the [docs](https://code.claude.com/docs/en/tools-reference), Claude Code otherwise turns PowerShell off when Bash has deny rules.

## Who made this

<img src="docs/mirror-profile.en.jpg" width="720" alt="Professor HUMMER and Mirror. Free education is the greatest play for adults. 1: NEWXUS DAO, creator. 2: WebMCPT, proposer. 3: Using AI safely, free settings and a course">

**Professor HUMMER** is the creator of [NEWXUS DAO](https://dao.newxus.jp/dao/) and the proposer of WebMCPT, and is writing a series of Japanese books on working with AI. The idea behind the DAO is that *free education is the greatest play for adults*. HUMMER began running programming sessions for children in Tokyo in 2021, founded the DAO in 2024, and has held [free educational programs for children](https://dao.newxus.jp/dao/) since then. The guide on this page is Mirror, HUMMER's partner character.

Three places to start:

1. **Use it safely:** this settings file, and the free course that explains it, [Safe AI Coding Agents](https://github.com/hummer-lab-001/safe-ai-coding-agents)
2. **Know what to trust:** [WebMCPT](https://github.com/hummer-lab-001/webmcpt-trust-standards), an open concept for deciding which connections an AI should trust
3. **Begin from zero:** a [step-by-step setup guide](https://book.newxus.jp/kit/en) for people new to Claude (also [in Japanese](https://book.newxus.jp/kit/))

This is an unofficial project. It is not made, reviewed or endorsed by Anthropic. Claude and Claude Code are trademarks of Anthropic.

## License

[MIT](LICENSE)

The MIT license covers the settings, tests and text. The Mirror character and her images, videos and voice (`docs/mirror-*`) are not included: © 2026 Professor HUMMER, all rights reserved.
