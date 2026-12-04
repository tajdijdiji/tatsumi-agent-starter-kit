---
name: make-claude-md
description: オーナー専用のCLAUDE.md（就業規則）を、質問に答えてもらって作り、点検するスキル。「CLAUDE.mdを作って」「就業規則を作って」「CLAUDE.mdを点検して」「CLAUDE.mdを直して」と言われたら使う。
---

# CLAUDE.md を作る（make-claude-md）

## 手順

1. 作業フォルダの絶対パスを確かめる（言われていなければ1回だけ聞く）。`~` は展開して絶対パスにする
2. 次の7つを、**1つずつ**聞く（例を添えて、答えやすく）
   1. project_name … このフォルダの呼び名（例：ゆる家計ラボのYouTube）
   2. purpose … このフォルダの役割（例：YouTubeのネタ出しから台本の下書きまで）
   3. theme … 発信のテーマ（例：一人暮らしの節約）
   4. audience … 見てほしい人（例：手取り20万円前後の一人暮らし）
   5. tone … 話し方（例：やさしい、です・ます）
   6. tasks … 任せたいこと（3つまで。例：ネタ出し／タイトル案／台本の下書き）
   7. extra_rules … ほかに守ってほしいこと（無ければ無しでよい）
3. 答えを `<作業フォルダ>/.kit/claude_md_answers.json` に書く（形は `examples/claude_md_answers.json` と同じ）
4. `python3 scripts/make_claude_md.py build --answers <そのJSON> --out <作業フォルダ>/CLAUDE.md` を実行
   - すでに CLAUDE.md が在るときは上書きしない。「在るので、点検だけしますか／作り直しますか」と聞く。作り直すと言われたら `--force`
5. 点検結果（NG・注意）をそのまま見せ、NG があれば一緒に直す
6. `ls` でファイルが在ることを確かめ、絶対パスを伝える

## 点検だけのとき

`python3 scripts/make_claude_md.py check <パス>`

## 守ること

- APIキー・パスワード・住所・電話番号を CLAUDE.md に書かない
- オーナーが書いた既存の CLAUDE.md を、聞かずに書き換えない
