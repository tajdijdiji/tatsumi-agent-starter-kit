#!/usr/bin/env python3
"""環境の健康診断（読むだけ。何もインストールしません）。

使い方:
  python3 scripts/doctor.py           # 点検して結果を表示
  python3 scripts/doctor.py --json    # 機械が読みやすい形で表示

終了コード: 必須の道具が全部そろっていれば 0、足りなければ 1
"""
import argparse
import json
import os
import platform
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kitlib import KIT_ROOT  # noqa: E402

IS_MAC = sys.platform == "darwin"
IS_WIN = os.name == "nt"


def run_version(cmd):
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
        text = (out.stdout or out.stderr).strip().splitlines()
        return text[0] if text else "(表示なし)"
    except Exception:
        return None


def hint(tool):
    if tool == "claude":
        if IS_WIN:
            return "PowerShell で: irm https://claude.ai/install.ps1 | iex"
        return "ターミナルで: curl -fsSL https://claude.ai/install.sh | bash"
    if tool == "python":
        return "https://www.python.org/downloads/ から入れる"
    if tool == "git":
        if IS_MAC:
            return "ターミナルで: xcode-select --install"
        if IS_WIN:
            return "PowerShell で: winget install Git.Git"
        return "sudo apt install git など、OSの方法で入れる"
    if tool == "ffmpeg":
        if IS_MAC:
            return "Homebrew があれば: brew install ffmpeg"
        if IS_WIN:
            return "PowerShell で: winget install Gyan.FFmpeg"
        return "sudo apt install ffmpeg など"
    if tool == "node":
        return "https://nodejs.org/ から LTS 版を入れる"
    return ""


def check():
    items = []

    def add(name, required, ok, detail, tool_hint=""):
        items.append({"name": name, "required": required, "ok": ok,
                      "detail": detail, "hint": "" if ok else tool_hint})

    # Python（このスクリプトが動いている時点で入っている）
    py_ok = sys.version_info >= (3, 8)
    add("Python 3.8 以上", True, py_ok, platform.python_version(), hint("python"))

    # Claude Code
    claude = shutil.which("claude")
    if claude:
        add("Claude Code", True, True, run_version(["claude", "--version"]) or claude)
    else:
        add("Claude Code", True, False, "見つかりません", hint("claude"))

    # git（キットの取得・更新に使う。Windows では Claude Code の Bash にも使う）
    git = shutil.which("git")
    add("git", IS_WIN, bool(git), run_version(["git", "--version"]) if git else "見つかりません", hint("git"))

    # 任意: ffmpeg（k1 動画編集キットで使う）・Node.js（npm で入れる人だけ）
    ff = shutil.which("ffmpeg")
    add("ffmpeg（任意・動画キット用）", False, bool(ff),
        (run_version(["ffmpeg", "-version"]) or "")[:60] if ff else "見つかりません", hint("ffmpeg"))
    node = shutil.which("node")
    add("Node.js（任意）", False, bool(node), run_version(["node", "--version"]) if node else "見つかりません", hint("node"))

    # キットの部品がそろっているか
    need = ["CLAUDE.md", ".claude/settings.json", ".claude/skills", ".claude/agents", "lessons"]
    missing = [p for p in need if not os.path.exists(os.path.join(KIT_ROOT, p))]
    add("キットの部品", True, not missing, "そろっています" if not missing else "足りない: " + ", ".join(missing),
        "キットを取り直してください（git clone か zip）")

    # .env は「在るか」だけ見る。中身は読まない・表示しない
    env_path = os.path.join(KIT_ROOT, ".env")
    add(".env（任意）", False, os.path.exists(env_path),
        "在ります（中身は表示しません）" if os.path.exists(env_path) else "ありません（このキットはキー無しで動きます）")

    return items


def main():
    ap = argparse.ArgumentParser(description="環境の健康診断（読むだけ）")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    items = check()
    bad_required = [i for i in items if i["required"] and not i["ok"]]
    if a.json:
        print(json.dumps({"items": items, "ready": not bad_required}, ensure_ascii=False, indent=2))
    else:
        print("== 健康診断 ({} / {}) ==".format(platform.system(), platform.machine()))
        for i in items:
            mark = "OK " if i["ok"] else ("NG " if i["required"] else "-- ")
            print("{} {}: {}".format(mark, i["name"], i["detail"]))
            if i["hint"]:
                print("     入れ方: " + i["hint"])
        print()
        if bad_required:
            print("必須の道具が {} 個足りません。上の「入れ方」を自分でターミナルに貼って実行し、"
                  "ターミナルを開き直してから、もう一度このコマンドを実行してください。".format(len(bad_required)))
        else:
            print("必須の道具はそろっています。次は lessons/02_first_talk.md へ。")
    sys.exit(1 if bad_required else 0)


if __name__ == "__main__":
    main()
