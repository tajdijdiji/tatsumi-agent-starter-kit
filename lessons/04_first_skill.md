# 04 最初のスキルを作る

スキルは「この仕事は、この手順でやってね」という手順書です。
`.claude/skills/<名前>/SKILL.md` に置くと、Claude Code が必要なときに自分で読みます。
`/<名前>` と打って、自分で呼び出すこともできます。

## スキルの形（これだけ）

```
---
name: yt-title-ideas
description: YouTubeのタイトル案を10個出すスキル。「タイトル案を出して」と言われたら使う。
---

# 手順
1. テーマを1行で確かめる
2. タイトル案を10個書く
3. ideas/ に保存して、場所を伝える
```

いちばん大事なのは description です。
「何をするか」と「どう頼まれたら使うか」の両方を書くと、Claude が正しく選びます。

## 作ってみる（Claude Code に頼む）

```
make-skill スキルで、YouTubeのタイトル案を10個出すスキルを ~/my-youtube に作って
```

自分でひな形を作る場合：

```
python3 scripts/scaffold.py skill --root ~/my-youtube --name yt-title-ideas \
  --description "YouTubeのタイトル案を10個出すスキル。「タイトル案を出して」と言われたら使う。" \
  --steps "テーマを1行で確かめる" "タイトル案を10個書く" "ideas/ に保存して場所を伝える"
```

## 試す

```
cd ~/my-youtube
claude
```

```
節約のテーマでタイトル案を出して
```

スキルが使われたかは、Claude の動きの表示で分かります。使われないときは description を見直します。

## 点検

```
python3 ~/tatsumi-agent-starter-kit/scripts/lint_kit.py --root ~/my-youtube
```

## つまずいたら

- 新しいスキルが反応しない … `/exit` して開き直す。フォルダ名と name を半角小文字・ハイフンにする
- 毎回違う結果になる … 手順に「数」「保存先」「形」を書く（例：10個・ideas/・1行ずつ）
