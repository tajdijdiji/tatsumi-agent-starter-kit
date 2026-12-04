---
name: schedule-setup
description: 毎朝などの定期実行を、安全に設定するための設定ファイルと手順書を作るスキル。「毎朝動かしたい」「定期実行して」「自動で毎日レポートを作って」「cron」「launchd」と言われたら使う。登録そのものはオーナーが手で行う。
---

# 定期実行の設定（schedule-setup）

## 手順

1. 何を・何時に・どの作業フォルダで動かすかを確かめる
2. まず段階1（Python だけ・利用枠を使わない）をすすめる
   `python3 scripts/schedule.py --kind script --workdir <DIR> --time <HH:MM> --out <DIR>/schedule`
3. 段階1が動いてから、段階2（claude -p）を作る
   `python3 scripts/schedule.py --kind claude --workdir <DIR> --time <HH:MM> --out <DIR>/schedule2 --prompt "<毎回の頼みごと>"`
   - 頼みごとは「読む → ファイルに書く」で完結する内容にする（投稿・送信は入れない）
   - `--allowed-tools` は必要最小限。初期値（Read,Write,Glob,Bash(python3 *)）から増やすときは理由をオーナーに説明する
4. できた `run_<名前>.sh` を **手で1回** 実行し、終了コードとログ（`<DIR>/logs/`）を確かめる
   `/bin/bash <DIR>/schedule/run_<名前>.sh > /tmp/run.out 2>&1; echo $?`（パイプを通さずに終了コードを取る）
5. HOWTO.txt を読み、登録のコマンドをオーナーに示す。**登録（launchctl load・crontab の編集）は、オーナー自身にしてもらう**
6. 翌朝、ログを見て動いたか確かめる段取りを伝える

## 守ること

- `--dangerously-skip-permissions` を定期実行に使わない・すすめない
- パスは全部絶対パス
- 「パソコンを閉じると止まる。画面を暗くするだけなら大丈夫」を必ず伝える
