# 【コンサル先着5名限定】たつみ式AIエージェント構築スターターキット

Claude Code を入れるところから、あなた専用の「最初のAIエージェント」を作るところまでを、1日で進める教材キットです。

## これで何ができるか（3行）

- Claude Code を入れて、日本語で話しかけて仕事を頼めるようになります
- CLAUDE.md（就業規則）・スキル（手順書）・サブエージェント（担当）を、自分で作れるようになります
- 毎朝ひとりでに「YouTube ネタ帳レポート」を書く、小さなエージェントが完成します

動画編集・リサーチ・分析・複数チャンネル運用の各キット（k1〜k4）への入口でもあります。

---

## 必要なもの（正直に）

**有料のもの**

- Claude の有料プラン（Pro 以上）か、Anthropic Console のアカウント。無料プランでは Claude Code は使えません（公式ドキュメントより）
- 定期実行で Claude を動かす段階2は、そのたびにプランの利用枠を使います

**無料のもの**

- Claude Code 本体（上のプランで使えます）
- Python 3.8 以上（このキットの道具。追加の pip インストールは不要です）
- git（無くても zip で取れます。Windows は入れておくと安心）

**いらないもの**

- APIキーは一切いりません。このキットはキー無しで最後まで動きます

**パソコン**

- macOS 13 以上 / Windows 10（1809）以上 / Ubuntu 20.04 以上 など、メモリ 4GB 以上（公式の動作条件）

---

## 5分セットアップ

**1. Claude Code を入れる**

Mac / Linux はターミナルに貼ります。

```
curl -fsSL https://claude.ai/install.sh | bash
```

Windows は PowerShell に貼ります。

```
irm https://claude.ai/install.ps1 | iex
```

ターミナルを開き直して、版の番号が出ればOKです。

```
claude --version
```

**2. キットを取ってくる**

```
cd ~
git clone https://github.com/tajdijdiji/tatsumi-agent-starter-kit.git
cd tatsumi-agent-starter-kit
```

**3. 健康診断**

```
python3 scripts/doctor.py
```

最後に「必須の道具はそろっています」と出ればOKです（Windows は `python` で）。

**4. 起動して、講座を始める**

```
claude
```

初回はブラウザでログインします。「このフォルダを信頼しますか」には、自分で取ってきたキットであることを確かめてから「はい」。

あとは、こう話しかけるだけです。

```
講座を始めて
```

---

## 1日の流れ

`lessons/` に9本のレッスンがあります。1つずつ進めます。

```
00 今日のゴールと時間割
01 Claude Code を入れる
02 最初の会話
03 CLAUDE.md（就業規則）を作る
04 最初のスキルを作る
05 サブエージェント（担当）を作る
06 最初のエージェントを組み立てる（ネタ帳エージェント）
07 定期実行（毎朝ひとりでに動かす）
08 次の一歩（k1〜k4 のキットへ）
```

速い人は半日、ゆっくりでも1日で終わる量です。

---

## 使い方（Claude Code にこう話しかける）

**講座を進める**

```
講座を始めて
次のレッスン
レッスン3終わった
今どこまで進んだ？
```

**自分の CLAUDE.md を作る**

```
make-claude-md スキルで、私の CLAUDE.md を作って。作業フォルダは ~/my-youtube
```

**スキル・担当を作る**

```
この「タイトル案を10個出す」作業をスキルにして。~/my-youtube に作って
```

```
タイトルを点検する担当を作って。読むだけでいい
```

**ネタ帳を使う**

```
ネタ帳に「固定費を月1万円下げる5つの順番」を追加して
```

```
idea-scout に、一人暮らしの節約でネタを5つ出させて
```

```
ネタ帳のレポートを作って、次に撮る1本を理由つきで選んで
```

**毎朝動かす**

```
毎朝7時にネタ帳レポートを作るようにしたい
```

**点検する**

```
作ったスキルと担当を点検して
```

```
GitHub に上げる前に、秘密情報が入っていないか見て
```

---

## 中に入っているもの

**スキル（.claude/skills/）8個**

- starter-setup … 初期設定・健康診断
- day1-course … 1日講座の先生役
- make-claude-md … CLAUDE.md を質問で作って点検
- make-skill … 新しいスキルを作る
- make-subagent … 新しい担当を作る
- yt-idea-notebook … YouTube ネタ帳
- schedule-setup … 定期実行の設定ファイル作り
- kit-check … まとめて点検（秘密情報の漏れも）

**担当（.claude/agents/）3人**

- tutor … 用語・仕組みを、たとえ話つきで説明（読むだけ）
- reviewer … 作ったものを点検して直し案を返す
- idea-scout … ネタ出し

**道具（scripts/）Python 標準ライブラリだけ**

- doctor.py 健康診断（読むだけ）
- course.py 講座の進み具合
- make_claude_md.py CLAUDE.md を作る・点検
- scaffold.py スキル・担当のひな形
- lint_kit.py スキル・担当・設定・秘密情報の点検
- ideas.py ネタ帳（追加・一覧・状態・レポート）
- schedule.py 定期実行の設定ファイル（launchd / cron / Windows）と手順書を作る。登録はしません
- run_tests.sh 全部まとめて動作確認

**見本（examples/）**

- claude_md_answers.json → CLAUDE.example.md（架空のチャンネル「ゆる家計ラボ」）
- ideas_sample.json → report_example.md（ネタ帳レポート）
- today_pick_example.md（段階2で Claude が毎朝書いた「今日の1本」の実物）
- schedule_example/（定期実行の設定ファイル一式）
- generated/（scaffold.py で作ったスキル・担当のひな形）

**そのほか**

- CLAUDE.md … このキットのフォルダでの就業規則
- .claude/settings.json … .env を読ませない・消させない・登録コマンドを自分で動かさない などの鍵
- templates/ … CLAUDE.md・スキル・担当のひな形

---

## 動作確認

```
bash scripts/run_tests.sh
```

APIキーもネットも使わず、20項目を確かめます。最後に「NG 0」なら正常です。
作者の確認結果は TESTS.md にあります。

---

## よくあるつまずき

**`claude: command not found` と出る**

ターミナルを閉じて開き直します。それでも出るときは `claude doctor` を実行し、出た文をそのまま相談に貼ってください。

**新しく作ったスキルが反応しない**

Claude Code を `/exit` で終わって、もう一度 `claude` で起動します。スキルは起動のときに読み込まれます。
それでも駄目なら description に「どう頼まれたら使うか」を書き足します。

**確認（はい／いいえ）がたくさん出る**

最初はそれで正解です。何を許したかが分かるからです。慣れたら、よく使う安全なコマンドだけ `.claude/settings.json` の allow に足します。

**手で動かすと動くのに、定期実行だと動かない**

ほぼパスの問題です。定期実行はホームから動くので、パスは全部絶対パスで書きます。`logs/` の中を見てください。

**パソコンを閉じたら止まった**

スリープ中は動きません。画面を暗くするだけなら大丈夫です。Mac の launchd は、眠っている間に時刻が来た分を、起きたときに1回動かします。

**`python3` が無いと言われる（Windows）**

Windows では `python` と打ちます。無ければ https://www.python.org/downloads/ から入れます。

---

## 注意（安全と規約）

- このキットは、あなたのパソコンの中のファイルを作るだけです。投稿・アップロード・送信・購入はしません
- APIキーやパスワードは `.env`（git に入りません）に書きます。CLAUDE.md やスキルに書かないでください。`kit-check` で漏れを点検できます
- 定期実行に `--dangerously-skip-permissions`（確認を全部飛ばす設定）は使わないでください。このキットは、使ってよい道具を最小限にして、それ以外は自動で断る形（`--permission-mode dontAsk`）にしています
- YouTube に動画を出すときは、YouTube の利用規約とコミュニティ ガイドライン（スパム・欺瞞行為・なりすまし・再生回数の水増し・他人の動画の無断転載の禁止など）に従ってください。AI で作ったものも、最後は人が見て確かめてから出します
- Claude Code の使い方は Anthropic の利用規約に従ってください。仕様は更新されるので、最新は公式ドキュメント（https://code.claude.com/docs）で確かめてください
- このキットは結果（再生回数・収益など）を約束するものではありません

---

## ライセンス

MIT（LICENSE を参照）。外部のライブラリは使っていません（Python 標準ライブラリのみ）。
