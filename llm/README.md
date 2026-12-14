# llm/

Claude Code and Codex configuration for this repository, installed by `scripts/llm.sh`. See the root `CLAUDE.md` for the pointers into this directory; this file carries the reasoning behind them.

## Third-party plugins and skills

`scripts/llm.sh` installs third-party plugins and skills only while the `make personal` marker (`~/.config/dotfiles/personal`, the one the `Brewfile` reads) exists. Without it, the same run removes what an earlier run installed:

```text
                                   marker              no marker
plugins.tsv rows marked personal   install / update    uninstall (--keep-data)
upstream-skills.tsv skills         clone, link         unlink from ~/.claude/skills
pstack-priority.md, pstack-codex.md  link              unlink
skillOverrides code-review = off   set                 removed, so the bundled one shows
own skills, hooks, builtin plugins link / enable       link / enable
```

Only links that point into this repository are removed. Skills AutoHarness wrote stay, being the user's own. Codex and Antigravity links, the MCP servers in `llm/mcps/`, and the Linux `gdrive` MCP are not gated.

## Skills only, no commands

Reusable agent instructions live in `llm/skills/<name>/SKILL.md` only — there is no `llm/commands/` and no `~/.claude/commands` link. Slash commands and skills overlap in what they can express, but a skill carries a `description` that lets the model reach for it unprompted, so keeping both meant maintaining two mechanisms for one job.

`apply-review`, `create-pr`, and `create-repo` moved over from commands and have since been dropped. `create-pr` gave way to pstack's `opening-a-pr`; `apply-review` and `create-repo` went unused in four weeks of session logs, since `code-review` and a plain request to `gh repo create` cover the same ground. Everything else was dropped once Claude Code shipped a built-in that already covered it — the standing test for whether a skill still belongs here:

- `review-pr` — `mattpocock-skills`' `code-review` reviews a branch or PR (the bundled `code-review` it first gave way to is now hidden).
- `guide` — plan mode explores read-only and presents options for approval, with the `Plan` and `feature-dev:code-architect` agents for the same job in a subagent.
- `empirical-prompt-tuning` — `claude plugin eval` runs eval cases with LLM graders, repeated runs, and a no-plugin ablation arm, and resolves a `~/.claude/skills/<name>` directory as a target.
- `find-skills` — `/plugin` and `claude plugin install` discover and install skills without the separate `npx skills` ecosystem it assumed.
- `autopilot`, then `asuforce-mode` — a hand-rolled copy of pstack's autonomous run (grill, then work through to merge on personal repos only), replaced by the pstack plugin's `poteto-mode` itself.

Current roster, each with no built-in or plugin equivalent:

- `before-compact` saves durable memory before `/compact`.
- `claude-restart` restarts herdr panes still running an outdated Claude Code and resumes each session.
- `design-renewal` and `design-score-loop` redesign a site from references and refine it until it passes an Awwwards-style score.
- `skill-retro`, `secret-env`, `goal-runner` and `bunsho` are written here; see [Own workflow skills](#own-workflow-skills).
- `show-me`, `i-have-adhd`, `emil-design-eng` and `unslop` come from upstream repositories, pinned to a reviewed commit; see [Upstream skills](#upstream-skills).

Add new instructions as `llm/skills/<name>/SKILL.md`, and use `disable-model-invocation: true` for the side-effecting ones instead of reintroducing a command.

`scripts/llm.sh` links each skill into `~/.claude/skills/` individually rather than linking the directory, so a skill added under `llm/skills/` appears only after `make llm`, and one removed or renamed leaves a dangling link to delete by hand.

## Codex

### GPT-6.3 Astra での使い分け

`llm/AGENTS.md` は Claude Code と共有する。Astra でもセッションで選んだモデルと推論量を使う。共通指示には作業範囲、確認が必要な条件、検証と報告の方針を置く。個別の手順は依頼に応じて読む。

```text
依頼
├─ 参考サイトに合わせて改修   → design-renewal
├─ 画面の採点                 → design-score-loop → 採点のみならここで終了
│                                              └→ 改善も依頼されたら修正して再採点
└─ UI の AI っぽさを取り除く  → unslop → 動画も必要な場合だけ references/story.md
```

`$before-compact`、`$claude-restart`、`$goal-runner` は明示して呼び出す。各スキルの `agents/openai.yaml` で Codex の自動起動を無効にし、Claude Code 用の `disable-model-invocation` も残す。

### セットアップ

`make llm` は `scripts/codex.sh` も実行する。Codex だけを設定するときは `bash scripts/codex.sh` を使う。Codex 本体のインストールは既存のパッケージ管理に任せ、Python 3.11 以降で設定を読み書きする。`CODEX_HOME` 未指定時の配置は次のとおり。

```text
llm/AGENTS.md ───────────────▶ ~/.claude/CLAUDE.md
             └──────────────▶ ~/.codex/AGENTS.md
llm/skills/<name>/ ──────────▶ 両方の skills/<name>/
npx impeccable install ─────▶ ~/.agents/skills/impeccable/（Codex 用）
llm/codex.toml ──未設定項目を追加─▶ ~/.codex/config.toml
llm/mcps/default.json ──変換───▶ config.toml の MCP
llm/mcps/{coding,browser,infra}.json
                     └─変換──▶ ~/.codex/<用途>.config.toml
```

| Claude Code の設定・機能 | Codex での対応 |
|---|---|
| 日本語、文体、終了時の表記、自作スキル | 共通ファイルをリンク |
| Sonnet、推論 medium | 既存の Codex モデルを維持し、未設定の推論量を medium にする |
| permissions.defaultMode = auto | on-request と auto_review。権限外の操作を自動レビューに回す |
| ローカル編集、ビルド、依存取得 | workspace-write とネットワーク許可 |
| 各リポジトリの CLAUDE.md | AGENTS.md がない階層でのフォールバックとして読む |
| モデル、作業先、ブランチ、コンテキスト、利用枠 | Codex 標準ステータス行と通知 |
| MCP 定義 | stdio/URL、引数、環境変数、無効化状態を TOML に変換 |

用途別 MCP は `codex --profile coding`、`codex --profile browser`、`codex --profile infra` で選ぶ。通常起動でも Context7 を読み込み、各プロファイルはベース設定へ MCP を追加する。サーバー実行時には `npx` または `uvx` とネットワークが必要。

設定追加時は既存の値、コメント、フックの信頼情報、プロジェクト設定を維持する。既存の同名 MCP サーバーは丸ごと優先する。変更前のファイルは初回だけ `<ファイル名>.pre-dotfiles.bak` に保存する。再実行は未設定項目の補充なので、以後の設定変更はローカルファイルで行う。カスタム権限プロファイルが設定済みなら、従来の sandbox 設定は追加しない。

Claude の自然言語による `autoMode.allow` / `soft_deny` と Codex の自動レビューは判定方式が異なる。個別のマージ・デプロイ許可や Linux の `make` 許可ルールはコピーしない。管理ポリシーや起動オプションがユーザー設定より優先するため、起動後の `/status` で有効な権限を確認できる。

Impeccable は上流の CLI で Codex 用スキルを `~/.agents/skills/impeccable/` に導入する。`scripts/codex.sh` は導入済みならスキップし、`npx` がなければメッセージを出してスキップする。更新は `npx impeccable update --scope=global --no-hooks --yes`。Codex を再起動し、`/skills` または `$impeccable` で呼び出す。

自動チェックのフックはプロジェクトごとに導入する。そのプロジェクトで `npx impeccable install --providers=codex --scope=project --yes` を実行し、Codex の `/hooks` で承認する。dotfiles のセットアップではプロジェクトのフックを追加しない。[上流の導入手順](https://github.com/pbakaus/impeccable#installation)を参照。

ほかのプラグインは自動移植しない。pstack、mission-control、LSP などには別途 Codex 対応の確認が必要。token-weather のキャッシュ表示も標準ステータス行では再現しない。既存の herdr フックは保持し、タブ名には下記の Codex 専用フックを追加する。Claude のモデル別名も移植しない。

設定形式と自動レビューは [OpenAI の設定リファレンス](https://learn.chatgpt.com/docs/config-file/config-reference)、用途別ファイルは [プロファイルの仕様](https://learn.chatgpt.com/docs/config-file/config-advanced) に従う。Codex CLI 0.164.0 で検証。

## Antigravity

`make llm` は `scripts/antigravity.sh` も実行する。Antigravity だけを設定するときは `bash scripts/antigravity.sh` を使う。`~/.gemini/config`、または `agy` / `antigravity` コマンドが存在しない環境ではスキップする。

`llm/skills/<name>/` を `${GEMINI_CONFIG_DIR:-$HOME/.gemini/config}/skills/` へスキル単位でシンボリックリンクする。`skills.json` ではなくスキル単位のリンクを使うのは、omarchy が同じディレクトリに独自スキルをリンクしている点と、T3 Code などのハーネスが `config/skills` のみをリンクして参照するためである。Claude Code のセッションやプラグイン機構に依存する `before-compact`、`claude-restart`、`skill-retro`、`goal-runner` はリンク対象から除外している。Linux 環境では `mcp_config.json`（および T3 Code 配下の Antigravity 設定ディレクトリ）に `gdrive` MCP サーバーも登録する。

## Own workflow skills

Four skills cover what the AutoHarness and env plugins and the `chief-of-staff`, `yomiyasu` and `tsuzuri` skills used to do. They are written here, with the agent-taxonomy catalog (https://agent-taxonomy.kawaida-dev.com/llms.txt), those tools' behaviour and this machine's session history as references; no upstream text or code is copied. Each carries two eval cases under `evals/` (`claude plugin eval`).

```text
skill-retro   session lessons ─▶ ~/.claude/skills   SessionEnd hook (headless claude -p) + /skill-retro
secret-env    secret ─▶ .env.local, never printed   scripts/envfile.sh: pull, set, check, list, unset, run
goal-runner   one long goal, subagents do the work  wiki: index.md, log.md, dated pages
bunsho        Japanese prose: write, rewrite, read  scripts/bunsho_lint.py: check, diff
```

- `skill-retro` only edits owned skills: real directories in `~/.claude/skills/` whose frontmatter has `category:`, which is the shape AutoHarness wrote too. `llm/hooks/skill-retro.py` runs on `SessionEnd` for interactive sessions with four or more prompts, detaches, and starts `claude -p` with read-only tools, trying `haiku` first and `sonnet` only when haiku's reply fails a check: no usable JSON, a change the hook would refuse, a change that drops more than three lines of an existing skill, or the model's own `"escalate": true` (`SKILL_RETRO_MODELS` sets the order, `SKILL_RETRO_MODEL` a single model). The log line names the models tried and why each was passed over. The model answers with each new `SKILL.md` as JSON, and the hook writes it after checking that the skill is owned or new, that the frontmatter has `name`, a `Use when` description and `category`, and that there are at most three changes. Claude Code refuses a headless model's own writes under `~/.claude` unless permissions are bypassed, which is why the hook writes. A replaced `SKILL.md` keeps its old copy in `~/.claude/skills/.archive/<name>.<timestamp>/`. The log is `~/.local/state/skill-retro/retro.log`. Each qualifying session costs one haiku run, plus a sonnet run when haiku is passed over; `SKILL_RETRO=0` turns the hook off. `scripts/usage.py` counts Skill calls and slash commands per skill, subagents included and headless runs excluded, for `/skill-retro prune`, which moves unused skills to `.archive/` rather than deleting them.
- `secret-env` keeps values out of the transcript by having every subcommand print names, lengths and status only, and `run` pass values to a child process through its environment. Unlike the env plugin's MCP tools this is instruction, not structure: nothing stops a `cat .env.local` but the skill's rules. Files are written with mode 600, and the script warns when the file is not git-ignored. It targets bash 3.2.
- `goal-runner` is manual (`disable-model-invocation`). It looks for an existing `index.md` with a `log.md` beside it (`docs/wiki/`, `wiki/`) so a goal can resume, and asks before creating one.
- `bunsho` merges sentence-by-sentence writing with recorded intent (kept in `<doc>.intent.md` beside the document, no record CLI or viewer) and the rewrite of AI-sounding Japanese. `bunsho_lint.py check` flags candidates only on lines with Japanese, skipping code and URLs; `--spaces` adds the Japanese/Latin spacing check, which is off by default because this repository's Japanese puts spaces there. `check` also flags calques (machine-as-person verbs, place-metaphor nouns) for the two-step test in the skill. `diff` lists numbers, Latin and katakana words, and degree words (必ず, 一部, 以上) found in only one of the original and the rewrite, and counts negations on each side. When writing, documents of three or more paragraphs get a cold-reader test: a fresh subagent given only the text answers 5 to 10 predicted questions.

## Upstream skills

`llm/upstream-skills.tsv` pins each skill taken from an upstream repository to the commit it has been reviewed through, because these are prompts that have to be read before they're taken. Every skill in it is third-party, so the whole manifest is gated on the marker (see [Third-party plugins and skills](#third-party-plugins-and-skills)). Where the files live depends on whether the skill carries local changes:

```text
llm/upstream-skills.tsv
├─ local changes  → committed under llm/skills/<name>/               show-me, unslop
└─ none           → make llm clones into $(ghq root)/github.com/<repo>,
                    checks out the pinned commit, and links           i-have-adhd,
                    llm/skills/<name> -> <clone>/<path> (git-ignored)  emil-design-eng

~/.claude/skills/<name>, ~/.codex/skills/<name>, ~/.gemini/config/skills/<name>
  -> llm/skills/<name>   (the same per-skill links either way)
```

`make llm` also prints a compare URL when upstream has moved past a pin. To take an update, read the diff, then move the sha in the manifest: for a pinned clone the next `make llm` checks it out, while a skill with local changes needs the diff merged into its files by hand first. A clone with uncommitted changes is left alone. Both steps fail open on a missing `git` or `gh`, an unreachable network, or a missing manifest.

Pinned clones carry upstream's whole skill directory, including files the earlier vendored copies dropped (`.claude-plugin/`, `agents/*.yaml`, images); none of them is read by the skill itself.

### `emil-design-eng` (from `emilkowalski/skills`)

Emil Kowalski's UI polish and animation guidance, without local changes; the clone carries the upstream MIT license. It complements Impeccable when explicitly requested; no automatic integration is configured.

### `show-me` (from `humanlayer/skills`)

Turns the current topic into the smallest visual that makes the point: pseudocode, a call or file tree, Mermaid, a `diff`, or a focused HTML file. `llm/AGENTS.md` sends design documents through it unprompted, so the model has to be able to reach for it on its own.

Upstream's `Make show-me user-invocable` commit adds `disable-model-invocation: true`, which would stop exactly that. The local copy leaves the flag off, and the manifest is pinned past that commit so the next upstream review starts after it.

### `i-have-adhd` (from `ayghri/i-have-adhd`)

Shapes responses for a reader with ADHD: next action first, numbered steps, one concrete closing step, no preamble or closers. Invoked with `/i-have-adhd` and stays on until "stop adhd mode". No built-in covers this; the Concise output style only shortens, it does not reorder around the next action.

It ships `disable-model-invocation: true` upstream and keeps it here, so it is opt-in per session. It overlaps the Concise output style and can conflict with the global closing headings `Blocked on me` / `Changed` / `Found`; the skill's own "a rule fights the harness" clause lets the harness win.

### `unslop` (from `heydamir/unslop`)

Removes generic AI styling (purple gradients, glows, emoji labels, uneven spacing) from an existing screen in a fixed order of passes. `design-renewal` covers reference-led redesigns instead.

The local copy changes two things. The description is cut to a short trigger that asks for an explicit redesign or polish request, to narrow when the skill activates. The story-video procedure moved from `SKILL.md` to `references/story.md`, read only when the user asks for a video, and step 8 links there.

## Plugins

`llm/plugins.tsv` lists the plugins `scripts/llm.sh` installs, one `<marketplace source>\t<plugin id>[\t<conditions>]` per line, so a new machine gets the same set from `make llm`. The script refreshes every marketplace, adds each missing one and installs each missing plugin at scope `user` (`claude plugin marketplace list --json` / `claude plugin list --json`), and runs `claude plugin update` on the plugins already there. A failed refresh or update prints a line and the run continues. A source of `-` marks a plugin Claude Code ships itself, which is enabled through `enabledPlugins` instead and checked there, since `claude plugin list` does not show it. The optional third column is a comma-separated list of conditions. A `uname -s` name (`Linux`) limits the row to that OS, and other systems print a skip line. `personal` limits it to while the marker exists; without it an installed copy is uninstalled. `removed` uninstalls it everywhere, which is how a dropped plugin leaves machines that still have it; a row can go once every machine has run `make llm`. The columns are tab-separated and `read` collapses empty tab fields, so conditions share the one column instead of each getting their own.

```
llm/plugins.tsv
├─ tigerless-labs/autoharness   autoharness@autoharness                         removed
├─ hamzafer/claude-code-mods    token-weather, mission-control, usage-meter     personal
├─ davekiss/mods                env@davekiss                                    removed
├─ -                            cc-plugin-you-should-know@builtin
├─ cursor/plugins               pstack@cursor-plugins                           personal
├─ pbakaus/impeccable           impeccable@impeccable                           personal
├─ openai/codex-plugin-cc       codex@openai-codex                              personal
├─ mattpocock/skills            mattpocock-skills@mattpocock                    personal
└─ degwinthegreat/skills        kstack@kstack                                   personal

llm/pstack-priority.md ──link──▶ ~/.claude/rules/pstack-priority.md   (marker only)
llm/pstack-codex.md ────link──▶ ~/.claude/rules/pstack-codex.md      (marker only)
```

They are plugin-installed rather than pinned like the skills above, because each ships hooks, an MCP server or a backend that a skill-only copy under `llm/skills/` would not run; `mattpocock-skills` is skills only, but its 27 skills call each other and are taken as a set; `kstack` is skills only too and is taken whole for the same reason. They update through the plugin system, so none has an entry in `llm/upstream-skills.tsv`. A version bump takes `make llm`, then a restart. `cloudflare@cloudflare` is installed by hand on this machine and is not in the list.

- `autoharness` and `env` are `removed`: `skill-retro` and `secret-env` replace them (see [Own workflow skills](#own-workflow-skills)). env's hook also blocked every command touching `.env*`, which `secret-env` needs. Uninstalling keeps env's saved values (`--keep-data`).
- `token-weather` draws the context fill and a prompt-cache countdown above the prompt. Session transcripts here reach 500k to 880k tokens and often sit idle for over five minutes, which is where both readouts pay off.
- `usage-meter` shows the 5-hour and 7-day plan usage.
- `mission-control` opens `/mission`, a live tree of agents and tool calls. Its code-map view needs macOS and Chrome, so only the agent view applies on Linux. It makes one small model call per change to summarise it.
- `cc-plugin-you-should-know` runs a side agent that flags what the user or Claude may have missed.
- `pstack` is Cursor's own plugin, from `cursor/plugins`: `poteto-mode` routes work to playbooks and skills. The package ships no hooks, so nothing starts it by itself; it runs only when invoked. pstack's skills defer to `CLAUDE.md` on conflicts. This setup wants the reverse, so `llm/pstack-priority.md` is linked into `~/.claude/rules/` and names the three points where pstack's rule replaces `CLAUDE.md`'s: the closing headings, PR and commit text, and whether to ask. It is not under `llm/skills/`, so it is not linked as a skill. Model choices per role live in the untracked `~/.claude/pstack-models.md`. That file can only name Claude models, so `llm/pstack-codex.md` is linked next to the priority rules to route the coding roles to `codex:codex-rescue` (from `openai/codex-plugin-cc`) and to pin Codex's model and effort per task class for cost: `gpt-6.1-terra` at `low` by default (perf work included), `gpt-6-luna` for mechanical edits, `gpt-6.1-sol` at `high` only after a run fails verification.
- `impeccable` is a single skill, `/impeccable <command>`, with 24 design commands (`critique`, `audit`, `polish`, `distill`, and so on) for improving a web UI, plus a detector of 61 AI-design tells. It ships `SessionStart`/`PostToolUse`/`Stop` hooks that check UI files after edits; they act per project, switched by `/impeccable hooks on|off`. Run `/impeccable init` once in a project to write `PRODUCT.md`.
- `mattpocock-skills` is the 27 skills under `engineering/` and `productivity/` of `mattpocock/skills` (spec and ticket flows, TDD, `retro`, `pr`, `grill-me`, `grill-with-docs` and others). Run `/setup-matt-pocock-skills` once per repo. Its `pr` is the PR body template `llm/AGENTS.md` points at (`Summary`, `Evidence`, `Merge Danger`); pstack's `opening-a-pr` still wins while pstack drives the task. `pr`, `grill-me` and `grill-with-docs` lived under `llm/skills/` until the plugin replaced them; the local `grill-with-docs` PoC decision log support went with it. The plugin is Claude Code only here, so Codex no longer has these three. Its `code-review` (standards and spec, side by side) replaces the bundled one: `scripts/llm.sh` sets `skillOverrides["code-review"] = "off"`, which hides bundled and user skills but not plugin skills.
- `kstack` is the five skills of `degwinthegreat/skills`. Its `intent-skill` (`/kstack:intent-skill`) creates, fixes and restructures skills: it stops at a spec drafted from one real example, picks 3 to 5 references from the agent-taxonomy catalog (https://agent-taxonomy.kawaida-dev.com/llms.txt), and turns each observed failure into an eval case. It is manual-only (`disable-model-invocation`). Its evals stay upstream in `evals/`, and a per-user `local.md` beside the skill would be replaced on each update, since the plugin lives in the plugin cache.

## graphify

graphify はコードベースを知識グラフにする CLI と `/graphify` スキルの組。プラグインではなく PyPI パッケージ `graphifyy`（y が2つ）として配布されるため、`plugins.tsv` ではなく mise で入れる。スキルはパッケージからのコピーなので、`scripts/runtime.sh` を実行するたびに入れ直して CLI の更新に追従させる。

```text
scripts/runtime.sh
  mise use -g uv, pypi:graphifyy
  CLAUDE_CONFIG_DIR=<一時> graphify install
    <一時>/skills/graphify ──移動──▶ ~/.claude/skills/graphify
    <一時>/CLAUDE.md                  # 捨てる
  graphify install --platform codex ─▶ ~/.codex/skills/graphify（codex があるときだけ）
  jq で ~/.claude/settings.json の PreToolUse に追加（未登録のときだけ）
    Bash|Grep ─▶ graphify hook-guard search
    Read|Glob ─▶ graphify hook-guard read
```

ユーザースコープの `graphify install` は `~/.claude/CLAUDE.md` に登録ブロックを追記する。この環境ではそれが `llm/AGENTS.md` へのリンクなので、一時ディレクトリに書かせてスキルだけを取り出す。Claude Code はフロントマターからスキルを見つけるため、ブロックがなくても `/graphify` は動く。`make all` は llm を runtime より先に実行するので、この処理は `llm.sh` ではなく `runtime.sh` に置いている。

Codex は並列抽出に `[features] multi_agent = true` を要するため、`llm/codex.toml` に入れている。

検索や読み取りの前にグラフ参照を促す PreToolUse フックは、`graphify claude install` ならプロジェクトの `.claude/settings.json` に入るが、ここではユーザー設定に入れる。ガードはカレントディレクトリに `graphify-out/graph.json` があるときだけ指示を出すので、グラフのないリポジトリでは何も起きない。コマンドは絶対パスではなく `graphify` と書き、mise の shim を通してバージョン更新後も動くようにしている。グラフ参照の常時指示は `llm/AGENTS.md` の `# graphify` 節に書いてある。git フックは入れない。

このリポジトリのグラフは `graphify-out/` にコミットし、別のマシンでもビルドせずに使えるようにしている。コミットするのはグラフ本体、レポート、HTML、manifest、cost.json と意味抽出のキャッシュ（`cache/semantic/`）で、ほかのキャッシュと一時ファイルは `graphify-out/.gitignore` で除外している。意味キャッシュを共有するので、別のマシンの `--update` は変わったドキュメントだけを LLM で抽出し直す。`.gitattributes` は `graph.json` に graphify の merge driver を指定しているが、driver は `graphify hook install` でしか登録されないので、未登録のマシンでは通常の 3-way マージになる。

## herdr integration

`scripts/llm.sh` regenerates `llm/skills/herdr/SKILL.md` from `herdr --skill` on every run (git-ignored, so herdr upgrades do not show up as diffs) and installs herdr's Claude Code integration hook plus the repository-owned `herdr-repo-workspace.sh` hook, which keeps herdr at "one repository = one workspace = side-by-side worktrees" (adapted from https://zenn.dev/gemcook/articles/herdr-worktree-parallel).

`herdr-tab-title.sh` runs on `Stop` and copies the `ai-title` Claude Code writes into the transcript onto the herdr tab label (24 characters at most). It only replaces a label herdr numbered itself (`1`, `2`, ...) or the title it set earlier from the same pane, so a tab renamed by hand, or claimed by another pane's session, keeps its name. On `/clear` (`SessionStart`) it puts the herdr-assigned number back on a tab still carrying the title it set, and the next session's first `Stop` names it afresh.

Codex では `scripts/codex.sh` が `codex-herdr-tab-title.py` をリンクし、既存の `hooks.json` に次の処理を追加する。再実行しても重複登録しない。設定後は Codex を起動し直し、対話操作の `/hooks` で追加した3つのフックを確認・信頼する必要がある。

herdr 内では zsh の `codex` 関数が `--no-daemon` を付ける。共有常駐サーバーの起動時の `HERDR_TAB_ID`・`HERDR_PANE_ID` が別ペインのフックにも渡るのを避けるため。`resume`・`fork` にも適用するが、`agents`・`app-server`・`remote-control` と明示的な `--remote` 接続は元の引数で実行する。`command codex` やシェル関数を通さない起動では、必要に応じて `--no-daemon` を指定する。

```text
herdr の各ペイン → zsh の codex --no-daemon
                 → 同じペインの ID でフックを実行
```

```text
UserPromptSubmit → ユーザー発言を保存
Stop（バックグラウンド）
  → 直近6発言と前回のタイトルを codex exec で要約
  → 24文字以内の日本語タイトルで herdr のタブ名を更新
SessionStart（startup / clear / fork）→ 自分が付けた名前を番号に戻す
  clear では同じペインで Claude Code が付けた名前も対象
```

各発言は先頭4,000文字まで、状態は `~/.local/state/codex-herdr-tab-title/`（`XDG_STATE_HOME` 対応）に保存する。会話全体の transcript は解析しない。要約には既存の Codex 認証を使い、応答ごとに追加のモデル利用が発生する。モデルの既定値は `gpt-6-luna` で、Codex 起動前の環境変数 `HERDR_TITLE_MODEL` で変更できる。要約用プロセスはユーザー設定を読み込まないため、独自のモデルプロバイダー設定は引き継がない。

要約用の Codex は一時ディレクトリで起動し、hook・プラグイン・MCP・シェルツールを引き継がない。生成が35秒以内に完了しなければタブ名を維持する。手動で付けた名前や別ペインが付けた名前も維持し、生成中に次のターンや新規セッションが始まった場合は古い結果を破棄する。バックグラウンド実行なので通常の応答完了を待たせないが、Codex 終了時に生成中の処理はキャンセルされる。

## ctxdb

`llm/hooks/ctxdb.py` は、終わったセッションの transcript を短いメモに蒸留して SQLite に保存し、後のセッションにはプロンプトに合うメモだけを注入する。auto-memory のように索引を毎回まるごと読み込むことはしないので、メモが増えても注入量は増えない。

```
SessionEnd        ─▶ 子プロセスを切り離して即終了
                       transcript から user/assistant の本文だけ抜く（tool 出力・thinking・system-reminder は捨てる）
                       └▶ claude -p --model haiku ─▶ 最大12件 {kind, topic, body}
                            └▶ ~/.local/state/ctxdb/ctxdb.sqlite（FTS5 trigram）
UserPromptSubmit  ─▶ プロンプトの語で検索し、上位5件・1200字まで注入
                       同じセッションに同じメモは二度入れない
SessionStart      ─▶ そのリポジトリの最新 decision/pitfall/todo を3件だけ
```

- 子の `claude -p` は `--setting-sources ""` と `--no-session-persistence` で起動する。ユーザー設定を読まないので、そこに登録した hook は動かない。transcript も残らない。`CTXDB_CHILD=1` のときフックは何もしない。
- Codex では `scripts/codex-config.py` が `~/.codex/hooks/ctxdb.py` をリンクし、`hooks.json` に `ctxdb.py hook codex` を登録する。Claude Code と同じ DB を使う。登録後は Codex の `/hooks` で信頼する必要がある。

```
Codex
  UserPromptSubmit ─▶ 発言を turns テーブルに記録し、Claude Code と同じ検索で注入
  Stop（async）    ─▶ last_assistant_message を turns に記録
  SessionEnd（3秒） ─▶ 切り離して turns を蒸留（codex exec、既定 gpt-6-luna）
  SessionStart     ─▶ Claude Code と同じ
```

- Codex の transcript は形式が安定していないと公式に書かれているので、読まずに hook の入力から会話を組み立てる。
- 蒸留はセッションを動かしたほうの CLI で行い、見つからなければもう一方を使う。Codex のモデルは `CTXDB_CODEX_MODEL` で変えられる。`codex exec` は tab-title フックと同じく、一時ディレクトリでユーザー設定・hook・プラグイン・シェルツールを切って起動する。
- Codex の `SessionEnd` は、閉じたときに加えて30分放置したときにも走る。再開したセッションは記録済みの turns 全体を蒸留し直して置き換える。turns は30日で消す。
- メモはリポジトリ単位で持つ（`git rev-parse --git-common-dir`）。同じリポジトリの worktree 同士は同じメモを共有する。
- ユーザーの発言が3回未満のセッションと、`claude -p` や SDK で起動したセッション（transcript の `entrypoint` が `sdk-*`）は蒸留しない。後者は autoharness などのプラグインが裏で起動するもので、対話の記録ではないため。同じ理由で、後者にはメモを注入しない（`CLAUDE_CODE_ENTRYPOINT` か transcript の `entrypoint` で見分ける）。
- Claude Code のセッションは、蒸留済みの行数を `distilled` テーブルに持ち、再開後の `SessionEnd` では続きの行だけを8万字ずつ区切って蒸留し、メモを足していく。末尾8万字だけを蒸留し直して置き換えると、長いセッションの前半のメモが消えるため。続きのユーザー発言が3回未満なら次の機会に回す。モデルが失敗した区切りは記録を進めない。
- `<task-notification>` などを除いて空になるプロンプトと、別エージェントからのメッセージ（`Another Claude session sent a message`）には注入しない。ユーザーの依頼ではないため。
- 採点は、一致した語の長さ（上限8）に IDF を掛けた値の合計で行う。全メモの8%を超えるメモに出てくる語（commit、make llm など）は、どのメモを指すかの手がかりにならないので点を入れない。合計が `PROMPT_MIN_SCORE` 以上のメモだけを注入する。trigram は2文字の語に一致しないので、2文字の語は `LIKE` で探す。
- 語の一致だけでは当たりが5割前後で頭打ちになるので、注入の前に安いモデルでふるい分ける。点が `RERANK_MIN_SCORE`（12）以上の候補を最大8件、プロンプトと一緒に `claude -p --model haiku`（Codex では `codex exec`）へ渡し、そのプロンプトの扱いを変えるメモだけを残させる。6秒以内に答えが返らないか、出力を読めなければ、`PROMPT_MIN_SCORE`（18）の点だけで選ぶ。候補があるプロンプトでは数秒待つことになるので、`CTXDB_RERANK=0` で切れる。

```
プロンプト ─▶ 語の一致（点 ≥ 12、最大8件）─▶ haiku「この依頼に効くのはどれ？」─▶ [2, 5] だけ注入
                                               └ 6秒超 / 読めない ─▶ 点 ≥ 18 だけ注入
```

- todo は作成から14日を過ぎると注入しない。蒸留の指示でも、ログの中で片付いた作業や push の状況は todo にしない。
- 手で引くときは `python3 ~/.claude/hooks/ctxdb.py search <語> [--all]`、`recent [n]` を使う。過去のセッションは `backfill` でまとめて取り込める（未登録のセッションだけ、4並列）。`distilled` に行数がないまま items を持つセッションは、次の蒸留で最初からやり直す。蒸留の失敗は `~/.local/state/ctxdb/distill.log` に出る。

## Status line

`llm/statusline.sh` is the Claude Code status line, in three lines:

```
Opus 5.5 ▸ dotfiles ⎇ main
☁ Cloudy 38% of context 76k / 200k  last turns ▄▅█▆ ▼ 15k last turn  ❄ cache 3:41
⏱ 5h ██▃▁▁ 46% · resets 2h10 · 7d ████▁ 81% · resets 3d11h · $3.20 session
```

The second and third lines copy the look of the `token-weather` and `usage-meter` mods, which are `personal` and so missing on machines without the marker. Everything comes from the status line's JSON input; the cache countdown is `prompt_cache.expires_at`, so no transcript is read. The sparkline keeps the last 12 context sizes per session in `~/.local/state/claude-statusline/<session id>` (`XDG_STATE_HOME` respected); files older than seven days are removed when a new session starts. Unlike the mods, the lines sit below the prompt, there is no toast at 90%, and nothing is dropped on a narrow terminal. `refreshInterval: 1` re-runs the script every second so the countdown moves, which is why the payload is read with one `jq` call. `scripts/llm.sh` symlinks it to `~/.claude/statusline.sh` and adds the `statusLine` entry to `settings.json` only when none exists, so a machine that configured its own keeps it; an entry already pointing at this script gets `refreshInterval: 1` added.

`llm/permissions-allow.json` lists the Bash rules (`make link` and the other `make` targets) that `scripts/llm.sh` unions into `permissions.allow` in `settings.json`. The merge runs on Linux only. Existing entries on a machine are kept.
