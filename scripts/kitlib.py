"""キット共通の小さな道具（標準ライブラリだけで動きます）。"""
import os
import re
import sys

KIT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# スキル名・サブエージェント名に使ってよい形（半角の小文字・数字・ハイフン、64文字まで）
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")

# サブエージェントの model に書ける値（公式ドキュメント記載のもの）
AGENT_MODELS = ("inherit", "sonnet", "opus", "haiku", "fable")

# 秘密情報らしき文字列（見つけたら止める）
SECRET_PATTERNS = [
    ("Anthropic APIキー", re.compile(r"sk-ant-[A-Za-z0-9_\-]{10,}")),
    ("OpenAI APIキー", re.compile(r"sk-(?:proj-)?[A-Za-z0-9]{20,}")),
    ("Google APIキー", re.compile(r"AIza[0-9A-Za-z_\-]{30,}")),
    ("GitHubトークン", re.compile(r"gh[pousr]_[A-Za-z0-9]{30,}")),
    ("Discordトークン", re.compile(r"[MN][A-Za-z\d]{23,}\.[\w-]{6}\.[\w-]{27,}")),
]


def say(msg):
    print(msg, flush=True)


def fail(msg, code=1):
    print("NG: " + msg, file=sys.stderr, flush=True)
    sys.exit(code)


def parse_frontmatter(text):
    """先頭の --- で囲まれた部分を {key: value} にする（1行1項目のかんたんな形だけ対応）。

    戻り値: (dict または None, 本文)
    """
    if not text.startswith("---"):
        return None, text
    lines = text.splitlines()
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return None, text
    data = {}
    key = None
    for raw in lines[1:end]:
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        m = re.match(r"^([A-Za-z_][A-Za-z0-9_-]*):\s*(.*)$", raw)
        if m:
            key = m.group(1)
            val = m.group(2).strip()
            if len(val) >= 2 and val[0] == val[-1] and val[0] in "\"'":
                val = val[1:-1]
            data[key] = val
        elif key and raw.startswith((" ", "\t")):
            # 折り返し・リスト（tools: の - Read など）は前の項目につなげる
            data[key] = (data[key] + " " + raw.strip()).strip()
    return data, "\n".join(lines[end + 1:])


def find_secrets(text):
    hits = []
    for label, pat in SECRET_PATTERNS:
        for m in pat.finditer(text):
            s = m.group(0)
            hits.append((label, s[:6] + "..." ))  # 全文は画面に出さない
    return hits


def write_new(path, content, force=False):
    if os.path.exists(path) and not force:
        fail("すでに在ります（上書きしません）: " + path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
