# pi-blood

A terminal coding agent written in [Blood](https://github.com/anomalyco/blood).

It is an independent, unofficial implementation modelled on the documented behaviour of
[Pi](https://github.com/earendil-works/pi) (MIT, Copyright (c) 2026 Earendil Inc.).
The code, prompts and themes here are its own.

Status: interactive, print and RPC modes work in offline tests, but not yet tried with a live model. See
[PLAN.md](PLAN.md).

## Usage

```sh
blood pkg fetch
blood build pi_blood.coding_agent.main -o pi_blood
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

With `--mode rpc`, another program drives it: commands go in as JSON lines on stdin, and responses
and events come out as JSON lines on stdout, in the format of
[Pi's RPC mode](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/rpc.md).

```sh
(echo '{"type":"prompt","message":"Hello"}'; sleep 20) | ./pi_blood --mode rpc --no-session
```

It serves `prompt`, `steer`, `follow_up`, `abort`, `new_session`, `compact`, `set_model`,
`set_session_name`, `get_state`, `get_messages`, `get_last_assistant_text`, `get_session_stats`, `bash` and
`abort_bash`. Any other command is answered with an error, and so is a prompt with images. During a run,
`set_model` and `set_session_name` take effect when it ends. Closing stdin, or SIGTERM, cancels
what is running, kills its processes and exits. A second signal exits at once.

`AGENTS.md` files and skills are read from the places Pi reads them, and a prompt that starts with
`/skill:name` loads that skill. A project's own skills are skipped, with a warning, unless you
pass `--approve`.

When the context is nearly full, a summary replaces its older messages. Both modes say when that
happens, print mode on stderr.

## MCP servers

`pi_blood` reads the same `mcp.json` as Pi: `~/.pi/agent/mcp.json`, and `.pi/mcp.json` of a trusted
project. [Pi's page](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/mcp.md)
describes the file.

```sh
./pi_blood mcp add files -- npx -y @modelcontextprotocol/server-filesystem .
./pi_blood mcp add docs --url https://example.com/mcp --bearer-token-env-var DOCS_TOKEN
./pi_blood mcp list
./pi_blood mcp remove docs
```

`add` and `remove` take `-l` for the project's file. `list` connects to every enabled server and exits
with 1 if one does not work or an entry is invalid; `--json` is for programs.

The model sees tools with `"exposure": "direct"` at once and finds all others with `tool_search`,
because there is no codemode here. What a server logs goes to `~/.pi/agent/mcp.log`. Not supported yet:
signing in with OAuth, `auth`, and `/mcp`.

## Options

| Option | Meaning |
|---|---|
| `-p`, `--print` | Run the prompt and exit; implied when stdin or stdout is redirected |
| `--mode rpc` | Serve JSON commands on stdin; takes no prompt |
| `--model <id>` | `claude-*`, `gpt-*`, `anthropic/<id>` or `openai/<id>`; the default is the resumed session's model, or `claude-opus-5-6` |
| `-c`, `--continue` | Continue the newest session of the current directory |
| `--session <path>` | Continue a session file, in the directory it belongs to |
| `--no-session` | Do not save the session |
| `-a`, `--approve` | Trust the project for this run: also load skills from its `.pi/skills` and `.agents/skills`, and MCP servers from its `.pi/mcp.json` |
| `--no-mcp` | Do not connect to MCP servers |

Sessions are saved in Pi's own format and place, `~/.pi/agent/sessions/`, so Pi can continue them
and the reverse. `PI_CODING_AGENT_DIR` replaces `~/.pi/agent`.

## Develop

Needs Clang 16+ and Blood; `workspace.blood` pins the version. Run the commands from the repository
root, where the tests look for their data.

The layout follows Pi's. Each package has its sources in `src/` and its tests in `test/`.

| Package | Holds | Uses |
|---|---|---|
| `packages/ai` | Messages, providers and streaming | |
| `packages/agent` | The agent loop | `ai` |
| `packages/mcp` | A Model Context Protocol client over stdio and streamable HTTP; knows nothing of the agent | |
| `packages/tui` | Plain text and Markdown as styled terminal rows; knows nothing of the agent | |
| `packages/coding-agent` | The program: command line, sessions, context, skills, compaction, tools, MCP servers and modes | `agent`, `ai`, `mcp`, `tui` |

```sh
export PATH="$HOME/.blood/bin:$PATH"
blood pkg fetch
blood test
blood check && blood lint
blood run pi_blood.coding_agent.main
```
