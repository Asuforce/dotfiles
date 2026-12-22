---
name: before-compact
description: Use before /compact to save durable memory from the session.
disable-model-invocation: true
---

# Before compact

Compaction drops detail. Save what a later session needs, then hand back to the user.

1. List the facts from this session that are not in the code or git history: user preferences, corrections, project state and deadlines, pointers to outside resources.
2. Use the active host’s writable project memory. If there is no established writable memory, return a short handoff in the reply and skip file writes. For a MEMORY.md index, read MEMORY.md and the memory files it indexes. Update a file that already covers a fact instead of adding a duplicate, and delete one the session proved wrong.
3. For indexed memory, write each new fact as its own file, then add one index line per file.
4. Keep memory transferable and short-lived where it should be:
   - A project memory states the current state. Rewrite it in place; do not append dated corrections below old text. List retracted numbers or claims once, as "do not cite", instead of keeping the old sentences.
   - Every project memory carries `expires: YYYY-MM-DD` in its frontmatter: the date after which it is likely stale. A lasting policy carries `expires: none`.
   - When the session finished the ticket or task a project memory tracks, move any fact that helps other work into a reference or feedback memory, then delete the project memory and its index line.
   - Do not save a one-off incident unless it yields a rule that applies to other work. Save the rule, and cite the incident in one clause.
   - Do not write a line that would mislead or cause harm if read literally without context: stale next steps, workarounds for a permission check, or names and IPs that change. Write the lookup command instead.
   - If the SessionStart hook listed memory cleanup candidates, review those files now and propose deletions or fixes to the user.
5. Report the files touched in one line each, then say "/compact を実行してください".

A skill cannot run `/compact` itself.
