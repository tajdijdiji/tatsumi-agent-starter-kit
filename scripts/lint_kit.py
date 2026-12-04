#!/usr/bin/env python3
"""スキル・サブエージェント・秘密情報の点検（読むだけ）。

使い方:
  python3 scripts/lint_kit.py                 # このキットを点検
  python3 scripts/lint_kit.py --root ~/my-youtube   # 自分のプロジェクトを点検

見ること:
  - .claude/skills/<名前>/SKILL.md に frontmatter（name / description）があるか、名前の形、フォルダ名と一致するか
  - .claude/agents/*.md に name / description があるか、model の値、名前の重複
  - .claude/settings.json が正しい JSON か
  - リポジトリ全体に APIキー・トークンらしき文字列が無いか（.env と .git は見ない）
終了コード: NG が 0 件なら 0、1件でもあれば 1
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kitlib import AGENT_MODELS, KIT_ROOT, NAME_RE, find_secrets, parse_frontmatter, say  # noqa: E402

DESC_LIMIT = 1536  # 公式: description(+when_to_use) はスキル一覧で 1,536 文字で切られる
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv"}
TEXT_EXT = {".md", ".py", ".sh", ".json", ".txt", ".js", ".ts", ".yml", ".yaml", ".toml", ".example", ""}


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def lint(root):
    ng, warn, ok = [], [], []
    sk_dir = os.path.join(root, ".claude", "skills")
    if os.path.isdir(sk_dir):
        for name in sorted(os.listdir(sk_dir)):
            d = os.path.join(sk_dir, name)
            if not os.path.isdir(d):
                continue
            p = os.path.join(d, "SKILL.md")
            rel = os.path.relpath(p, root)
            before = len(ng)
            if not os.path.exists(p):
                ng.append(rel + ": SKILL.md がありません")
                continue
            fm, body = parse_frontmatter(read(p))
            if fm is None:
                ng.append(rel + ": 先頭の --- frontmatter がありません")
                continue
            if not fm.get("description"):
                ng.append(rel + ": description が空です（いつ使うスキルか Claude が判断できません）")
            elif len(fm["description"]) > DESC_LIMIT:
                warn.append(rel + ": description が {} 文字。{} 文字を超えた分は一覧で切られます".format(
                    len(fm["description"]), DESC_LIMIT))
            n = fm.get("name", name)
            if not NAME_RE.match(n):
                ng.append(rel + ": name の形がよくありません（半角小文字・数字・ハイフン）: " + n)
            if n != name:
                warn.append(rel + ": name({}) とフォルダ名({}) が違います".format(n, name))
            if len(body.strip()) < 50:
                warn.append(rel + ": 本文（手順）がほとんどありません")
            if len(ng) == before:
                ok.append("skill  " + n)
    agents_dir = os.path.join(root, ".claude", "agents")
    seen = {}
    if os.path.isdir(agents_dir):
        for fn in sorted(os.listdir(agents_dir)):
            if not fn.endswith(".md"):
                continue
            p = os.path.join(agents_dir, fn)
            rel = os.path.relpath(p, root)
            before = len(ng)
            fm, body = parse_frontmatter(read(p))
            if fm is None:
                ng.append(rel + ": 先頭の --- frontmatter がありません")
                continue
            for k in ("name", "description"):
                if not fm.get(k):
                    ng.append(rel + ": {} がありません（必須）".format(k))
            n = fm.get("name", "")
            if n and (":" in n or not NAME_RE.match(n)):
                ng.append(rel + ": name の形がよくありません: " + n)
            if n in seen:
                ng.append(rel + ": name が {} と重複しています".format(seen[n]))
            seen[n] = rel
            model = fm.get("model")
            if model and model not in AGENT_MODELS and not model.startswith("claude-"):
                warn.append(rel + ": model の値 {} は見慣れません（{} かモデルID）".format(model, "/".join(AGENT_MODELS)))
            if not fm.get("tools"):
                warn.append(rel + ": tools が未指定＝メインと同じ道具を全部使えます。必要な分だけに絞るのがおすすめ")
            if len(ng) == before:
                ok.append("agent  " + n)
    st = os.path.join(root, ".claude", "settings.json")
    if os.path.exists(st):
        try:
            json.loads(read(st))
            ok.append("settings .claude/settings.json")
        except ValueError as e:
            ng.append(".claude/settings.json が正しい JSON ではありません: {}".format(e))
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        for fn in fns:
            if fn == ".env" or (fn.startswith(".env.") and fn != ".env.example"):
                continue
            if os.path.splitext(fn)[1] not in TEXT_EXT:
                continue
            p = os.path.join(dp, fn)
            try:
                text = read(p)
            except (UnicodeDecodeError, OSError):
                continue
            for label, head in find_secrets(text):
                ng.append("{}: 秘密情報らしき文字列（{}: {}）".format(os.path.relpath(p, root), label, head))
    return ng, warn, ok


def main():
    ap = argparse.ArgumentParser(description="スキル・エージェント・秘密情報の点検")
    ap.add_argument("--root", default=KIT_ROOT)
    a = ap.parse_args()
    root = os.path.abspath(os.path.expanduser(a.root))
    ng, warn, ok = lint(root)
    say("== 点検: " + root)
    for o in ok:
        say("OK   " + o)
    for w in warn:
        say("注意 " + w)
    for n in ng:
        say("NG   " + n)
    say("合計: OK {} / 注意 {} / NG {}".format(len(ok), len(warn), len(ng)))
    sys.exit(1 if ng else 0)


if __name__ == "__main__":
    main()
