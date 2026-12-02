#!/usr/bin/env python3
"""Count how often each skill was used in recent Claude Code sessions.

A use is a Skill tool call or a /<skill> slash command in an interactive
session or one of its subagents; headless sessions (sdk-* entrypoint) are
skipped, since nobody chose a skill there. Prints `uses<TAB>sessions<TAB>owned<TAB>name` for every skill
under ~/.claude/skills, most used first.

  usage.py [--days N] [--unused]
"""
import argparse
import collections
import glob
import json
import os
import re
import time

SKILLS_DIR = os.path.expanduser("~/.claude/skills")
PROJECTS_DIR = os.path.expanduser("~/.claude/projects")
COMMAND = re.compile(r"<command-name>/?([\w:.-]+)</command-name>")


def owned(name):
    """A skill this workflow may edit: a real directory whose frontmatter has category."""
    path = os.path.join(SKILLS_DIR, name)
    if os.path.islink(path):
        return False
    try:
        with open(os.path.join(path, "SKILL.md"), encoding="utf-8") as f:
            head = f.read(2000)
    except OSError:
        return False
    match = re.match(r"---\n(.*?)\n---", head, re.S)
    return bool(match and re.search(r"^category:", match.group(1), re.M))


def installed():
    return sorted(
        n for n in os.listdir(SKILLS_DIR)
        if not n.startswith(".") and os.path.isfile(os.path.join(SKILLS_DIR, n, "SKILL.md"))
    )


def count(days):
    cutoff = time.time() - days * 86400
    uses, sessions = collections.Counter(), collections.defaultdict(set)
    for path in glob.glob(os.path.join(PROJECTS_DIR, "*", "**", "*.jsonl"), recursive=True):
        if os.path.getmtime(path) < cutoff:
            continue
        found = []
        with open(path, encoding="utf-8", errors="ignore") as f:
            for raw in f:
                if '"Skill"' not in raw and "<command-name>" not in raw and '"entrypoint"' not in raw:
                    continue
                try:
                    rec = json.loads(raw)
                except ValueError:
                    continue
                if str(rec.get("entrypoint", "")).startswith("sdk"):
                    found = []
                    break
                content = (rec.get("message") or {}).get("content")
                if isinstance(content, str):
                    found += COMMAND.findall(content)
                elif isinstance(content, list):
                    for block in content:
                        if isinstance(block, dict) and block.get("type") == "tool_use" \
                                and block.get("name") == "Skill":
                            found.append(str((block.get("input") or {}).get("skill", "")))
        # A subagent transcript sits under <session>/subagents/; count it
        # toward its parent session.
        session = os.path.relpath(path, PROJECTS_DIR).split(os.sep)
        session = os.path.splitext(os.sep.join(session[:2]))[0]
        for name in found:
            name = name.split(":")[-1]
            uses[name] += 1
            sessions[name].add(session)
    return uses, sessions


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--days", type=int, default=30)
    parser.add_argument("--unused", action="store_true", help="only skills with no use")
    args = parser.parse_args()
    uses, sessions = count(args.days)
    rows = [(uses[n], len(sessions[n]), "owned" if owned(n) else "-", n) for n in installed()]
    rows.sort(key=lambda r: (-r[0], r[3]))
    for row in rows:
        if args.unused and row[0]:
            continue
        print("\t".join(map(str, row)))


if __name__ == "__main__":
    main()
