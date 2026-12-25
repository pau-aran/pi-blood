# Handoff, 2026-12-25 (second)

For the session that makes `pi_blood` work exactly like Pi. Read `AGENTS.md` and `PLAN.md` first.
This file says where things stand, how to compare against the real Pi, and what is left.

## State

- Everything is on `main` (and on `daisy/affectionate-babbage-5gj0ap`, the same commit). No pull
  request is open.
- With Blood 0.0.22: `blood check` and `blood lint` pass, `blood test` passes 720 of 720.
- Milestones 1 to 13 are implemented and tested offline. Milestone 14 is not started.
- The interactive view was rebuilt against the real Pi 1.11.0, row by row, for one scripted turn.
  The colors are Blood's (`ui.tokens`), and the mark is Pi's, in three reds, on the owner's word.
  `AGENTS.md` still says not to paste Pi's artwork; the owner made this one exception.
- No reply from a live model has ever been received.

## How to compare with the real Pi

This is what found a dozen differences that reading Pi's docs had missed. Do it for every screen
before calling it done.

```
npm install --prefix /tmp/realpi --ignore-scripts @earendil-works/pi-coding-agent@1.11.0
pip install pyte
blood build pi_blood.coding_agent.main -o tools/compare/pi_blood
python3 tools/compare/server.py 8765 &
python3 tools/compare/capture.py dark /tmp/ours 'turn|Why does the parser lose the last token?\r|6'
REAL_PI=/tmp/realpi/node_modules/.bin/pi python3 tools/compare/capture.py dark /tmp/pi 'turn|Why does the parser lose the last token?\r|8'
```

- `server.py` is a stand-in Chat Completions model: a reply with `read`, `bash` and `edit` calls,
  then a Markdown reply. `capture.py` runs either program in a pty with a throwaway `HOME`, a
  demo project, a skill and a prompt template, prints each screen as text, and writes every cell
  with its colors to `<out>-<name>.json`. Each argument after the output prefix is
  `name|keys|seconds to wait`.
- Diff the printed text first, then the colors in the JSON.
- `capture.py` forces a full repaint before each dump, because the `pyte` emulator mishandled one
  of our partial updates (a tool panel came out blank). That was never checked in a real
  terminal: it may be a real drawing bug of ours.

## Compared so far, and what was not

Compared and matching: the header, a prompt, `read`, `bash` and a failed `edit` panel, a Markdown
reply, the rules around the editor, the footer.

Not yet compared with the real Pi, so assume differences:

- Every selector and dialog: `/model`, `/settings`, `/resume`, `/tree`, `/theme`, `/hotkeys`,
  `/session`, `/mcp`, the trust prompt, the login prompt.
- Completion menus for `/`, `@` and paths; the queue shown while a turn runs; `!` commands.
- A turn while it runs: Pi has an animated working line with its own messages; ours is a fixed
  `Working...` on the upper rule.
- Thinking blocks, shown and hidden; a running tool; live `bash` output; a long tool result cut
  short; ctrl+o full output; `write`, `grep`, `find`, `ls` panels; an edit that works, which Pi
  shows as a diff.
- Images, compaction and retry notices, errors from the provider, cancelling.
- The light theme, the `system` theme, and narrow terminals.
- Print mode, `--mode json` and RPC mode output, byte for byte against Pi for the same script.

## Known differences in the interactive view

- **Footer.** Pi adds the git branch and the session name after the directory, `CH<n>%` (cache hit
  rate) when a cache was used, and a billing label for subscriptions. It colors the context
  figure as a warning above 70% and as an error above 90%, and shows `?` after a compaction until
  the next reply. Pi's context figure adds an estimate for messages after the last reply; ours
  is the last reply's usage only.
- **Code.** Our highlighter is one small scanner for every language (keywords, strings, numbers,
  comments, defined names). Pi highlights per language and also colors parameters and types.
- **Tools.** The path of a tool is in the theme's `accent`, which is red here and purple in Pi's
  theme. `Took` is shown for `bash` only; check which other tools Pi shows it for. A successful
  `edit` or `write` has no diff. Our error texts are our own.
- **Header.** Pi lists `[Extensions]` too. Its line about explaining itself is replaced by one
  about `/hotkeys`. ctrl+o shows our key list, not Pi's startup help.
- **Keys.** Names are lowercase as in Pi, but `pi_blood.tui.key_label` still decides the words
  (`escape`, `ctrl+c`); check the rest against Pi's `keybindings.md`.
- **Messages.** All wording is ours, as `AGENTS.md` requires. "Exactly like Pi" stops there
  unless the owner lifts that rule too.

## Left to port

From comparing `pi --help` and Pi's `slash-commands.md` with ours, and the lists in `PLAN.md`:

- **Flags Pi has and we lack:** `--agent-dir`, `--theme`, `--no-themes`, `--tui-mode`,
  `--offline`, `--verbose`, `--extension`, `--no-extensions`.
- **Subcommands:** `pi install`, `remove`, `uninstall`, `update`, `list`, `config`. All are about
  packages and extensions.
- **Slash commands:** `/login`, `/logout`, `/share`, `/bug`, `/changelog`, `/llama`.
- **Milestone 14:** extensions, packages, codemode, the SDK, virtual models, custom providers
  from extensions, and the RPC extension-UI protocol. Pi's extensions are TypeScript; this needs
  the owner's decision (a Node or Bun helper process, or leave out).
- **Subscription sign-in** (OAuth) with `auth print-bearer-token`: also an open decision.
- **Providers without a module:** Cloudflare, GitHub Copilot, OpenCode, Kimi, Meta, MiniMax, Qwen,
  Xiaomi, Moonshot China, Ant Ling, TypeSafe, llama.cpp router.
- **Settings read by nothing:** `terminal.hyperlinks`, `terminal.trueColor`, `httpProxy`,
  `retry.provider.maxRetries`, `retry.provider.maxRetryDelayMs`, `tuiMode`, cache warming.
- **Interactive:** search in the transcript, copy of a selection, `!` commands beside a running
  turn, theme files reloaded when they change, `/resume` switching between this directory and
  all, `trash` on delete, `@image` arguments in interactive mode.
- **Streaming:** tool calls arrive whole instead of as deltas; `message_update` has no usage
  until the end.
- Everything under "Left out of milestone N" in `PLAN.md`. Each entry there has its reason;
  several reasons are limits of Blood (no proxy support, no RSA signing).

## Not verified

- No live model: start with Anthropic and OpenAI in print mode, then one turn each in
  interactive and RPC mode, with a key that has a low spending limit.
- Google, Mistral, Azure, Vertex and Bedrock were written without the vendors' documentation.
- The base URLs of the 14 Chat Completions providers were checked by web search only.
- Inline images, clipboard paste with `xclip`, `xsel` and `pbpaste`, and the hidden key prompt of
  `pi_blood auth login` were not tried on a real terminal.
- Pi resuming a session written here, and the reverse, has not been repeated since milestone 3.
  With the real Pi installed as above, this is now easy to test.

## To trace

- A test may reach the network: the sandbox proxy twice logged refused connections to
  `api.z.ai`, `api.moonshot.ai` and `open.bigmodel.cn` during full runs.
- Tests that failed once under load and passed alone: `an aborted command cannot outrun the kill
  by starting more jobs`, `Escape ends a turn that is running a command`, `Alt-Up and Escape put
  queued prompts back in the editor`, `only a tool that ran has a duration`.
- The blank tool panel under `pyte`, described above.
- Traced and fixed: the context figure was 5.2% where Pi showed 5.3%. Pi rounds to one decimal;
  we cut. We now round.

## Stale

- The status line and the "Verified" section of `PLAN.md` still describe 2026-12-24 and
  milestones 1 to 6. "Left out of milestone 11" still says code is not highlighted.
- `VERSION` in `modes/interactive/chrome.blood` is a constant `0.1.0`.

## Working notes

- The view is in `packages/coding-agent/src/modes/interactive/`: `chrome.blood` (header, rules,
  footer), `interactive.blood` (transcript, panels), `built_in_themes.blood` (colors).
  Markdown and code are in `packages/tui/src/styled_rows.blood`.
- Most interactive tests run with the header hidden (`open_screen` sets `startup = .Quiet`).
- `conversation.start(model, cwd, storage, settings, options: StartOptions = {})`. Anything that
  reaches `Conversation.run` needs the `pi_blood.coding_agent.mcp.Mcp` service; tests provide
  `Mcp.None`.
- Sessions are saved on the `.ToolMessage` event, not `.ToolEnd`.
- A provider is added in `packages/ai/src/catalog.blood`.
- Commit as `pau-aran` with no co-author or attribution lines. The owner has allowed pushing to
  `main` directly.
