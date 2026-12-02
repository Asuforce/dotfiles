#!/usr/bin/env python3
"""Run the skill-retro skill in the background when a Claude Code session ends.

SessionEnd detaches a child and returns at once. The child reads the finished
session's transcript and starts a headless `claude -p` that follows
llm/skills/skill-retro/SKILL.md ("After a session ends") with read-only tools
and answers with the new SKILL.md contents as JSON. This script checks each
change (an owned or new skill, the frontmatter shape, at most MAX_CHANGES) and
writes it; Claude Code would refuse the model's own writes under ~/.claude
without a permission bypass. A replaced SKILL.md keeps its old copy in
~/.claude/skills/.archive/<name>.<stamp>/, so any edit can be undone.

Skipped: headless sessions (including this child's own), sessions with fewer
than MIN_TURNS user prompts, and a session already handled up to the same line.
SKILL_RETRO=0 turns the hook off.

Models are tried cheapest first (SKILL_RETRO_MODELS, default "haiku,sonnet";
SKILL_RETRO_MODEL names a single one). A reply moves on to the next model when
the run fails, it has no changes JSON, a change is refused, a change drops more
than MAX_DROPPED lines of an existing skill, or the model sets "escalate": true.
The last model's reply is applied as far as the checks allow.
"""
import datetime
import json
import os
import re
import subprocess
import sys
import time

HOME = os.path.expanduser("~")
SKILLS_DIR = os.path.join(HOME, ".claude", "skills")
ARCHIVE_DIR = os.path.join(SKILLS_DIR, ".archive")
STATE_DIR = os.path.join(os.environ.get("XDG_STATE_HOME") or os.path.join(HOME, ".local", "state"), "skill-retro")
SKILL_FILE = os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "skills", "skill-retro", "SKILL.md")
CHILD_ENV = "SKILL_RETRO_CHILD"
MODELS = [m for m in (os.environ.get("SKILL_RETRO_MODEL")
                      or os.environ.get("SKILL_RETRO_MODELS", "haiku,sonnet")).split(",") if m]
MAX_DROPPED = 3
MIN_TURNS = 4
MAX_CHARS = 120_000
MSG_CHARS = 4_000
TIMEOUT = 900
MAX_CHANGES = 3
MAX_LINES = 120
NAME = re.compile(r"^[a-z0-9][a-z0-9-]{1,63}$")
NOISE = re.compile(r"<(system-reminder|task-notification|local-command-[a-z]+)>.*?</\1>", re.S)


def log(msg):
    os.makedirs(STATE_DIR, exist_ok=True)
    with open(os.path.join(STATE_DIR, "retro.log"), "a", encoding="utf-8") as f:
        f.write(f"{datetime.datetime.now().isoformat(timespec='seconds')} {msg}\n")


def text_of(content):
    if isinstance(content, str):
        return content
    parts = []
    for block in content if isinstance(content, list) else []:
        if not isinstance(block, dict):
            continue
        if block.get("type") == "text":
            parts.append(block.get("text", ""))
        elif block.get("type") == "tool_use":
            parts.append(f"[tool {block.get('name')}: {json.dumps(block.get('input'), ensure_ascii=False)[:300]}]")
        elif block.get("type") == "tool_result" and block.get("is_error"):
            body = block.get("content")
            body = body if isinstance(body, str) else text_of(body)
            parts.append(f"[tool error: {body[:500]}]")
    return "\n".join(parts)


def read_transcript(path):
    """Return (session_id, cwd, user_turns, lines, headless)."""
    session, cwd, turns, lines = "", "", 0, []
    with open(path, encoding="utf-8", errors="ignore") as f:
        for raw in f:
            try:
                rec = json.loads(raw)
            except ValueError:
                continue
            if str(rec.get("entrypoint", "")).startswith("sdk"):
                return session, cwd, 0, [], True
            session = session or rec.get("sessionId", "")
            cwd = cwd or rec.get("cwd", "")
            kind = rec.get("type")
            if kind not in ("user", "assistant") or rec.get("isSidechain") or rec.get("isMeta") \
                    or rec.get("isCompactSummary"):
                continue
            content = (rec.get("message") or {}).get("content")
            text = NOISE.sub("", text_of(content)).strip()
            if not text:
                continue
            if kind == "user" and (isinstance(content, str) or any(
                    isinstance(b, dict) and b.get("type") == "text" for b in content or [])):
                turns += 1
            lines.append(("U: " if kind == "user" else "A: ") + text[:MSG_CHARS])
    return session, cwd, turns, lines, False


def owned_skills():
    """Real skill directories whose frontmatter carries category: the ones this may edit."""
    found = {}
    for name in sorted(os.listdir(SKILLS_DIR)):
        path = os.path.join(SKILLS_DIR, name)
        if name.startswith(".") or os.path.islink(path):
            continue
        try:
            with open(os.path.join(path, "SKILL.md"), encoding="utf-8") as f:
                body = f.read()
        except OSError:
            continue
        head = re.match(r"---\n(.*?)\n---", body, re.S)
        if head and re.search(r"^category:", head.group(1), re.M):
            found[name] = body
    return found


def describe(name, body):
    match = re.search(r"^description:\s*(.*)$", body, re.M)
    return f"- {name}: {match.group(1).strip() if match else ''}"


def parse_reply(out):
    """The last JSON object in the reply that carries a "changes" list, or None."""
    for match in reversed(list(re.finditer(r"\{.*\}", out, re.S))):
        start = match.group(0)
        for i in range(len(start)):
            if start[i] != "{":
                continue
            try:
                data = json.loads(start[i:])
            except ValueError:
                continue
            if isinstance(data, dict) and isinstance(data.get("changes"), list):
                return data
    return None


def dropped_lines(change, owned):
    """How many non-blank lines of the existing skill the change leaves out."""
    if not isinstance(change, dict) or change.get("skill") not in owned:
        return 0
    new = set(str(change.get("content", "")).splitlines())
    return sum(1 for line in owned[change["skill"]].splitlines() if line.strip() and line not in new)


def ask(model, prompt, owned):
    """Return (reply, why to escalate or None). reply is None when unusable."""
    tools = "Read,Glob,Grep"
    try:
        result = subprocess.run(
            ["claude", "-p", "--model", model, "--setting-sources", "", "--no-session-persistence",
             "--tools", tools, "--allowedTools", tools, "--add-dir", SKILLS_DIR],
            input=prompt, capture_output=True, text=True, timeout=TIMEOUT, cwd=SKILLS_DIR,
            env={**os.environ, CHILD_ENV: "1", "CTXDB_CHILD": "1"},
        )
    except (OSError, subprocess.TimeoutExpired) as err:
        return None, f"failed: {err}"
    if result.returncode != 0:
        return None, f"exited {result.returncode}: {(result.stderr or result.stdout).strip()[-200:]}"
    reply = parse_reply(result.stdout or "")
    if reply is None:
        return None, f"no changes JSON: {(result.stdout or '').strip()[-200:]}"
    changes = reply["changes"]
    if reply.get("escalate"):
        return reply, "asked to escalate"
    if len(changes) > MAX_CHANGES:
        return reply, f"{len(changes)} changes"
    for change in changes:
        why = problem(change, owned)
        if why:
            return reply, f"refused {why}"
        if dropped_lines(change, owned) > MAX_DROPPED:
            return reply, f"{change['skill']}: drops {dropped_lines(change, owned)} lines"
    return reply, None


def problem(change, owned):
    """Why a proposed change may not be written, or None."""
    if not isinstance(change, dict):
        return "not an object"
    name, body = change.get("skill"), change.get("content")
    if not isinstance(name, str) or not NAME.match(name):
        return f"bad name {name!r}"
    if not isinstance(body, str):
        return f"{name}: no content"
    path = os.path.join(SKILLS_DIR, name)
    if name not in owned and (os.path.lexists(path)):
        return f"{name}: exists and is not owned"
    head = re.match(r"---\n(.*?)\n---\n", body, re.S)
    if not head:
        return f"{name}: no frontmatter"
    fields = dict(re.findall(r"^(name|description|category):\s*(.*)$", head.group(1), re.M))
    if fields.get("name") != name or not fields.get("description", "").startswith("Use when") \
            or not fields.get("category"):
        return f"{name}: frontmatter needs name, a 'Use when' description and category"
    if body.count("\n") > MAX_LINES:
        return f"{name}: longer than {MAX_LINES} lines"
    return None


def apply(changes, owned):
    stamp = time.strftime("%Y%m%dT%H%M%S")
    done, refused = [], []
    for change in changes[:MAX_CHANGES]:
        why = problem(change, owned)
        if why:
            refused.append(why)
            continue
        name, body = change["skill"], change["content"].rstrip("\n") + "\n"
        if owned.get(name) == body:
            continue
        if name in owned:
            dest = os.path.join(ARCHIVE_DIR, f"{name}.{stamp}")
            os.makedirs(dest, exist_ok=True)
            with open(os.path.join(dest, "SKILL.md"), "w", encoding="utf-8") as f:
                f.write(owned[name])
        os.makedirs(os.path.join(SKILLS_DIR, name), exist_ok=True)
        with open(os.path.join(SKILLS_DIR, name, "SKILL.md"), "w", encoding="utf-8") as f:
            f.write(body)
        done.append(name if name in owned else f"{name} (new)")
    refused += [f"over {MAX_CHANGES} changes"] if len(changes) > MAX_CHANGES else []
    return done, refused


def run(path):
    session, cwd, turns, lines, headless = read_transcript(path)
    if headless or turns < MIN_TURNS:
        return
    marker = os.path.join(STATE_DIR, "done", session or os.path.basename(path))
    try:
        with open(marker, encoding="utf-8") as f:
            if int(f.read().strip() or 0) >= len(lines):
                return
    except (OSError, ValueError):
        pass
    with open(SKILL_FILE, encoding="utf-8") as f:
        skill = f.read()
    before = owned_skills()
    transcript = "\n".join(lines)[-MAX_CHARS:]
    prompt = (
        "You are running headless after a Claude Code session ended. Follow the section "
        "\"After a session ends\" of the skill below. Your working directory is ~/.claude/skills.\n\n"
        f"Working directory of the session: {cwd}\n\n"
        "Skills you may edit (name: description):\n"
        + "\n".join(describe(n, b) for n, b in before.items())
        + "\n\n<skill>\n" + skill + "\n</skill>\n\n<transcript>\n" + transcript + "\n</transcript>\n"
    )
    reply, tried = None, []
    for model in MODELS:
        reply, why = ask(model, prompt, before)
        tried.append(f"{model}" + (f" ({why})" if why else ""))
        if why is None:
            break
    if reply is None:
        # No done marker, so the next end of this session tries again.
        log(f"{session}: no usable reply; tried {', '.join(tried)}")
        return
    done, refused = apply(reply["changes"], before)
    os.makedirs(os.path.dirname(marker), exist_ok=True)
    with open(marker, "w", encoding="utf-8") as f:
        f.write(str(len(lines)))
    log(f"{session}: {' -> '.join(tried)}; changed {', '.join(done) or 'nothing'}"
        + (f"; refused {'; '.join(refused)}" if refused else ""))


def hook():
    if os.environ.get(CHILD_ENV) or os.environ.get("SKILL_RETRO") == "0":
        return
    if os.environ.get("CLAUDE_CODE_ENTRYPOINT", "").startswith("sdk"):
        return
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return
    path = event.get("transcript_path") or ""
    if event.get("hook_event_name") != "SessionEnd" or not os.path.isfile(path):
        return
    os.makedirs(STATE_DIR, exist_ok=True)
    out = open(os.path.join(STATE_DIR, "retro.log"), "a")
    subprocess.Popen(
        [sys.executable, os.path.abspath(__file__), "run", path],
        stdin=subprocess.DEVNULL, stdout=out, stderr=out,
        start_new_session=True, env={**os.environ, CHILD_ENV: "1"},
    )


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "run":
        run(sys.argv[2])
    else:
        hook()
