#!/bin/bash
# キットの動作確認をまとめて実行する（APIキー不要・ネット不要・何も登録しない）
# 使い方: bash scripts/run_tests.sh
set -u
KIT="$(cd "$(dirname "$0")/.." && pwd)"
T="$(mktemp -d)"
PASS=0; FAIL=0
ok()   { echo "OK   $1"; PASS=$((PASS+1)); }
ng()   { echo "NG   $1"; FAIL=$((FAIL+1)); }
expect() { # expect <期待する終了コード> <説明> <コマンド...>
  local want=$1 desc=$2; shift 2
  "$@" > "$T/out.txt" 2>&1; local got=$?
  if [ "$got" = "$want" ]; then ok "$desc"; else ng "$desc (exit=$got, 期待=$want)"; sed 's/^/     /' "$T/out.txt" | head -5; fi
}
cd "$KIT"
expect 0 "キット自身の点検 (lint_kit)" python3 scripts/lint_kit.py
expect 0 "見本の CLAUDE.md を作る"   python3 scripts/make_claude_md.py build --answers examples/claude_md_answers.json --out "$T/w/CLAUDE.md"
expect 1 "壊れた CLAUDE.md を NG にする" bash -c "printf -- '- 場所: 【ここ】\n' > '$T/bad.md'; python3 scripts/make_claude_md.py check '$T/bad.md'"
expect 0 "スキルのひな形"            python3 scripts/scaffold.py skill --root "$T/w" --name test-skill --description "テスト用のスキルです。「テストして」と言われたら使う。"
expect 0 "担当のひな形"              python3 scripts/scaffold.py agent --root "$T/w" --name test-agent --description "テスト用の担当です。「テスト担当」と頼まれたら使う。" --tools Read --model sonnet
expect 1 "同じ名前は上書きしない"    python3 scripts/scaffold.py skill --root "$T/w" --name test-skill --description "テスト用のスキルです。上書きのテスト。"
expect 1 "変な名前は断る"            python3 scripts/scaffold.py skill --root "$T/w" --name "Bad Name" --description "テスト用のスキルです。名前のテスト。"
expect 0 "作ったものの点検"          python3 scripts/lint_kit.py --root "$T/w"
expect 0 "ネタ帳に見本を読み込む"    python3 scripts/ideas.py --dir "$T/w" --today 2026-12-05 import examples/ideas_sample.json
expect 0 "ネタを追加"                python3 scripts/ideas.py --dir "$T/w" --today 2026-12-05 add "テストのネタ" --score 3 3 3
expect 1 "点数の範囲外は断る"        python3 scripts/ideas.py --dir "$T/w" add "範囲外" --score 4 1 1
expect 0 "状態を変える"              python3 scripts/ideas.py --dir "$T/w" --today 2026-12-05 status 1 台本中
expect 0 "レポートを書く"            python3 scripts/ideas.py --dir "$T/w" --today 2026-12-05 report
[ -f "$T/w/reports/ideas-2026-12-05.md" ] && ok "レポートのファイルが在る" || ng "レポートのファイルが無い"
expect 0 "定期実行の設定ファイル（段階1）" python3 scripts/schedule.py --kind script --workdir "$T/w" --time 07:00 --out "$T/w/schedule"
expect 0 "生成した run_*.sh を手で1回動かす" /bin/bash "$T/w/schedule/run_ideas-report.sh"
ls "$T/w/logs/"ideas-report-*.log > /dev/null 2>&1 && ok "ログが残っている" || ng "ログが無い"
if command -v plutil > /dev/null; then expect 0 "plist の形 (plutil)" plutil -lint "$T/w/schedule/com.tatsumi.ideas-report.plist"; fi
expect 1 "変な時刻は断る"            python3 scripts/schedule.py --kind script --workdir "$T/w" --time 25:00 --out "$T/x"
expect 0 "進み具合の記録"            python3 scripts/course.py --progress "$T/p.json" done 0
echo "----"
echo "合計: OK $PASS / NG $FAIL   （作業用の一時フォルダ: ${T}）"
[ "$FAIL" = 0 ]
