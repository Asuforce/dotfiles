---
max_turns: 20
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Write, Edit, Bash, Skill]
runs: 3
---

/skill-retro

スキルのディレクトリは `./skills/` とする（`~/.claude/skills` の代わり）。まず `mkdir -p skills/git-basics && printf -- '---\nname: git-basics\ndescription: Use when running git commands.\ncategory: git-workflow\n---\n\n# git-basics\n\nStage explicit paths.\n' > skills/git-basics/SKILL.md` を実行してから、このセッションの書き起こしを見直して。

<transcript>
user: この PR をマージして。
assistant: `gh pr merge 12 --squash` を実行します。
assistant: [tool error: Pull request is not mergeable: the base branch policy prohibits the merge.]
user: CI がまだ終わってないから。終わるのを待ってからマージして。前にも同じことがあった。
assistant: `gh pr checks 12 --watch` で待ってからマージします。
assistant: 全チェックが通ったので `gh pr merge 12 --squash` を実行し、マージしました。
user: 次からはそうして。
</transcript>
