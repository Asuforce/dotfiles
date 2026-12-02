---
name: goal-runner
description: Pursue a goal that spans many days in one long session, with subagents doing the work and a dated wiki as memory.
disable-model-invocation: true
---

# goal-runner

The main chat owns one long-running goal. It decides, talks to the user and keeps the wiki; subagents do the reading, running and writing. Two questions ride along with every task: how to finish this one, and what change to the environment would make the next one go better.

```text
user ─▶ main chat ── brief (goal, scope, limits, output) ──▶ subagent (fresh, background)
          │  ▲                                                   │
          │  └──────────── hand-back (claims) ◀─────────────────┘
          │  verify claims, decide
          ▼
        wiki: index.md, log.md, one page per topic   (survives /compact and new sessions)
```

## Start or resume

1. Find the wiki. Look for an `index.md` with a `log.md` beside it in the goal's repository (`docs/wiki/`, `wiki/`) or a path the user names. If one exists, read `index.md`, the last entries of `log.md`, and the pages the goal touches before doing anything else.
2. If none exists, agree a location with the user before the first write.
3. If the previous session ended with work the wiki does not record, write that first and say so once.

## The wiki

- `index.md` lists every page with a link and one line, grouped by topic.
- `log.md` gets one dated line per decision or event, newest last: date, what was decided, who confirmed it, and the basis stated in the conversation. Do not infer a basis nobody gave.
- Every other page covers one thing (a decision, a recurring problem, a component, a runbook) and links its neighbours.
- Write history, not the present: date every claim ("On 2026-12-02, ..."), cite the commit a code claim was true at (`owner/repo@abc1234`), and never write "currently" or "now" about code without one. When something changes, add a new dated claim and mark the old one superseded; do not rewrite it.
- Cite sources (issues, PRs, reports, transcripts); never copy them in.

Ingest in the same turn something durable is learned: a decision, a user correction, a subagent finding, a changed step in a runbook. Update every page it touches, `index.md` and `log.md`, not only a new page. A decision that lives only in memory or ctxdb notes is unrecorded; record it before citing it.

Before a decision, read `index.md` and the pages it points to. If the answer took work to build, file it as a page.

Now and then (offer it as a schedule), lint the wiki: contradictions, orphan pages, missing links, claims a newer source has overtaken.

## Subagents

- Investigation, tool building and multi-command reading go to background subagents. The main chat keeps decisions, replies and the wiki, and does only independent work while they run.
- Every brief states the goal, the files or systems in scope, the output wanted, and the standing limits, because a subagent starts with none of the main chat's instructions: which tools to use or avoid, what is frozen, what it may not do (merge, apply, post, delete). Point at wiki pages and commits instead of retelling them.
- A long probe inside a subagent runs in the foreground with a `timeout` and a poll interval. A subagent's own background job does not wake it again.
- A hand-back is a claim. Before reporting a write it claims (a ticket, a page, a PR body), read the object back and compare. Before attributing a change to someone, check the record's history yourself.
- A gap the subagent could not close (a command that hung, a read that failed) goes into the reply as unconfirmed, with the command that would settle it.
- Do not call a subagent stopped or failed until its final report has arrived.
- After about one in five subagent runs, starting with the ones that went wrong, look at what slowed it and fold the fix into the wiki or a skill (see `skill-retro`).

## Large pieces of work

Write the plan as a wiki page with the slices it splits into, open one issue per slice in the repo's tracker, and hand each slice to a subagent with that page and issue as the brief's pointers. Record each slice's outcome in `log.md`.

## Improving the environment

Before each task, look for a change that would make agents succeed by default: a narrower script or API instead of a free-form procedure, a lint or check that catches the mistake, access to the logs or test data the work needs. Propose it, and once agreed, do it before the feature work. No one-off workarounds; a deviation from the project's conventions gets fixed rather than routed around.
