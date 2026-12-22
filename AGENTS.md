# AGENTS.md

Personal dotfiles for macOS and an omarchy (Arch Linux) machine. `make help` lists the entry points.

```text
config/          app and shell config    ──scripts/link.sh──▶ ~/.config, ~
llm/             agent config            ──scripts/llm.sh───▶ ~/.claude, ~/.codex, ~/.gemini/config
  AGENTS.md      instructions for every project, not for this repository
  skills/        reusable instructions
  hooks/         Claude Code and Codex hooks
  README.md      why each piece under llm/ exists
```

## Workflow

Only the owner uses this repository, so commit to `main` directly, without a feature branch or a pull request. This replaces the global rule to open a PR.

## Editing

- Most files are symlinked into place, so an edit is live as soon as it is saved, before any commit. `llm/AGENTS.md` and the skills and hooks under `llm/` affect every project on the machine.
- `config/git/.gitconfig`, `config/git/.gitconfig-work`, `config/zsh/zshrc.work` and `config/ssh/config` are copied or generated instead, so that each machine can differ. Changing them here does not change a machine that already has them, except the SSH config on Linux, which `make link` regenerates.
- Scripts branch on `uname -s`. On macOS an existing file is never replaced by a link; on Linux omarchy seeds some files first, and `scripts/link.sh` decides per app whether to replace, edit or keep them.
- Scripts must be safe to re-run and must work in macOS's bash 3.2.
- The marker `~/.config/dotfiles/personal` alone decides what is personal-only, in both the `Brewfile` and `scripts/llm.sh`. Do not detect how a machine is managed. Give a new third-party plugin `personal` in the third column of `llm/plugins.tsv`.
- Put reusable instructions in `llm/skills/`, not in commands. `llm/skills/herdr/` and the skills symlinked there are generated or pinned upstream copies; do not edit them in place.
- When behavior under `llm/` changes, update `llm/README.md` in the same commit.

## Checks

- `make test` only checks that files exist. For a shell script, run `bash -n <file>`.
- Codex title hook and `scripts/codex-config.py`: `python3 -B -m unittest scripts/tests/test_codex_title.py`
- `Brewfile`: `brew bundle list --all`, since plain `list` leaves out casks.
