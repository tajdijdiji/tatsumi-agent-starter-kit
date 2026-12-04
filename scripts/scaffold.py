#!/usr/bin/env python3
"""スキル・サブエージェントのひな形を作る。

使い方:
  # スキル（.claude/skills/<名前>/SKILL.md）
  python3 scripts/scaffold.py skill --name yt-title-ideas \
      --description "YouTubeのタイトル案を10個出すスキル。「タイトル案を出して」と言われたら使う。" \
      --steps "テーマを1行で確認する" "タイトル案を10個書く" "ideas/ に保存して場所を伝える"

  # サブエージェント（.claude/agents/<名前>.md）
  python3 scripts/scaffold.py agent --name title-checker \
      --description "タイトル案を点検する担当。「タイトルを点検して」と頼まれたときに使う。" \
      --tools Read Grep --model sonnet --role "タイトルの誇張・誤解を招く表現を見つける"

  --root で作る場所（プロジェクトのフォルダ）を変えられます。初期値はこのキットのフォルダ。
  すでに在るファイルは上書きしません（--force で上書き）。
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kitlib import AGENT_MODELS, KIT_ROOT, NAME_RE, fail, say, write_new  # noqa: E402

SKILL_TMPL = os.path.join(KIT_ROOT, "templates", "SKILL.template.md")
AGENT_TMPL = os.path.join(KIT_ROOT, "templates", "AGENT.template.md")


def check_name(name):
    if not NAME_RE.match(name):
        fail("名前は半角の小文字・数字・ハイフンだけ、64文字までにしてください（例: yt-title-ideas）: " + name)


def check_description(desc):
    if len(desc.strip()) < 15:
        fail("description が短すぎます。「何をするか」と「どう頼まれたら使うか」を両方書いてください。")
    if "\n" in desc:
        fail("description は1行で書いてください。")


def load(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def make_skill(a):
    check_name(a.name)
    check_description(a.description)
    steps = a.steps or ["（ここに手順1を書く）", "（ここに手順2を書く）", "結果のファイルの場所を伝える"]
    body = load(SKILL_TMPL)
    body = body.replace("{{name}}", a.name).replace("{{description}}", a.description.strip())
    body = body.replace("{{steps}}", "\n".join("{}. {}".format(i + 1, s) for i, s in enumerate(steps)))
    path = os.path.join(os.path.abspath(a.root), ".claude", "skills", a.name, "SKILL.md")
    write_new(path, body, a.force)
    say("作りました: " + path)
    say("Claude Code を一度終了（/exit）して開き直すと、新しいスキルが読み込まれます。")


def make_agent(a):
    check_name(a.name)
    check_description(a.description)
    if a.model not in AGENT_MODELS:
        fail("model は {} のどれかにしてください".format(" / ".join(AGENT_MODELS)))
    tools = ", ".join(a.tools) if a.tools else "Read, Grep, Glob"
    body = load(AGENT_TMPL)
    for k, v in (("name", a.name), ("description", a.description.strip()), ("tools", tools),
                 ("model", a.model), ("role", a.role or "（ここに受け持ちを1行で書く）")):
        body = body.replace("{{" + k + "}}", v)
    path = os.path.join(os.path.abspath(a.root), ".claude", "agents", a.name + ".md")
    write_new(path, body, a.force)
    say("作りました: " + path)
    say("Claude Code の中で /agents と打つと一覧に出ます（出なければ /exit して開き直す）。")


def main():
    ap = argparse.ArgumentParser(description="スキル・サブエージェントのひな形を作る")
    sub = ap.add_subparsers(dest="kind", required=True)
    s = sub.add_parser("skill")
    s.add_argument("--name", required=True)
    s.add_argument("--description", required=True)
    s.add_argument("--steps", nargs="*")
    g = sub.add_parser("agent")
    g.add_argument("--name", required=True)
    g.add_argument("--description", required=True)
    g.add_argument("--tools", nargs="*")
    g.add_argument("--model", default="inherit")
    g.add_argument("--role")
    for p in (s, g):
        p.add_argument("--root", default=KIT_ROOT)
        p.add_argument("--force", action="store_true")
    a = ap.parse_args()
    make_skill(a) if a.kind == "skill" else make_agent(a)


if __name__ == "__main__":
    main()
