---
name: secret-env
description: Use when a task needs a password, API token or other secret in a dotenv file, or a command that reads one.
---

# secret-env

Secret values stay out of the conversation. They go into a dotenv file (default `.env.local`) through `scripts/envfile.sh`, and commands get them through `envfile.sh run`. The helper reports key names, lengths and status. Child processes can still expose secrets. When the host provides secure input such as T3 request_secret, use it for user-supplied values. Use the clipboard or terminal options below only on hosts without secure input.

```text
source of the value                 command (run from the project root)
a CLI that prints it                envfile.sh pull KEY -- gcloud secrets versions access latest --secret=NAME --project=P
the user, via clipboard             envfile.sh set KEY --clipboard        (user copies it first; the clipboard is cleared)
the user, typing                    user runs in their own terminal: envfile.sh set KEY
a command that needs the values     envfile.sh run -- <command>
which keys exist                    envfile.sh list   /   envfile.sh check KEY
remove one                          envfile.sh unset KEY
```

`-f FILE` picks another file. Call the script by absolute path: `bash <this skill>/scripts/envfile.sh ...`.

## Rules

- Never print a value: no `cat`, `grep`, `head`, `sed -n`, `Read`, `env`, `printenv`, `echo $KEY`, `set -x` on the file or the variables. To confirm a value landed, use `check` (prints its length).
- Never put a value on a command line or in a heredoc, a commit, a PR, a log line or a reply. Pass it through `run` or the program's own dotenv loading.
- Only `pull` from a command whose stdout is the value alone. A command that prints the value next to other text needs its own filter inside the `pull` command (for example `--format='value(...)'`), never a look at its output first.
- When asking the user for a value, say which key, what it is for, where they can find it, and what format it has. Use the host’s secure input when available. Otherwise, offer the clipboard or terminal options above. Do not ask them to paste it into the chat. If they paste it anyway, do not repeat it or store it from the chat (that would put it on a command line); tell them it is now in the transcript, suggest rotating it, and use one of the routes above for the new value.
- The file is written with mode 600. If `envfile.sh` warns that the file is not git-ignored, add it to `.gitignore` before anything else.
- `run` hands values to the child process. If that command echoes its configuration or environment, redirect its output to a file and read only the lines you need.

## When something fails

- `command failed; KEY not stored`: run the same command without `pull` only if its output cannot contain the value (an auth or permission error is printed on stderr, which `pull` already shows).
- `empty value`: the source printed nothing; check the secret name or the user's clipboard, not the file.
- A tool still needs the value in its own config file: use its environment or stdin support. Keep values out of process arguments.
