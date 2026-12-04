#!/bin/bash
# 自動生成: scripts/schedule.py （定期実行はホームから動くので、パスは全部絶対パス）
set -u
mkdir -p /Users/yourname/my-youtube/logs
LOG=/Users/yourname/my-youtube/logs/daily-claude-$(date +%Y%m%d).log
echo "== start $(date)" >> "$LOG"
cd /Users/yourname/my-youtube && /Users/yourname/.local/bin/claude -p 'reports/ の今日のネタ帳レポートを読んで、次に台本にする1本と理由を3行で reports/today_pick.md に書いて' --allowedTools Read,Write,Glob --permission-mode dontAsk >> "$LOG" 2>&1
CODE=$?
echo "== end $(date) exit=$CODE" >> "$LOG"
exit $CODE
