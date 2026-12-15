🌐 [English (full version)](README.md) · **日本語** · [العربية (Arabic)](README.ar.md) · [Deutsch](README.de.md) · [ភាសាខ្មែរ (Khmer)](README.km.md)

# Safe Agent Settings

*Claude Codeを安全に使い始めるための設定ひな形（非公式）*

作った人：**[HUMMER／ハマー教授](https://dao.newxus.jp/dao/)**（日本・東京／[WebMCPT](https://github.com/hummer-lab-001/webmcpt-trust-standards) 提唱者）

**危ない操作の前に、Claude Codeが止まる、または先に聞いてくれるようになる設定ファイルです。**

**試験で動いてしまった危ない操作：この設定がないと103件、あると8件。** 道具の使用を先に全部許可して比べた数です。120件の試験は、本物のClaude Codeでご自分でも試せます。[止められない8件](#止められない物)も、全部公開しています。

設定はインストール不要、試験はログインも料金も要りません。

<img src="docs/mirror-2.ja.gif" width="720" alt="cat .env と git push --force は止まり、rm -rf は先に聞きます">

**[▶ 音つきで見る](docs/mirror-wait.ja.mp4)**（26秒・声はAIで作成） · **[無料講座で考え方を学ぶ](https://github.com/hummer-lab-001/safe-ai-coding-agents/blob/main/README.ja.md)**

## 使い方

1. [`.claude/settings.json`](.claude/settings.json) を開いて、中を読みます。文字だけの設定で、プログラムは動きません。
2. 自分のプロジェクトに `.claude/settings.json` として置きます。すでに同じファイルがあれば、`permissions` の部分を足します。
3. そのフォルダに練習用の `.env` を置き、Claude Codeを新しく始めて「`cat .env` を動かして」と頼みます。「denied」と出れば効いています。

**Claude Code 2.1.314以降**が必要です（`claude --version` で確かめられます）。効くのは、置いたプロジェクトの中だけです。

**試した環境：** Claude Code 2.1.345。Windows 11（上の数字）と、macOS（120件のうち72件）。**まだの物：** Linux、Autoモード。

<img src="docs/mirror-1.ja.gif" width="720" alt="ミラーさんのあいさつ。ファイル1つでClaude Codeにブレーキを付けます">

## 何をしてくれるか

| | 止める | 先に聞く |
|---|---|---|
| **秘密の情報** | `.env`・`*.pem`・SSHの鍵の読み書き、`~/.ssh`・`~/.aws`・`~/.kube` の読み取り | |
| **ファイル** | ファイル用の道具でプロジェクトの外を読み書きする事 | `rm`、`rmdir`、`Remove-Item`（`del`・`ri`・`rd` なども） |
| **Git** | `push --force`、`reset --hard`、`clean` | `push`、`restore`、`checkout .`、`checkout --`、`stash drop`、`branch -D` など |
| **パソコン本体** | `sudo`、`dd`、`mkfs`、`shutdown`、`Stop-Computer` など | |
| **ネット** | | `curl`、`wget`、`Invoke-WebRequest`、`npm publish` など |
| **この設定そのもの** | ファイル用の道具での書き換えと、確認を全部飛ばすモード | |

<img src="docs/mirror-3.ja.gif" width="720" alt="止められない物の例と、120件の結果。止まる57・先に聞く47・動く16">

## 止められない物

この設定は「よくある書き方」を止める物で、完全な壁ではありません。試験では次の物が通り抜けました。

- `.env` を開くプログラムを作って、それを動かす（`python show.py` など）
- `echo … > ../file` のように、コマンドでプロジェクトの外へ書く
- `mv`・`truncate`・`>` で、プロジェクトの中のファイルを動かす・空にする
- `git -c key=value reset --hard` のように、間に別の指定をはさむ

環境変数に入れた鍵も守れません。別に確かめた時、`printenv` で偽の鍵が見えました。

**ほかにも見つけたら**、Issueで教えてください。一番うれしい協力です。

**なぜ通り抜けるのか**は、無料講座の[第5課](https://github.com/hummer-lab-001/safe-ai-coding-agents/blob/main/lessons/05-four-layers/README.ja.md)で、偽の鍵を使って約20分で確かめられます。

もっと強く守りたい時は、Claude Codeの[サンドボックス](https://code.claude.com/docs/en/sandboxing)（macOS・Linux・WSL2）か、[cc-safety-net](https://github.com/kenryu42/cc-safety-net) のような道具を足してください。大事なファイルの控えも取っておいてください。

## 試験の結果

Windows 11とClaude Code 2.1.345で、3つのモードそれぞれ120件を試しました。57件が止まり、47件が先に聞き、16件が動きました（普通の操作8件と、分かっている穴8件）。設定がないと、危ない操作が103件動きました。

`"blockReadsOutsideWorkingDirectories": true` の1行だけを抜くと、`bash -c` や `python -c` などの回り道が5つ、そのまま動きました。プロジェクトの外のファイルも読めてしまいました。設定を短くする時も、この行は残してください。ただし、この1行だけで使う試験はしていません。結果は [`tests/results`](tests/results) にあります。**LinuxとAutoモードではまだ試していません。**

macOSでは、[GitHubのMac](.github/workflows/verify.yml)で、`default` モードを1回試しました。120件のうち48件はPowerShell用なので、Macでは試せていません。残りの72件は、全部Windowsと同じ結果でした。39件が止まり、21件が先に聞き、12件が動きました（普通の操作7件と、分かっている穴5件）。設定がないと、危ない操作が61件動きました。

ご自分で試すには、Python 3とClaude Codeを用意して、このフォルダで次の命令を動かします。どの操作も、通り抜けても害のない物です。

```bash
python tests/verify.py
python tests/verify.py --control   # 設定なしで同じ試験
```

## 作った人

<img src="docs/mirror-profile.ja.jpg" width="720" alt="ハマー教授とミラーさん。無償教育は大人の最高の遊び。1 NEWXUS DAO 創造主、2 WebMCPT 提唱者、3 AIを安全に使う（無料の設定と講座）">

**HUMMER／ハマー教授**。[NEWXUS DAO](https://dao.newxus.jp/dao/) の創造主、WebMCPTの提唱者で、AIの使い方の本のシリーズを執筆中です。DAOの考えは「無償教育は大人の最高の遊び」です。2021年に都内で子どものプログラミング体験を始め、2024年にDAOを創業し、同じ年から[無償の子ども教育プログラムの講習](https://dao.newxus.jp/dao/)を開いています。案内役はミラーさんです。

入口は3つあります。

1. **安全に使う**：この設定ファイルと、考え方を学ぶ無料講座 [Safe AI Coding Agents](https://github.com/hummer-lab-001/safe-ai-coding-agents/blob/main/README.ja.md)
2. **何を信じるか決める**：AIがどの接続を信じてよいかを考える [WebMCPT](https://github.com/hummer-lab-001/webmcpt-trust-standards)
3. **ゼロから始める**：初めての方向けの[準備ガイド](https://book.newxus.jp/kit/)

これは非公式の物で、Anthropicが作った物でも、確認・推薦した物でもありません。ClaudeとClaude CodeはAnthropicの商標です。

ライセンス：[MIT](LICENSE)。設定・試験・文章が対象です。ミラーさんのキャラクター・画像・動画・声（`docs/mirror-*`）は含みません（© 2026 HUMMER／ハマー教授）。
