#!/usr/bin/env python3
"""YouTube ネタ帳（最初のエージェントの「道具」）。APIキー不要・標準ライブラリだけ。

データは <作業フォルダ>/ideas/ideas.json に1つのファイルで保存します。

使い方（--dir には作業フォルダの絶対パス）:
  python3 scripts/ideas.py --dir ~/my-youtube add "固定費を月1万円下げる5つの順番" \
      --who "一人暮らしの20代" --pain "毎月お金が残らない" --tags 節約 固定費 --score 3 2 3
  python3 scripts/ideas.py --dir ~/my-youtube list
  python3 scripts/ideas.py --dir ~/my-youtube status 2 撮影済み
  python3 scripts/ideas.py --dir ~/my-youtube report          # 今日のレポートを reports/ に書く
  python3 scripts/ideas.py --dir ~/my-youtube import examples/ideas_sample.json   # 見本を読み込む

点数（--score）は3つ、各1〜3:
  1つ目 悩みの具体さ（だれの・どんな困りごとか、はっきりしているか）
  2つ目 自分が話せるか（経験・調べた材料があるか）
  3つ目 探されそうか（その言葉で検索・おすすめに出そうか。推測でよい）
"""
import argparse
import datetime as dt
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kitlib import fail, say  # noqa: E402

STATUSES = ["ネタ", "台本中", "撮影済み", "公開済み", "見送り"]


def paths(d):
    d = os.path.abspath(os.path.expanduser(d))
    return d, os.path.join(d, "ideas", "ideas.json"), os.path.join(d, "reports")


def load(db):
    if not os.path.exists(db):
        return []
    with open(db, encoding="utf-8") as f:
        return json.load(f)


def save(db, items):
    os.makedirs(os.path.dirname(db), exist_ok=True)
    tmp = db + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)
    os.replace(tmp, db)


def total(it):
    return sum(it.get("score", [0, 0, 0]))


def valid_score(s):
    if s is None:
        return [2, 2, 2]
    if len(s) != 3 or any(x not in (1, 2, 3) for x in s):
        fail("--score は 1〜3 の数を3つ（例: --score 3 2 3）")
    return list(s)


def cmd_add(a, db):
    items = load(db)
    if any(it["title"] == a.title for it in items):
        fail("同じタイトルがもう在ります: " + a.title)
    new_id = max([it["id"] for it in items] or [0]) + 1
    items.append({
        "id": new_id, "title": a.title, "who": a.who or "", "pain": a.pain or "",
        "tags": a.tags or [], "score": valid_score(a.score), "status": "ネタ",
        "added": a.today, "updated": a.today,
    })
    save(db, items)
    say("追加しました #{}: {}（合計 {}点）".format(new_id, a.title, total(items[-1])))


def cmd_import(a, db):
    with open(a.file, encoding="utf-8") as f:
        src = json.load(f)
    items = load(db)
    titles = {it["title"] for it in items}
    n = 0
    for s in src:
        if s["title"] in titles:
            continue
        n += 1
        items.append({
            "id": max([it["id"] for it in items] or [0]) + 1, "title": s["title"],
            "who": s.get("who", ""), "pain": s.get("pain", ""), "tags": s.get("tags", []),
            "score": valid_score(s.get("score")), "status": s.get("status", "ネタ"),
            "added": s.get("added", a.today), "updated": s.get("updated", a.today),
        })
    save(db, items)
    say("{}件 読み込みました（重複は飛ばしました）。いま {}件".format(n, len(items)))


def cmd_list(a, db):
    items = load(db)
    if not items:
        say("ネタ帳は空です。add で1つ追加してみましょう。")
        return
    for it in sorted(items, key=lambda x: (-total(x), x["id"])):
        if a.all is False and it["status"] in ("公開済み", "見送り"):
            continue
        say("#{:<3} {}点 [{}] {}".format(it["id"], total(it), it["status"], it["title"]))


def cmd_status(a, db):
    if a.status not in STATUSES:
        fail("状態は " + " / ".join(STATUSES) + " のどれか")
    items = load(db)
    for it in items:
        if it["id"] == a.id:
            it["status"] = a.status
            it["updated"] = a.today
            save(db, items)
            say("#{} を「{}」にしました".format(a.id, a.status))
            return
    fail("#{} が見つかりません".format(a.id))


def cmd_report(a, db, reports):
    items = load(db)
    today = dt.date.fromisoformat(a.today)
    active = [it for it in items if it["status"] not in ("公開済み", "見送り")]
    top = sorted([it for it in active if it["status"] == "ネタ"], key=lambda x: (-total(x), x["id"]))[:3]
    stale = [it for it in active if it["status"] != "ネタ"
             and (today - dt.date.fromisoformat(it["updated"])).days >= 7]
    count = {s: sum(1 for it in items if it["status"] == s) for s in STATUSES}
    lines = ["# ネタ帳レポート {}".format(a.today), "",
             "## いまの数", ""]
    lines += ["- {}: {}件".format(s, count[s]) for s in STATUSES]
    lines += ["", "## 次に台本にするとよさそうな3本（点数順）", ""]
    if top:
        for it in top:
            lines.append("- #{} {}（{}点）".format(it["id"], it["title"], total(it)))
            if it["who"] or it["pain"]:
                lines.append("  - だれの・どんな悩み: {} / {}".format(it["who"] or "未記入", it["pain"] or "未記入"))
    else:
        lines.append("- ネタの状態のものがありません。新しく追加しましょう")
    lines += ["", "## 7日以上止まっているもの", ""]
    lines += ["- #{} [{}] {}（最終更新 {}）".format(it["id"], it["status"], it["title"], it["updated"]) for it in stale] \
        or ["- ありません"]
    lines += ["", "> このレポートは点数の並べ替えです。最後に選ぶのはあなたです。", ""]
    os.makedirs(reports, exist_ok=True)
    out = os.path.join(reports, "ideas-{}.md".format(a.today))
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    say("レポートを書きました: " + out)


def main():
    ap = argparse.ArgumentParser(description="YouTube ネタ帳")
    ap.add_argument("--dir", required=True, help="作業フォルダの絶対パス")
    ap.add_argument("--today", default=dt.date.today().isoformat(), help="試験用に日付を固定するとき YYYY-MM-DD")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("add")
    p.add_argument("title")
    p.add_argument("--who")
    p.add_argument("--pain")
    p.add_argument("--tags", nargs="*")
    p.add_argument("--score", nargs=3, type=int)
    p = sub.add_parser("import")
    p.add_argument("file")
    p = sub.add_parser("list")
    p.add_argument("--all", action="store_true")
    p = sub.add_parser("status")
    p.add_argument("id", type=int)
    p.add_argument("status")
    sub.add_parser("report")
    a = ap.parse_args()
    try:
        dt.date.fromisoformat(a.today)
    except ValueError:
        fail("--today は YYYY-MM-DD の形で")
    _, db, reports = paths(a.dir)
    {"add": lambda: cmd_add(a, db), "import": lambda: cmd_import(a, db), "list": lambda: cmd_list(a, db),
     "status": lambda: cmd_status(a, db), "report": lambda: cmd_report(a, db, reports)}[a.cmd]()


if __name__ == "__main__":
    main()
