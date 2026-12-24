# pi-blood

A terminal coding agent written in [Blood](https://github.com/anomalyco/blood).

It is an independent, unofficial implementation modelled on the documented behaviour of
[Pi](https://github.com/earendil-works/pi) (MIT, Copyright (c) 2026 Earendil Inc.).
The code, prompts and themes here are its own.

Status: interactive and print modes work; RPC mode does not exist yet. See [PLAN.md](PLAN.md).

## Usage

```sh
blood build -o pi_blood
export ANTHROPIC_API_KEY=...
./pi_blood
./pi_blood "Explain this repository"
./pi_blood -p "Summarize this repository"
git diff | ./pi_blood -p "Review this change"
```

OpenAI models read `OPENAI_API_KEY` instead. Blood's TLS is unaudited, so use a separate key with a low spending limit.

The model can use `read`, `bash`, `edit` and `write` in the current directory, without asking first.

In a terminal, `pi_blood` opens the interactive view and asks the prompt, if there is one, at once.

| Key | Action |
|---|---|
| Enter | Send the prompt; while a turn runs, it stays in the editor |
| Shift-Enter, Alt-Enter | New line |
| Escape | Cancel the turn and kill the running command |
| Ctrl-C | The same; twice in a row exits |
| Ctrl-D | Exit when the editor is empty |
| Page Up, Page Down, mouse wheel | Scroll |

With `-p`, the reply streams to stdout; tool calls and errors go to stderr. Ctrl-C aborts the turn
and kills the running command. In both modes SIGTERM, SIGHUP and closing the terminal do that too,
and `pi_blood` then exits with status 1. The exit status is 0 only when the reply is complete. Piped stdin
goes in front of the prompt.

`AGENTS.md` files and skills are read from the places Pi reads them, and a prompt that starts with
`/skill:name` loads that skill. A project's own skills are skipped, with a warning, unless you
pass `--approve`.

When the context is nearly full, a summary replaces its older messages. Both modes say when that
happens, print mode on stderr.

| Option | Meaning |
|---|---|
| `-p`, `--print` | Run the prompt and exit; implied when stdin or stdout is redirected |
| `--model <id>` | `claude-*`, `gpt-*`, `anthropic/<id>` or `openai/<id>`; the default is the resumed session's model, or `claude-opus-5-6` |
| `-c`, `--continue` | Continue the newest session of the current directory |
| `--session <path>` | Continue a session file, in the directory it belongs to |
| `--no-session` | Do not save the session |
| `-a`, `--approve` | Trust the project for this run: also load skills from its `.pi/skills` and `.agents/skills` |

Sessions are saved in Pi's own format and place, `~/.pi/agent/sessions/`, so Pi can continue them
and the reverse. `PI_CODING_AGENT_DIR` replaces `~/.pi/agent`.

## Develop

Needs Clang 16+ and Blood; `package.blood` pins the version.

```sh
export PATH="$HOME/.blood/bin:$PATH"
blood test
blood check && blood lint
blood run
```
