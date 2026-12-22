#!/usr/bin/env python3
"""SessionStart hook: count auto-memory files that look ready for cleanup.

Prints nothing when there are no candidates. Never edits or deletes files.
Criteria:
  - expired: frontmatter `expires: YYYY-MM-DD` is before today
  - stale project: type project, no expires (write `expires: none` for a lasting policy), file not modified for STALE_DAYS
  - large: over LARGE_BYTES
  - piled corrections: CORR_MIN or more lines with 訂正 / superseded / 撤回
  - index: MEMORY.md links to a missing file, or a file is not in MEMORY.md
"""
import datetime
import json
import os
import re
import subprocess
import sys
import time

LARGE_BYTES = 8000
CORR_MIN = 3
STALE_DAYS = 30
SKIP = {"MEMORY.md", "captain-resume.md"}


def memory_dir(cwd):
    roots = []
    try:
        top = subprocess.run(["git", "-C", cwd, "rev-parse", "--show-toplevel"],
                             capture_output=True, text=True, timeout=5).stdout.strip()
        if top:
            roots.append(top)
    except Exception:
        pass
    roots.append(cwd)
    for r in roots:
        d = os.path.expanduser("~/.claude/projects/" + re.sub(r"[^A-Za-z0-9]", "-", r) + "/memory")
        if os.path.isdir(d):
            return d
    return None


def frontmatter(text):
    m = re.match(r"---\n(.*?)\n---", text, re.S)
    return m.group(1) if m else ""


def main():
    try:
        payload = json.load(sys.stdin)
    except Exception:
        payload = {}
    d = memory_dir(payload.get("cwd") or os.getcwd())
    if not d:
        return
    today = datetime.date.today()
    now = time.time()
    found = {"期限切れ": [], "古い project": [], "8KB 超": [], "訂正が 3 回以上": [], "索引のずれ": []}
    files = sorted(f for f in os.listdir(d) if f.endswith(".md"))
    for f in files:
        if f in SKIP:
            continue
        p = os.path.join(d, f)
        text = open(p, encoding="utf-8", errors="replace").read()
        fm = frontmatter(text)
        exp = re.search(r"^\s*expires:\s*['\"]?(\d{4}-\d{2}-\d{2})", fm, re.M)
        if exp:
            try:
                if datetime.date.fromisoformat(exp.group(1)) < today:
                    found["期限切れ"].append(f)
            except ValueError:
                pass
        elif not re.search(r"^\s*expires:", fm, re.M) and re.search(r"^\s*type:\s*project", fm, re.M) and now - os.path.getmtime(p) > STALE_DAYS * 86400:
            found["古い project"].append(f)
        if len(text.encode("utf-8")) > LARGE_BYTES:
            found["8KB 超"].append(f)
        if sum(1 for line in text.splitlines() if re.search(r"訂正|superseded|撤回", line)) >= CORR_MIN:
            found["訂正が 3 回以上"].append(f)
    idx = os.path.join(d, "MEMORY.md")
    if os.path.exists(idx):
        linked = set(re.findall(r"\]\(([^)]+\.md)\)", open(idx, encoding="utf-8").read()))
        found["索引のずれ"] += [f"{x}（ファイルなし）" for x in sorted(linked) if not os.path.exists(os.path.join(d, x))]
        found["索引のずれ"] += [f"{x}（索引なし）" for x in files if x != "MEMORY.md" and x not in linked]
    hits = {k: v for k, v in found.items() if v}
    if not hits:
        return
    n = len({x for v in hits.values() for x in v})
    lines = [f"memory の整理候補 {n} 件（{d}）。" + "・".join(f"{k} {len(v)}" for k, v in hits.items())]
    for k, v in hits.items():
        lines.append(f"- {k}: " + ", ".join(v[:12]) + (" ほか" if len(v) > 12 else ""))
    lines.append("作業の区切りで候補だけを読み、1 つのチケットの終わった状態・1 回きりの出来事・文字どおりに読むと誤る記述を、消す・直す案にしてユーザーに出す（了承の後に消す。消す前に他でも使える事実は残すメモに移す）。")
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": "\n".join(lines)}}, ensure_ascii=False))


if __name__ == "__main__":
    main()
