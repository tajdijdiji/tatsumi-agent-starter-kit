#!/usr/bin/env python3
"""1日講座の進み具合を記録する。

使い方:
  python3 scripts/course.py status        # 何が終わっていて、次は何か
  python3 scripts/course.py done 3        # レッスン3を終えた
  python3 scripts/course.py undo 3        # 取り消し
  python3 scripts/course.py --progress <ファイル> status   # 記録の置き場所を変える

記録は lessons/.progress.json（git には入りません）
"""
import argparse
import datetime as dt
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kitlib import KIT_ROOT, fail, say  # noqa: E402

LESSON_DIR = os.path.join(KIT_ROOT, "lessons")


def lessons():
    out = []
    for fn in sorted(os.listdir(LESSON_DIR)):
        m = re.match(r"^(\d\d)_.*\.md$", fn)
        if not m:
            continue
        with open(os.path.join(LESSON_DIR, fn), encoding="utf-8") as f:
            first = f.readline().lstrip("# ").strip()
        out.append((int(m.group(1)), fn, first))
    return out


def load(p):
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    return {}


def main():
    ap = argparse.ArgumentParser(description="1日講座の進み具合")
    ap.add_argument("--progress", default=os.path.join(LESSON_DIR, ".progress.json"))
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    for c in ("done", "undo"):
        s = sub.add_parser(c)
        s.add_argument("n", type=int)
    a = ap.parse_args()
    ls = lessons()
    nums = {n for n, _, _ in ls}
    prog = load(a.progress)
    if a.cmd in ("done", "undo"):
        if a.n not in nums:
            fail("レッスン番号は {} のどれか".format(sorted(nums)))
        if a.cmd == "done":
            prog[str(a.n)] = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
        else:
            prog.pop(str(a.n), None)
        with open(a.progress, "w", encoding="utf-8") as f:
            json.dump(prog, f, ensure_ascii=False, indent=2)
    nxt = None
    say("== 1日講座の進み具合")
    for n, fn, title in ls:
        mark = "[済]" if str(n) in prog else "[  ]"
        if nxt is None and str(n) not in prog:
            nxt = fn
        say("{} {}".format(mark, title))
    done = sum(1 for n, _, _ in ls if str(n) in prog)
    say("{} / {} 終了".format(done, len(ls)))
    say("次: lessons/" + nxt if nxt else "全部終わりました。lessons/08_next_kits.md の次のキットへどうぞ。")


if __name__ == "__main__":
    main()
