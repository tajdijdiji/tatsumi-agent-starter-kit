#!/bin/bash
# 自動生成: scripts/schedule.py （定期実行はホームから動くので、パスは全部絶対パス）
set -u
mkdir -p /Users/yourname/my-youtube/logs
LOG=/Users/yourname/my-youtube/logs/ideas-report-$(date +%Y%m%d).log
echo "== start $(date)" >> "$LOG"
/usr/bin/python3 /Users/yourname/tatsumi-agent-starter-kit/scripts/ideas.py --dir /Users/yourname/my-youtube report >> "$LOG" 2>&1
CODE=$?
echo "== end $(date) exit=$CODE" >> "$LOG"
exit $CODE
