#!/usr/bin/env python3
"""定期実行の「設定ファイル」を作る（登録はしません。登録はあなたが手で行います）。

2つの段階があります。
  段階1 script : 毎朝、ネタ帳レポートを作る（Python だけ。Claude の利用枠を使わない）
  段階2 claude : 毎朝、Claude Code に決まった仕事を頼む（claude -p を使う。利用枠を使う）

使い方:
  python3 scripts/schedule.py --kind script --workdir ~/my-youtube --time 07:00 --out ~/my-youtube/schedule
  python3 scripts/schedule.py --kind claude --workdir ~/my-youtube --time 07:30 --out ~/my-youtube/schedule \
      --prompt "ネタ帳レポートを読んで、台本にする1本を選び、理由を reports/ に書いて"

出力（--out の中）:
  com.tatsumi.<名前>.plist   Mac の launchd 用
  crontab.txt               Mac / Linux の cron 用 1行
  windows_schtasks.txt      Windows のタスク スケジューラ用コマンド
  run_<名前>.sh             実際に動く中身（ログを <workdir>/logs に残す）
  HOWTO.txt                 登録・止め方の手順
"""
import argparse
import os
import re
import shlex
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kitlib import KIT_ROOT, NAME_RE, fail, say  # noqa: E402

PLIST = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key>
  <string>{label}</string>
  <key>ProgramArguments</key>
  <array>
    <string>/bin/bash</string>
    <string>{runner}</string>
  </array>
  <key>StartCalendarInterval</key>
  <dict>
    <key>Hour</key>
    <integer>{hour}</integer>
    <key>Minute</key>
    <integer>{minute}</integer>
  </dict>
  <key>StandardOutPath</key>
  <string>{logdir}/{name}.launchd.log</string>
  <key>StandardErrorPath</key>
  <string>{logdir}/{name}.launchd.log</string>
</dict>
</plist>
"""


def xml_escape(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def main():
    ap = argparse.ArgumentParser(description="定期実行の設定ファイルを作る（登録はしない）")
    ap.add_argument("--kind", choices=["script", "claude"], required=True)
    ap.add_argument("--workdir", required=True, help="作業フォルダ（絶対パスか ~ から）")
    ap.add_argument("--time", default="07:00", help="毎日の時刻 HH:MM")
    ap.add_argument("--out", required=True, help="設定ファイルを書き出すフォルダ")
    ap.add_argument("--name", default=None, help="ジョブの名前（半角小文字・数字・ハイフン）")
    ap.add_argument("--prompt", default="ネタ帳レポートを読んで、次に台本にする1本と理由を3行で reports/ に書いて")
    ap.add_argument("--claude-bin", default=None, help="claude の絶対パス（省略時は自動で探す）")
    ap.add_argument("--allowed-tools", default="Read,Write,Glob,Bash(python3 *)",
                    help="claude -p に許す道具（必要最小限に）")
    a = ap.parse_args()

    workdir = os.path.abspath(os.path.expanduser(a.workdir))
    out = os.path.abspath(os.path.expanduser(a.out))
    m = re.match(r"^([01]?\d|2[0-3]):([0-5]\d)$", a.time)
    if not m:
        fail("--time は 07:00 のように HH:MM で")
    hour, minute = int(m.group(1)), int(m.group(2))
    name = a.name or ("ideas-report" if a.kind == "script" else "daily-claude")
    if not NAME_RE.match(name):
        fail("--name は半角の小文字・数字・ハイフンで")
    logdir = os.path.join(workdir, "logs")
    py = shutil.which("python3") or sys.executable
    ideas = os.path.join(KIT_ROOT, "scripts", "ideas.py")

    if a.kind == "script":
        body = "{} {} --dir {} report".format(shlex.quote(py), shlex.quote(ideas), shlex.quote(workdir))
    else:
        claude = a.claude_bin or shutil.which("claude")
        if not claude:
            fail("claude が見つかりません。--claude-bin に絶対パスを渡してください（ターミナルで which claude）")
        # 定期実行では「はい／いいえ」の確認に誰も答えられないので、
        # 許す道具を最小限に決めて、それ以外は自動で断る（dontAsk）設定にする
        body = "cd {wd} && {cl} -p {pr} --allowedTools {tools} --permission-mode dontAsk".format(
            wd=shlex.quote(workdir), cl=shlex.quote(claude), pr=shlex.quote(a.prompt),
            tools=shlex.quote(a.allowed_tools))

    os.makedirs(out, exist_ok=True)
    runner = os.path.join(out, "run_{}.sh".format(name))
    with open(runner, "w", encoding="utf-8") as f:
        f.write("#!/bin/bash\n"
                "# 自動生成: scripts/schedule.py （定期実行はホームから動くので、パスは全部絶対パス）\n"
                "set -u\n"
                "mkdir -p {logdir}\n"
                "LOG={logdir}/{name}-$(date +%Y%m%d).log\n"
                "echo \"== start $(date)\" >> \"$LOG\"\n"
                "{body} >> \"$LOG\" 2>&1\n"
                "CODE=$?\n"
                "echo \"== end $(date) exit=$CODE\" >> \"$LOG\"\n"
                "exit $CODE\n".format(logdir=shlex.quote(logdir), name=name, body=body))
    os.chmod(runner, 0o755)

    label = "com.tatsumi.{}".format(name)
    plist = os.path.join(out, label + ".plist")
    with open(plist, "w", encoding="utf-8") as f:
        f.write(PLIST.format(label=label, runner=xml_escape(runner), hour=hour, minute=minute,
                             logdir=xml_escape(logdir), name=name))
    with open(os.path.join(out, "crontab.txt"), "w", encoding="utf-8") as f:
        f.write("{} {} * * * /bin/bash {}\n".format(minute, hour, shlex.quote(runner)))
    with open(os.path.join(out, "windows_schtasks.txt"), "w", encoding="utf-8") as f:
        f.write("REM Windows では run_*.sh の中身を .bat に書き直してから登録します（Git Bash があれば bash でも可）\n"
                "schtasks /Create /SC DAILY /TN \"{}\" /TR \"<あなたの .bat の絶対パス>\" /ST {:02d}:{:02d}\n"
                .format(label, hour, minute))
    with open(os.path.join(out, "HOWTO.txt"), "w", encoding="utf-8") as f:
        f.write(HOWTO.format(runner=runner, plist=plist, label=label, logdir=logdir, out=out,
                             time="{:02d}:{:02d}".format(hour, minute)))

    say("作りました（まだ登録していません）: " + out)
    for fn in sorted(os.listdir(out)):
        say("  - " + fn)
    say("まず手で1回動かして、ログを見てください: /bin/bash " + runner)
    say("登録の手順は HOWTO.txt に書きました。")


HOWTO = """定期実行の登録手順（毎日 {time}）

0. まず手で1回動かす（ここで失敗するものは、自動でも必ず失敗します）
   /bin/bash {runner}
   echo $?            ← 0 なら成功
   ls {logdir}        ← ログが増えていれば成功

1. Mac（おすすめ: launchd。スリープ中に時刻が来たら、起きたときに1回動きます）
   cp {plist} ~/Library/LaunchAgents/
   launchctl load ~/Library/LaunchAgents/{label}.plist
   launchctl list | grep {label}        ← 出れば登録済み
   止めるとき:
   launchctl unload ~/Library/LaunchAgents/{label}.plist

2. Mac / Linux（cron）
   crontab -e で開き、{out}/crontab.txt の1行を末尾に貼って保存
   止めるとき: crontab -e でその行を消す
   ※ cron はパソコンが眠っている時刻の分は動きません

3. Windows
   windows_schtasks.txt を読んで、タスク スケジューラに登録
   止めるとき: schtasks /Delete /TN "{label}"

注意
- 段階2（claude -p）の前に、作業フォルダで一度 claude を起動して「信頼する」を選んでおく
- パソコンを閉じる（スリープ）と動きません。画面を暗くするだけなら大丈夫です
- claude -p の定期実行は、Claude の利用枠を毎回使います。まずは1日1回から
- 「はい／いいえ」の確認には誰も答えられないので、許す道具は最小限にしています（--permission-mode dontAsk）
- --dangerously-skip-permissions は定期実行に使わないでください
"""

if __name__ == "__main__":
    main()
