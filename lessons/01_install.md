# 01 Claude Code を入れる

## 用意するもの

- Claude の有料プラン（Pro 以上）か、Anthropic Console のアカウント。無料プランでは Claude Code は使えません（公式ドキュメントより）
- パソコン：macOS 13 以上 / Windows 10（1809）以上 / Ubuntu 20.04 以上 など。メモリ 4GB 以上
- Python 3.8 以上（このキットの道具に使います）

## 入れ方（公式の方法・どれか1つ）

Mac / Linux（ターミナルに貼る）

```
curl -fsSL https://claude.ai/install.sh | bash
```

Windows（PowerShell に貼る）

```
irm https://claude.ai/install.ps1 | iex
```

Mac で Homebrew を使っている人は `brew install --cask claude-code` でも入ります。
Windows では Git for Windows も入れておくと安心です（`winget install Git.Git`）。

## 入ったか確かめる

ターミナルを一度閉じて開き直してから：

```
claude --version
```

版の番号が出ればOKです。出ないときは `claude doctor` で診断できます。

## キットを取ってくる

```
cd ~
git clone https://github.com/tajdijdiji/tatsumi-agent-starter-kit.git
cd tatsumi-agent-starter-kit
python3 scripts/doctor.py
```

git が無い人は、GitHub のページの「Code → Download ZIP」で取って、ホームに展開しても大丈夫です。

`doctor.py` の最後に「必須の道具はそろっています」と出れば、このレッスンは終わりです。

## つまずいたら

- `command not found: claude` … ターミナルを開き直す。それでも駄目なら `claude doctor` の結果をそのまま相談に貼る
- `sudo npm install -g` は使わない（公式が非推奨）
- 会社のパソコンは、インストールが禁止されていることがあります。先に管理者に確認を
