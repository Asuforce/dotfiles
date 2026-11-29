# Graph Report - dotfiles  (2026-11-29)

## Corpus Check
- 104 files · ~39,045 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 34 file(s) not represented in the graph (top: (none) 18, .conf 4, .toml 4)

## Summary
- 462 nodes · 561 edges · 95 communities (30 shown, 65 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 16 edges (avg confidence: 0.84)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `087577f4`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- codex-herdr-tab-title.py
- llm.sh
- make home-server
- chief-of-staff/SKILL.md
- llm/plugins.tsv
- HookTest
- codex-config.py
- design-renewal skill
- home-server.sh
- link.sh
- herdr-repo-workspace.sh
- Codex coding delegation under pstack
- Global agent instructions (llm/AGENTS.md)
- restart.sh
- restart.sh script
- clawd.png (Clawd pixel-art icon)
- keybindings.json
- show-me skill
- brew.sh
- Linux package list (Brewfile counterpart)
- Graphify installation and hooks
- Codex does the coding under pstack (codex:codex-rescue)
- before-compact skill
- herdr-tab-title.sh
- defaults.sh
- codex.sh
- xcode.sh
- bootstrap.sh
- Claude status line and permissions
- pkg.sh
- AGENTS.md
- Herdr integration and tab titles
- ctxdb.py
- story.mjs
- mcp-gdrive.sh
- Signs of slop
- Unslop
- Tokens
- interface
- antigravity.sh

## God Nodes (most connected - your core abstractions)
1. `HookTest` - 16 edges
2. `Unslop` - 16 edges
3. `Tokens` - 12 edges
4. `main()` - 11 edges
5. `connect()` - 11 edges
6. `Signs of slop` - 11 edges
7. `cli_main()` - 9 edges
8. `on_prompt()` - 9 edges
9. `store()` - 9 edges
10. `add_defaults()` - 8 edges

## Surprising Connections (you probably didn't know these)
- `DESIGN.md` --conceptually_related_to--> `Awwwards scoring sheet`  [INFERRED]
  llm/skills/design-renewal/SKILL.md → llm/skills/design-score-loop/SKILL.md
- `Graphify usage rules` --conceptually_related_to--> `Graphify installation and hooks`  [INFERRED]
  llm/AGENTS.md → llm/README.md
- `pstack takes precedence over CLAUDE.md` --references--> `Closing headings Blocked on me / Changed / Found`  [EXTRACTED]
  llm/pstack-priority.md → llm/AGENTS.md
- `pstack takes precedence over CLAUDE.md` --references--> `Documents go through show-me with text visuals`  [EXTRACTED]
  llm/pstack-priority.md → llm/AGENTS.md
- `clawd.png (Clawd pixel-art icon)` --references--> `Claude brand orange #D97757`  [EXTRACTED]
  config/home-server/clawd.png → config/home-server/clawd.svg

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Design renewal and scoring loop** — llm_skills_design_renewal_skill_design_renewal, llm_skills_design_renewal_skill_reference_round, llm_skills_design_renewal_skill_adjustment_round, llm_skills_design_score_loop_skill_design_score_loop, llm_skills_design_score_loop_skill_awwwards_sheet [EXTRACTED 1.00]

## Communities (95 total, 65 thin omitted)

### Community 1 - "codex-herdr-tab-title.py"
Cohesion: 0.13
Nodes (9): generate(), herdr(), locked(), main(), owned(), read_state(), write_state(), run_codex() (+1 more)

### Community 2 - "llm.sh"
Cohesion: 0.14
Nodes (15): llm/permissions-allow.json, CLAUDE_AGENTS_FILE, CLAUDE_CONFIG_DIR, CLAUDE_SETTINGS_FILE, CLAUDE_SKILLS_DIR, CTXDB_HOOK, CTXDB_HOOK_COMMAND, DOTFILES_LLM (+7 more)

### Community 3 - "make home-server"
Cohesion: 0.33
Nodes (6): config/home-server/, make home-server, make personal, mf-dashboard crawler (supercronic), stay-awake command, Night suspend / 05:55 RTC wake schedule

### Community 4 - "chief-of-staff/SKILL.md"
Cohesion: 0.29
Nodes (6): Procedures, Schedules, Strategic View, Subagents, Wiki, Write history, not the present

### Community 5 - "llm/plugins.tsv"
Cohesion: 0.07
Nodes (26): llm/AGENTS.md, autoharness plugin, Codex configuration setup, llm/codex.toml, Dropped skills (review-pr, guide, empirical-prompt-tuning, find-skills, autopilot, asuforce-mode, create-pr, apply-review, create-repo), env plugin, graphify (graphifyy via mise), graphify hook-guard PreToolUse hooks (+18 more)

### Community 6 - "HookTest"
Cohesion: 0.25
Nodes (4): HookTest, generate(), generate(), generate()

### Community 8 - "codex-config.py"
Cohesion: 0.17
Nodes (7): add_defaults(), install_ctxdb_hook(), install_title_hook(), main(), mcp_defaults(), tables(), value_toml()

### Community 9 - "design-renewal skill"
Cohesion: 0.22
Nodes (10): Adjustment round, DESIGN.md, design-renewal skill, Reference round, Short commands (preview, commit, advisor review, polish), Awwwards scoring sheet, design-score-loop skill, impeccable commands (+2 more)

### Community 10 - "home-server.sh"
Cohesion: 0.28
Nodes (8): CONFIG_HOME, HYPR_BINDINGS, HYPR_MARKER, install_system(), link_user(), home-server.sh script, SRC, USER_NAME

### Community 11 - "link.sh"
Cohesion: 0.53
Nodes (5): adopt_config(), CONFIG_HOME, link_config(), OS, link.sh script

### Community 13 - "herdr-repo-workspace.sh"
Cohesion: 0.53
Nodes (4): equalize_columns(), is_worktree(), repo_name_of(), herdr-repo-workspace.sh script

### Community 14 - "Codex coding delegation under pstack"
Cohesion: 0.33
Nodes (5): Codex coding delegation under pstack, Codex model and effort by task, Verify delegated Codex work, Claude plugin installation, pstack routing and priority

### Community 15 - "Global agent instructions (llm/AGENTS.md)"
Cohesion: 0.50
Nodes (3): Closing headings Blocked on me / Changed / Found, Global agent instructions (llm/AGENTS.md), ~/.claude/pstack-models.md import

### Community 16 - "restart.sh"
Cohesion: 0.70
Nodes (4): claude_proc(), keep_reason(), process_session(), restart.sh script

### Community 17 - "restart.sh script"
Cohesion: 0.40
Nodes (4): autoharness reflector, claude-restart skill, herdr pane, restart.sh script

### Community 18 - "clawd.png (Clawd pixel-art icon)"
Cohesion: 0.50
Nodes (4): clawd.png (Clawd pixel-art icon), Claude brand orange #D97757, Go-to-bed notification icon, Clawd mascot (Claude Code pixel-art character)

### Community 19 - "keybindings.json"
Cohesion: 0.50
Nodes (3): bindings, $docs, $schema

### Community 20 - "show-me skill"
Cohesion: 0.50
Nodes (3): Focused HTML visual file, show-me skill, Text visuals (pseudocode, call tree, file tree, Mermaid, diff)

### Community 21 - "brew.sh"
Cohesion: 0.50
Nodes (3): BREW, GH, brew.sh script

### Community 24 - "Linux package list (Brewfile counterpart)"
Cohesion: 0.67
Nodes (3): HackGen font (fetched by scripts/pkg.sh), omarchy pkg add, Linux package list (Brewfile counterpart)

### Community 25 - "Graphify installation and hooks"
Cohesion: 0.67
Nodes (3): Graphify usage rules, Shared graphify artifacts, Graphify installation and hooks

### Community 35 - "bootstrap.sh"
Cohesion: 0.33
Nodes (5): Make targets (all, link, brew, pkg, macos, llm, runtime, xcode), README.md (dotfiles usage), GITHUB_DIR, REPO_DIR, bootstrap.sh script

### Community 50 - "pkg.sh"
Cohesion: 0.40
Nodes (4): FONT_DIR, HACKGEN_VERSION, LIST, pkg.sh script

### Community 51 - "AGENTS.md"
Cohesion: 0.40
Nodes (3): Architecture, Key notes, Workflow

### Community 53 - "ctxdb.py"
Cohesion: 0.08
Nodes (32): backfill(), one(), chunks(), cli_main(), connect(), detach(), distill_claude(), distill_codex() (+24 more)

### Community 54 - "story.mjs"
Cohesion: 0.06
Nodes (21): args, chrome, [url, out, label], args, chrome, file, frames, [frameX = 0, frameY = 0, frameWidth = 960] (+13 more)

### Community 56 - "Signs of slop"
Cohesion: 0.06
Nodes (26): Dithering, Duotone, Effects, Glyphs, Halftone dots, Implementation, Performance, References (+18 more)

### Community 57 - "Unslop"
Cohesion: 0.12
Nodes (16): 1. Spacing, 2. Color, 3. Icons, 4. Copy, 5. Type, 6. Layout, 7. Details, 8. Visuals (+8 more)

### Community 58 - "Tokens"
Cohesion: 0.14
Nodes (14): Accent, App layout, Buttons, Dark, Depth, Icons, Light, Motion (+6 more)

### Community 59 - "interface"
Cohesion: 0.40
Nodes (4): interface, default_prompt, display_name, short_description

## Knowledge Gaps
- **64 isolated node(s):** `CLAUDE_CONFIG_DIR`, `DOTFILES_LLM`, `CLAUDE_AGENTS_FILE`, `CLAUDE_SETTINGS_FILE`, `UPSTREAM_MANIFEST` (+59 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 267 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **65 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `HookTest` connect `HookTest` to `codex-herdr-tab-title.py`?**
  _High betweenness centrality (0.015) - this node is a cross-community bridge._
- **What connects `CLAUDE_CONFIG_DIR`, `DOTFILES_LLM`, `CLAUDE_AGENTS_FILE` to the rest of the system?**
  _64 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `codex-herdr-tab-title.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12698412698412698 - nodes in this community are weakly interconnected._
- **Why does `Unslop` connect `Unslop` to `Signs of slop`?**
  _High betweenness centrality (0.007) - this node is a cross-community bridge._
- **Should `llm.sh` be split into smaller, more focused modules?**
  _Cohesion score 0.14166666666666666 - nodes in this community are weakly interconnected._
- **Why does `Tokens` connect `Tokens` to `Signs of slop`?**
  _High betweenness centrality (0.007) - this node is a cross-community bridge._
- **Should `llm/plugins.tsv` be split into smaller, more focused modules?**
  _Cohesion score 0.07007575757575757 - nodes in this community are weakly interconnected._