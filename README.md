# pi-blood

A terminal coding agent written in [Blood](https://github.com/anomalyco/blood).

It is an independent, unofficial implementation modelled on the documented behaviour of
[Pi](https://github.com/earendil-works/pi) (MIT, Copyright (c) 2026 Earendil Inc.).
The code, prompts and themes here are its own.

Status: print mode works; interactive and RPC modes do not exist yet. See [PLAN.md](PLAN.md).

## Usage

```sh
blood build -o pi_blood
export ANTHROPIC_API_KEY=...
./pi_blood -p "Summarize this repository"
git diff | ./pi_blood -p "Review this change"
```

OpenAI models read `OPENAI_API_KEY` instead. Blood's TLS is unaudited, so use a separate key with a low spending limit.

The model can use `read`, `bash`, `edit` and `write` in the current directory, without asking first.
The reply streams to stdout; tool calls and errors go to stderr. Ctrl-C aborts the turn and kills
the running command. The exit status is 0 only when the reply is complete. Piped stdin goes in
front of the prompt.

| Option | Meaning |
|---|---|
| `-p`, `--print` | Run the prompt and exit; implied when stdin or stdout is redirected |
| `--model <id>` | `claude-*`, `gpt-*`, `anthropic/<id>` or `openai/<id>`; the default is `claude-opus-5-6` |

## Develop

Needs Clang 16+ and Blood; `package.blood` pins the version.

```sh
export PATH="$HOME/.blood/bin:$PATH"
blood test
blood check && blood lint
blood run
```
