# 06 最初のエージェントを組み立てる（ネタ帳エージェント）

ここまでの部品を組み合わせます。

```
CLAUDE.md（就業規則）   … だれの助手で、何をしないか
スキル（手順書）       … yt-idea-notebook：ネタの追加・整理・レポート
サブエージェント（担当） … idea-scout：ネタ出し / reviewer：点検
道具（スクリプト）     … scripts/ideas.py：ネタ帳ファイルの読み書き
```

## 見本のネタを入れてみる

```
python3 scripts/ideas.py --dir ~/my-youtube import examples/ideas_sample.json
python3 scripts/ideas.py --dir ~/my-youtube list
python3 scripts/ideas.py --dir ~/my-youtube report
```

`~/my-youtube/reports/` にレポートができます。見本は `examples/report_example.md`。

## 話しかけて使う

キットのフォルダで `claude` を起動して：

```
ネタ帳に「固定費を月1万円下げる5つの順番」を追加して。だれ向けかも一緒に考えて
```

```
idea-scout に、一人暮らしの節約でネタを5つ出させて、ネタ帳に入れて
```

```
ネタ帳のレポートを作って、次に撮る1本を理由つきで選んで
```

## 自分のフォルダで使えるようにする

キットのスキルと担当を、あなたの作業フォルダへコピーします。

```
mkdir -p ~/my-youtube/.claude
cp -R .claude/skills ~/my-youtube/.claude/
cp -R .claude/agents ~/my-youtube/.claude/
```

（スキルの中の `scripts/ideas.py` は、キットの絶対パスで呼ぶように CLAUDE.md に書いておきます。
例：`python3 /Users/あなた/tatsumi-agent-starter-kit/scripts/ideas.py --dir /Users/あなた/my-youtube list`）

## つまずいたら

- 「ideas.json が無い」… まだ1件も入っていないだけです。add か import を1回
- 点数の付け方が分からない … 3つとも 1〜3。迷ったら全部2で大丈夫。後で直せます
