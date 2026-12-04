# 07 定期実行（毎朝ひとりでに動かす）

エージェントらしさの最後の1ピースです。
いきなり Claude を毎朝動かすのではなく、2段階で進めます。

```
段階1  毎朝7:00 ネタ帳レポートを書く（Pythonだけ。Claude の利用枠を使わない）
段階2  毎朝7:30 Claude にレポートを読ませて、今日の1本を選ばせる（claude -p）
```

## 段階1

```
python3 scripts/schedule.py --kind script --workdir ~/my-youtube --time 07:00 --out ~/my-youtube/schedule
```

`~/my-youtube/schedule/` に、Mac 用（launchd）・cron 用・Windows 用の設定と、手順書 HOWTO.txt ができます。
このスクリプトは登録まではしません。HOWTO.txt を読んで、あなたが手で登録します。

いちばん大事なのは、登録の前に手で1回動かすことです。

```
/bin/bash ~/my-youtube/schedule/run_ideas-report.sh
echo $?
```

0 が出て、`~/my-youtube/logs/` にログが増えていれば成功です。

## 段階2

```
python3 scripts/schedule.py --kind claude --workdir ~/my-youtube --time 07:30 --out ~/my-youtube/schedule2 \
  --prompt "reports/ の今日のネタ帳レポートを読んで、次に台本にする1本と理由を3行で reports/today_pick.md に書いて"
```

中身は `claude -p "…"` です。`-p` は「1回だけ頼んで、結果を出して終わる」使い方です。
定期実行では「はい／いいえ」に誰も答えられないので、
使ってよい道具を `--allowedTools` で最小限にし、それ以外は自動で断る `--permission-mode dontAsk` にしています。

## 守ること

- 段階2の前に、作業フォルダで一度 `claude` を起動して「このフォルダを信頼する」を選んでおく（信頼していないフォルダでは .claude/settings.json の許可が読まれません）

- パソコンを閉じる（スリープ）と動きません。画面を暗くするだけなら大丈夫
- パスは全部絶対パス（自動で動くときはホームから動くため）
- `--dangerously-skip-permissions`（確認を全部飛ばす）は、定期実行に使わない
- 段階2は毎回 Claude の利用枠を使います。1日1回から始める
- 外に出す仕事（投稿・送信）は定期実行に入れない。下書きまで

## Claude Code の中だけで繰り返したいとき

Claude Code を開いている間だけ繰り返すなら、`/loop` という組み込みのスキルもあります
（例：`/loop 30m ネタ帳のレポートを更新して`）。閉じると止まります。

## つまずいたら

- 手では動くのに自動だと動かない … ほぼパスの問題。ログ（logs/）の最初の行を見る
- Mac で cron が動かない … launchd（plist）の方を使う。HOWTO.txt の 1 番
- `claude: command not found`（ログに出る）… `which claude` の結果を `--claude-bin` に渡して作り直す
