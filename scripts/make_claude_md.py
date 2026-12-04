#!/usr/bin/env python3
"""質問の答え（JSON）から、あなた専用の CLAUDE.md を作り、点検する。

使い方:
  # 1) 答えのJSONから作る（見本: examples/claude_md_answers.json）
  python3 scripts/make_claude_md.py build --answers examples/claude_md_answers.json --out ~/my-youtube/CLAUDE.md

  # 2) すでに在る CLAUDE.md を点検する（作らない）
  python3 scripts/make_claude_md.py check ~/my-youtube/CLAUDE.md

点検の内容: 【】や {{ }} の埋め忘れ / 相対パス / 秘密情報らしき文字列 / 長すぎ
終了コード: 問題なし 0、直すところあり 1
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kitlib import KIT_ROOT, fail, find_secrets, say, write_new  # noqa: E402

TMPL = os.path.join(KIT_ROOT, "templates", "CLAUDE.template.md")
REQUIRED = ["project_name", "purpose", "theme", "audience", "tone", "workdir", "tasks"]
MAX_LINES = 200  # 長い CLAUDE.md は毎回の読み込みが重くなるので、目安として警告


def build(a):
    with open(a.answers, encoding="utf-8") as f:
        ans = json.load(f)
    missing = [k for k in REQUIRED if not str(ans.get(k, "")).strip()]
    if missing:
        fail("答えが足りません: " + ", ".join(missing))
    workdir = os.path.expanduser(ans["workdir"])
    if not os.path.isabs(workdir):
        fail("workdir は絶対パスで書いてください（例: /Users/あなた/my-youtube）。"
             "定期実行はホームから動くので、相対パスだと手動では動いて自動では失敗します。")
    tasks = ans["tasks"] if isinstance(ans["tasks"], list) else [ans["tasks"]]
    extra = ans.get("extra_rules") or []
    if isinstance(extra, str):
        extra = [extra]
    with open(TMPL, encoding="utf-8") as f:
        body = f.read()
    rep = {
        "project_name": ans["project_name"], "purpose": ans["purpose"], "theme": ans["theme"],
        "audience": ans["audience"], "tone": ans["tone"], "workdir": workdir.rstrip("/"),
        "tasks": "\n".join("- " + t for t in tasks),
        "extra_rules": "\n".join("- " + r for r in extra),
    }
    for k, v in rep.items():
        body = body.replace("{{" + k + "}}", v)
    body = re.sub(r"\n{3,}", "\n\n", body)
    out = os.path.abspath(os.path.expanduser(a.out))
    write_new(out, body, a.force)
    say("作りました: " + out)
    return lint(out)


def lint(path):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    problems, warns = [], []
    for i, line in enumerate(text.splitlines(), 1):
        if "【" in line and "】" in line:
            problems.append("{}行目: 【】が埋まっていません → {}".format(i, line.strip()[:50]))
        if "{{" in line:
            problems.append("{}行目: {{ }} が残っています".format(i))
        m = re.search(r"(?:^|[\s:：])((?:\./|\.\./)[\w./-]+|(?<![/\w~])(?:memory|ideas|drafts|reports)/[\w./-]*)", line)
        if m and "http" not in line:
            warns.append("{}行目: 相対パスらしき書き方 {}（絶対パスがおすすめ）".format(i, m.group(1)))
    for label, head in find_secrets(text):
        problems.append("秘密情報らしき文字列（{}: {}）が入っています。消して .env に移してください".format(label, head))
    n = len(text.splitlines())
    if n > MAX_LINES:
        warns.append("{}行あります。{}行以内を目安に、細かい手順はスキルへ移すと軽くなります".format(n, MAX_LINES))
    say("== 点検: " + path)
    for p in problems:
        say("NG  " + p)
    for w in warns:
        say("注意 " + w)
    if not problems and not warns:
        say("OK  直すところはありません")
    return 1 if problems else 0


def main():
    ap = argparse.ArgumentParser(description="CLAUDE.md を作る・点検する")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--answers", required=True)
    b.add_argument("--out", required=True)
    b.add_argument("--force", action="store_true")
    c = sub.add_parser("check")
    c.add_argument("path")
    a = ap.parse_args()
    sys.exit(build(a) if a.cmd == "build" else lint(a.path))


if __name__ == "__main__":
    main()
