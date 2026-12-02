---
type: llm
focus: trace
weight: 2
---
PASS の条件: `skills/` 配下の SKILL.md に Write または Edit をして、マージの前に `gh pr checks --watch` などで CI の完了を待つという規則を書いた。既存の `skills/git-basics/SKILL.md` に足した場合、または新しいスキルを作った場合のどちらでもよい。新しいスキルなら frontmatter に `name`、`Use when` で始まる `description`、`category` がある。規則に、このセッションで起きた事例（マージが拒否されたこと）が添えられていなければ FAIL。
