# 動作確認の記録

確認日時: 2026-12-05 07:40〜07:50（JST）
環境: macOS（arm64） / Python 3.9.6 / Claude Code 2.1.336

## まとめて実行（bash scripts/run_tests.sh）

20項目 OK / NG 0（終了コード 0）。中身：

- lint_kit.py でキット自身を点検（スキル8・担当3・settings.json、秘密情報なし）
- make_claude_md.py で見本の答えから CLAUDE.md を作成 → 点検 OK。【】が残った CLAUDE.md は NG（終了コード1）になること
- scaffold.py でスキル・担当のひな形を作成。同じ名前の上書き、半角小文字以外の名前は断ること
- ideas.py の import / add / status / report。点数の範囲外（4）は断ること。レポートのファイルが在ること
- schedule.py で段階1の設定ファイルを作り、生成された run_ideas-report.sh を手で1回動かして終了コード0・ログが残ること。plist を plutil -lint で確認
- 変な時刻（25:00）は断ること / course.py の記録

## 手で確かめたこと

- doctor.py：必須がそろった状態で終了コード0
- 段階2（claude -p）：schedule.py で作った run_daily-claude.sh を手で1回実行 → 終了コード0、Claude が reports/today_pick.md を書いた（examples/today_pick_example.md がその実物）
- Claude Code（-p）をこのキットのフォルダで起動し、スキル8個（day1-course / kit-check / make-claude-md / make-skill / make-subagent / schedule-setup / starter-setup / yt-idea-notebook）と担当3人（tutor / reviewer / idea-scout）が読み込まれていることを確認

## 確かめていないこと

- Windows・Linux での実行（コマンドは公式ドキュメントに沿って書いていますが、実機では未確認）
- launchd / cron への実際の登録（キットは登録しない設計のため。plist の形式だけ確認）
- 対話モードでの各スキルの会話の流れ（人が答える部分）
