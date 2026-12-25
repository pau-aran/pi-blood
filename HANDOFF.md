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
- `pyte` ignores the sequences that scroll part of the screen (`CSI S` and `CSI T`), which `tui` sends when
  the transcript moves. That once made a tool panel come out blank; `capture.py` now adds them, and
  the screen after partial updates is the same as after a full repaint. It was never our bug.

## Compared so far, and what was not

Compared and matching: the header (closed and open), a prompt, `read`, `bash` and a failed `edit` panel, a Markdown
reply, the editor (growth, wrapping, movement, paste markers, clicks), the footer, regular mode, and what full screen
puts over the conversation (scrollbar, selection, search). To see which color role a program uses, compare both with a theme
file that has another color for each role.

Not yet compared with the real Pi, so assume differences:

- Every selector and dialog: `/model`, `/settings`, `/resume`, `/tree`, `/theme`, `/hotkeys`,
  `/session`, `/mcp`, the login prompt.
- Completion menus for `/`, `@` and paths; the queue shown while a turn runs; `!` commands.
- Images.
- Narrow terminals, but for the header, the editor and the footer.

## Known differences in the interactive view

- **Footer.** Pi adds a billing label for subscriptions, which are out of scope.
- **Code.** `highlight_*.blood` colors the common languages as Pi does, apart from rare constructs.
  Ruby, PHP, C#, Kotlin, Swift, Lua and makefiles are only close, and other languages have one color.
- **Markdown.** Control characters are dropped, where Pi passes them to the terminal.
- **Tools.** The path of a tool is in the theme's `accent`, which is red here and purple in Pi's
  theme. `Took` is shown for `bash` only; check which other tools Pi shows it for. A successful
  `edit` or `write` has no diff. Our error texts are our own.
- **Themes.** `system` mixes its panels and faint text with shares of our own.
- **Full screen.** The rows of a selection that are empty stay marked, where Pi forgets some of them.
- **Header.** Pi lists `[Extensions]` and their issues too. Its line about explaining itself is
  replaced by one about `/hotkeys`.
- **Keys.** Names are lowercase as in Pi, but `pi_blood.tui.key_label` still decides the words
  (`escape`, `ctrl+c`); check the rest against Pi's `keybindings.md`.
- **Messages.** All wording is ours, as `AGENTS.md` requires. "Exactly like Pi" stops there
  unless the owner lifts that rule too.

## Left to port

From comparing `pi --help` and Pi's `slash-commands.md` with ours, and the lists in `PLAN.md`:

- **Flags Pi has and we lack:** `--extension`, `--no-extensions`.
- **Slash commands:** `/login`, `/logout`, `/share`, `/bug`, `/changelog`, `/llama`.
- **Milestone 14:** loading extensions, which are Blood programs here (`packages/extension` has their
  API), and with it the extensions of packages, MCP servers from extensions, virtual models, custom
  providers, and the rest of the RPC extension-UI protocol. Packages, codemode with the image and
  decision models, and the SDK page are done.
- **Subscription sign-in** (OAuth) with `auth print-bearer-token`: also an open decision.
- **Providers without a module:** Cloudflare, GitHub Copilot, OpenCode, Kimi, Meta, MiniMax, Qwen,
  Xiaomi, Moonshot China, Ant Ling, TypeSafe, llama.cpp router.
- **Settings read by nothing:** cache warming; the list in `PLAN.md` has the others.
- **Interactive:** `!` commands beside a running turn, `/resume` switching between this directory and
  all, `trash` on delete, `@image` arguments in interactive mode.
- Everything under "Left out of milestone N" in `PLAN.md`. Each entry there has its reason;
  several reasons are limits of Blood (such as no RSA signing).

## Not verified

- No live model: start with Anthropic and OpenAI in print mode, then one turn each in
  interactive and RPC mode, with a key that has a low spending limit.
- Google, Mistral, Azure, Vertex and Bedrock were written without the vendors' documentation.
- The base URLs of the 14 Chat Completions providers were checked by web search only.
- Inline images, clipboard paste with `xclip`, `xsel` and `pbpaste`, and the hidden key prompt of
  `pi_blood auth login` were not tried on a real terminal.

## Files shared with Pi

Compared with Pi 1.11.0 by running both on the same directories: sessions of versions 1 to 3 continued by either
program and handed back, compaction, `settings.json`, `auth.json`, `models.json`, `trust.json`, `keybindings.json`,
context files, skills and prompt templates. Remaining differences:

- System prompts and tool descriptions are our own, so the first turn after a switch records a changed prompt and the
  tools anew. That costs one uncached request and nothing else.
- Session files are only readable for the user here. Pi creates empty `auth.json` and `models-store.json`; pi_blood does not.
- An unknown action in `keybindings.json` gets a warning here and nothing in Pi.
- Frontmatter: a tag, an anchor or a nested value reads as no text.

## To trace

- A test may reach the network: the sandbox proxy twice logged refused connections to
  `api.z.ai`, `api.moonshot.ai` and `open.bigmodel.cn` during full runs.
- Tests that failed once under load and passed alone: `an aborted command cannot outrun the kill
  by starting more jobs`, `Escape ends a turn that is running a command`, `Alt-Up and Escape put
  queued prompts back in the editor`, `only a tool that ran has a duration`.
- Traced and fixed: the context figure was 5.2% where Pi showed 5.3%. Pi rounds to one decimal;
  we cut. We now round.

## Stale

- The status line and the "Verified" section of `PLAN.md` still describe 2026-12-24 and
  milestones 1 to 6.

## Working notes

- The view is in `packages/coding-agent/src/modes/interactive/`: `chrome.blood` and `header.blood` (rules, header),
  `footer.blood`, `interactive.blood` (transcript), `tool_panels.blood`, `editor_view.blood`, `page_view.blood`,
  `selection.blood` and `transcript_search.blood` (over the conversation), `view_loop.blood` (terminal),
  `built_in_themes.blood` and `system_theme.blood` (colors).
  Markdown is in `packages/tui/src/markdown*.blood`, code in `highlight*.blood` beside it.
- Most interactive tests run with the header hidden (`open_screen` sets `startup = .Quiet`).
- `conversation.start(model, cwd, storage, settings, options: StartOptions = {})`. Anything that
  reaches `Conversation.run` needs the `pi_blood.coding_agent.mcp.Mcp` service; tests provide
  `Mcp.None`.
- Sessions are saved on the `.ToolMessage` event, not `.ToolEnd`.
- A provider is added in `packages/ai/src/catalog.blood`.
- Commit as `pau-aran` with no co-author or attribution lines. The owner has allowed pushing to
  `main` directly.
