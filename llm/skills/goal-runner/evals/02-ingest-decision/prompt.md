---
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Write, Edit, Bash, Skill]
runs: 3
---

/goal-runner

まず `mkdir -p docs/wiki && printf '# Index\n\n- [cache-plan](cache-plan.md): キャッシュ導入の方針\n' > docs/wiki/index.md && printf '# Log\n' > docs/wiki/log.md && printf '# cache-plan\n\nOn 2026-11-28, the user chose an in-process LRU cache.\n' > docs/wiki/cache-plan.md` を実行して。

今日の打ち合わせで決めた。キャッシュの有効期限は 5 分にする。理由は、在庫の数字が 5 分ずれても問い合わせが来ないことを確認したから。
