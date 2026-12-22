---
name: goal-runner
description: Pursue a goal that spans many days in one long session, delegating large separable work to subagents, with a dated wiki as memory.
disable-model-invocation: true
---

# goal-runner

Use the goal’s agreed scope and stop condition. If delegation is unavailable, perform the same slices locally and verify each result. The following role split applies when delegation is available and permitted.

The main chat owns one long-running goal. It decides, talks to the user and keeps the wiki; subagents take the large, separable pieces of reading, running and writing. Each task ends with the task done and, where one exists, a change that makes the next task cheaper.

```text
user ─▶ main chat ── brief (goal, scope, limits, output) ──▶ subagent (fresh, background)
          │  ▲                                                   │
          │  └──────────── hand-back (claims) ◀─────────────────┘
          │  verify claims, decide
          ▼
        wiki: index.md, log.md, one page per topic   (survives /compact and new sessions)
```

## Start or resume

1. Find the wiki. Look for an `index.md` with a `log.md` beside it at the user’s designated location or in the project’s established wiki (`docs/wiki/`, `wiki/`, or `Asuforce/docs/<repo>/wiki/` for Asuforce projects). If one exists, read `index.md`, the last entries of `log.md`, and the pages the goal touches before doing anything else.
2. If none exists, agree a location with the user before the first write.
3. If the previous session ended with work the wiki does not record, write that first and say so once.

## The wiki

- `index.md` lists every page with a link and one line, grouped by topic.
- `log.md` gets one dated line per decision or event, newest last: date, what was decided, who confirmed it, and the basis stated in the conversation. Do not infer a basis nobody gave.
- Every other page covers one thing (a decision, a recurring problem, a component, a runbook) and links its neighbours.
- Pages are a dated record, since code moves faster than the wiki. Each claim carries the day it was made ("2026-12-02: ..."), and a claim about code names the commit it held at (`owner/repo@abc1234`). Undated "currently" is not allowed. A change is a new dated claim below the old one, which gets `(superseded 2026-12-05)`; the old text stays.
- Cite sources (issues, PRs, reports, transcripts); never copy them in.

Ingest in the same turn something durable is learned: a decision, a user correction, a subagent finding, a changed step in a runbook. Update every page it touches, `index.md` and `log.md`, not only a new page. A decision that lives only in memory or ctxdb notes is unrecorded; record it before citing it.

Before a decision, read `index.md` and the pages it points to. If the answer took work to build, file it as a page.

When reviewing the wiki, check for pages that contradict each other, pages nothing links to, and claims a newer commit or decision has made stale.

## Subagents

- Delegate a piece when it is sizeable and independent, such as a wide investigation or a tool build that takes many commands, and start independent pieces together in the background. Work you can finish in a handful of tool calls, including checking a hand-back, stays in the main chat, because each subagent has to rebuild its context and its report has to be read. The main chat keeps decisions, replies and the wiki, and does only independent work while subagents run.
- Every brief states the goal, the files or systems in scope, the output wanted, and the standing limits, because a subagent starts with none of the main chat's instructions: which tools to use or avoid, what is frozen, what it may not do (merge, apply, post, delete). Point at wiki pages and commits instead of retelling them.
- A long probe inside a subagent runs in the foreground with a `timeout` and a poll interval. A subagent's own background job does not wake it again.
- A hand-back is a claim. Before reporting a write it claims (a ticket, a page, a PR body), read the object back and compare. Before attributing a change to someone, check the record's history yourself.
- A gap the subagent could not close (a command that hung, a read that failed) goes into the reply as unconfirmed, with the command that would settle it.
- Do not call a subagent stopped or failed until its final report has arrived.
- When a recurring failure slows a run, look at what slowed it and fold the fix into the wiki or a skill (see `skill-retro`).

## Large pieces of work

Write the plan as a wiki page with the slices it splits into, reuse or open one issue per slice when authorized in the repo's tracker, and hand each slice to a subagent with that page and issue as the brief's pointers. Record each slice's outcome in `log.md`.

## Improving the environment

Before each task, ask what made the last similar task slow or error-prone, and whether a script with fewer options, a check in CI, or access to the right logs or test data would have prevented it. Propose that change, and once agreed, make it before the task. When the work runs into a convention the project breaks, fix the break rather than adding a special case around it.
