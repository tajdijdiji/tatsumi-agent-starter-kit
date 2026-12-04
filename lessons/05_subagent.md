# 05 サブエージェント（担当）を作る

サブエージェントは、メインの Claude Code が仕事を任せる「担当者」です。
自分専用の会話の中で作業して、結果だけをメインに返します。
メインの会話が長くならず、担当ごとに使ってよい道具を絞れるのが良いところです。

置き場所は `.claude/agents/<名前>.md`。

## 形

```
---
name: title-checker
description: タイトル案を点検する担当。「タイトルを点検して」と頼まれたときに使う。
tools: Read, Grep
model: sonnet
---

あなたはタイトルの点検担当です。誇張・誤解を招く表現・他チャンネルのまね を見つけて直し案を返します。
```

- name と description は必須
- tools を書くと、その道具しか使えなくなります（安全）。書かないとメインと同じ道具を全部使えます
- model は sonnet / opus / haiku / fable / inherit（メインと同じ）など

## 作ってみる

```
make-subagent スキルで、タイトル点検の担当を ~/my-youtube に作って
```

または

```
python3 scripts/scaffold.py agent --root ~/my-youtube --name title-checker \
  --description "タイトル案を点検する担当。「タイトルを点検して」と頼まれたときに使う。" \
  --tools Read Grep --model sonnet --role "タイトルの誇張・誤解を招く表現を見つけて直し案を出す"
```

Claude Code の中で `/agents` と打つと、一覧や作成画面が出ます。

## 試す

```
title-checker に、ideas/ のタイトル案を点検させて
```

## つまずいたら

- 担当が使われない … description に「どう頼まれたら使うか」を書く。名前を出して頼むと確実
- 担当が何もできない … tools が少なすぎないか確認（ファイルを書く担当なら Write も要る）
