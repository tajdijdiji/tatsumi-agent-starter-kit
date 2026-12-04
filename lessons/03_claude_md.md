# 03 CLAUDE.md（就業規則）を作る

CLAUDE.md は、Claude Code が起動するたびに最初に読むファイルです。
「あなたは誰の助手で、何をして、何をしないか」を書きます。

## まず作業フォルダを決める

キットとは別に、あなたの作業フォルダを作ります（例：ホームの下に my-youtube）。

```
mkdir -p ~/my-youtube
```

## Claude Code に頼む（キットのフォルダで）

```
make-claude-md スキルで、私の CLAUDE.md を作って。作業フォルダは ~/my-youtube
```

7つの質問が来ます（テーマ・見てほしい人・話し方・任せたいこと など）。
答えると、`~/my-youtube/CLAUDE.md` ができて、自動で点検されます。

自分で作りたい人は、見本の答え `examples/claude_md_answers.json` を書き換えて：

```
python3 scripts/make_claude_md.py build --answers examples/claude_md_answers.json --out ~/my-youtube/CLAUDE.md
```

できあがりの見本は `examples/CLAUDE.example.md` にあります。

## 良い CLAUDE.md の4つの条件

1. 短い（200行以内が目安。細かい手順はスキルへ）
2. パスは絶対パス（`/Users/あなた/my-youtube/ideas`）。定期実行はホームから動くので、相対パスだと自動のときだけ失敗します
3. 「やってはいけないこと」がある（投稿しない・消さない・秘密を読まない）
4. APIキーやパスワードを書かない（.env に置く）

## 点検だけしたいとき

```
python3 scripts/make_claude_md.py check ~/my-youtube/CLAUDE.md
```

## つまずいたら

- 書いたのに守られない … ファイル名が CLAUDE.md（大文字）か、起動したフォルダに置いたかを確認
- 長くなりすぎた … 「この CLAUDE.md を100行以内に縮めて。手順はスキルに分けて」と頼む
