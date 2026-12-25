# Plan

Reference: `earendil-works/pi` v1.11.0 at `906b29b89b027b56a5c9b5234ab01f23de399835`.
Move that pin deliberately; Pi changes daily.

## Approach

- Implement from Pi's docs, file formats and observable behaviour. Do not translate its
  source file by file.
- Write our own prompts, themes, help text and artwork.
- If a piece of Pi's source is ever copied, keep its MIT notice next to it.
- Packages follow Pi's layout: `coding-agent` uses `agent`, which uses `ai`, never the reverse;
  `tui` and `mcp` stand alone under `coding-agent`, and `extension` stands alone for the programs of others. Add a package only with the code that goes in it. Add each
  dependency in the milestone that uses it.

## Scope

Everything Pi's own documentation describes for its CLI, `ai`, `agent`, `tui` and `mcp`, apart from
the exclusions below. The core workflow came first, in milestones 1 to 6.

| Out | Why |
|---|---|
| `chord`, `durable`, `evals`, `telemetry`, `env`, `apps/` | Separate products |
| `/bug`, `/changelog`, Radius, analytics, `pi update` of Pi itself | Pi's own hosted services and releases |
| Windows, Termux | Blood's terminal and process code is only tested here on Linux |

## Milestones

Each one ends with a program that runs and tests that need no network or API key.

Status on 2026-12-24: all six are implemented and tested offline. No reply from a live model has been
received yet; that needs a real API key.

1. **Print mode.** `pi_blood -p "..."` streams one Anthropic reply to stdout.
   Done when a recorded SSE stream split at every byte offset decodes to the same message.
   Adds `http`, which brings TLS with it.
2. **Agent loop and tools.** Tool calls run until the model stops; Ctrl-C cancels and kills
   child processes. Done when a scripted model edits a file in a temp directory and an
   aborted `bash` leaves no process behind.
3. **Sessions.** Read and append Pi's version 3 JSONL, including its `id`/`parentId` tree.
   Done when a Pi session resumes here and the reverse, with unknown entries preserved.
4. **Interactive mode.** Editor, streamed output, tool results, footer. Done when
   `tui.TestApp` covers a full turn and a cancelled one. Adds `tui` and `md`.
5. **Context.** `AGENTS.md`, skills, compaction, and OpenAI as the second provider.
   Introduce a provider interface here, not earlier.
6. **RPC mode.** JSONL over stdin and stdout for the commands our scope supports.

Milestones 7 to 14 complete the scope. Pi's page for each area is the specification, and each
milestone is done when every documented item in its pages has a test or is listed here as left out.

7. **Settings and trust.** `settings.json` in both places, saved trust decisions, `/trust`.
8. **Models and providers.** Images, thinking levels, prompt caching, costs, retries, `auth.json`,
   `models.json`, OpenAI-compatible, Google, Bedrock, Mistral, Azure and Vertex APIs.
9. **Tools.** `grep`, `find`, `ls`, images in `read`, live `bash` output, tool selection flags.
10. **Sessions.** Selection by id, resume list, tree, fork, clone, labels, branch summaries,
    version 1 and 2 files, HTML export.
11. **Interactive mode.** Slash commands, completion, queueing, `!` commands, selectors, themes,
    keybindings, inline images.
12. **Prompts, JSON and RPC modes.** Prompt templates, `@file`, system prompt files, `--mode json`,
    the remaining RPC commands.
13. **MCP.** Servers over stdio and HTTP, `mcp.json`, exposure, OAuth, `pi_blood mcp`.
14. **Extensions, packages, codemode and the SDK.** All are in Blood where Pi has TypeScript and JavaScript: packages from git and
    local paths, and `codemode` scripts that are compiled when they run.

### Left out of milestone 8

- Sign-ins: Radius, which is Pi's own service. Pi's OAuth clients
  are its own, so most providers need a client that the user registers (see `oauth` in README.md). Until then only OpenAI,
  which registers a client during the sign-in, and OpenRouter work out of the box.
- `models.json`: `oauth`; the APIs `pi-decision` and `pi-image`, which are Pi's own service; and
  the parts of `inputLimits` that change no chat request in Pi either, such as `maxPerMessage`. `jpegQuality` is not heeded, as the
  image package chooses the quality.
- Keeping the cache warm (`cache_warming.blood`): what earlier requests for it cost is not shown again when a session is resumed,
  and extensions are not told.
- ChatGPT plans are asked over HTTP and not over a
  WebSocket, which Pi tries first. Requests with a sign-in say that pi_blood asks: Pi names GitHub's editor to Copilot and Anthropic's own
  program to Anthropic, and a provider may refuse a request that does not.
- OpenRouter's list of the models that a key may use is kept in `models-store-blood.json`, next to Pi's `models-store.json`, which is
  only read. An open `/model` list does not change when the answer comes; the next one has it.
- Models: `rank` and `label` of those that extensions register, and catalog updates from pi.dev (`pi update --models`): the
  list of built-in models is part of the program (`tools/catalog.py` writes it), and other ids of a provider work without being on it.
- Environment: `PI_OFFLINE`, `PI_SKIP_VERSION_CHECK`, `PI_SELF_UPDATE_COMMAND`, `PI_PACKAGE_DIR` and `PI_RADIUS_GATEWAY` are
  about services and packages that are not here. Proxies that are reached by HTTPS or SOCKS are refused, as only
  tunnels through `http://` proxies are written (`http_proxy.blood`). The clipboard and `trash` programs do not get the markers.
- The llama.cpp router with its `/llama` command, whose models `models.json` can name one by one.
- `refreshModels` and `oauth` of providers that extensions register.
- Clouds: AWS profiles that sign in with `aws login` or need a code from a device, and Google's workload identity with a program
  or a certificate, for which Blood's HTTP client would need to present one. Pi's libraries would also ask EC2's metadata service
  when `AWS_PROFILE` names a profile that is not there.
- What only tells a provider about Pi's own libraries: the headers `x-stainless-*`, `x-goog-api-client`, `sec-fetch-mode` and
  `accept-language`. The `user-agent`, and the names that OpenRouter, NVIDIA and OpenCode are given, are ours.
- Changing the tools or the system prompt in the middle of a conversation, with `defer_loading` and the placeholder tool
  that Pi sends to Anthropic for it. Nothing here changes them midway without starting the cache anew.
- Message threads on api.anthropic.com, where a request names the last reply and carries only what is new. Every request
  here has the whole conversation, which the model reads the same way. `supportsMessageThreads` does nothing.
- The diagnostics that Pi saves with a reply when it dropped strict schemas or Anthropic dropped thinking.

- What Pi moves once from its oldest versions: `oauth.json` and `apiKeys` in `settings.json` to `auth.json`, sessions
  beside the settings, and `commands` directories. Pi 1.11 does that itself when it starts, and pi_blood reads the result.
- Environment of the terminal: `PI_TUI_ESC_TIMEOUT`, `PI_PROGRAM_STATUS` and `OSC7577_TOKEN`, which is only kept from other programs.

### Left out of milestone 9

- **`powershell`.** It is for Windows.
- **Images.** The rotation that a
  photo's EXIF data asks for is not applied, and only the first picture of an animation survives making it smaller.

- **Parallel calls.** Pi's `toolExecution` option and a tool's `executionMode: "sequential"` have their counterpart in
  `agent.Order`, but no built-in tool needs it, and Pi has no setting for it. Results with `terminate`, which end the run
  early, come only from extensions. Calls to one MCP server run one after another, as its connection takes one request at a time.

### Left out of milestone 11

- **Commands.** `/share` and `/bug` upload to Pi's own services or a GitHub account. `/changelog` and `/llama`: Pi's release notes, and a provider that is
  out of scope. `/debug` writes a file for Pi's developers.
- **Keys.** The Windows and WSL defaults: Windows is out of scope, and WSL is not told apart. The mouse selects only in
  the conversation, where Pi also takes the editor and the footer. Words of Chinese and
  Japanese are not told apart by a dictionary: the keys for words take a run of such characters as one. Ctrl-V pastes no
  images or files on macOS, which has no command for them, and takes only the formats that models do.
  Without Kitty's keyboard protocol Ctrl-J submits, because Blood's terminal input does not tell its byte from Enter.
- **Themes.** `system` uses the terminal's 16 colors by their numbers, as Pi does for a terminal that
  answers no queries, instead of building colors from the palette. `export.*` are checked
  but have nothing to color yet: exported pages keep their own style. Those pages show a tool's result after its call and not in it, and have
  neither Pi's layout for each tool nor what an extension draws for its own.
- **Markdown.** Formulas and mermaid diagrams stay as they were written.
  Languages without rules of their own have the one color of a code block.
- **Settings.** `/settings` has only settings that something here reads. Missing are `outputPad`, `terminal.clearOnShrink`,
  `transport`, `sessionShareDestination`, `cacheWarming`, `markdown.mermaid`, `collapseChangelog`, `warnings`, and of `notices` `cacheWarming` and `reasoningDrops`. A change during a turn counts from its end on.
- **Images.** None in regular mode, where the view does not know its place on the screen. None inside tmux, screen or Zellij, unless forced: they do not pass them on. iTerm2 cannot show part of an
  image, so one that is partly scrolled off is blank. Only the first frame of an animation is sent to Kitty.

### Left out of milestone 12

- **Queries during a run.** `get_entries`, `get_tree` and `get_fork_messages` wait for the end of the run if the session is
  not saved. For a saved one a change of model, level or name is answered at once but shows there only with the next message.
- **RPC without a key.** Without a key for any model pi_blood does not start; Pi starts with a model named `unknown`.
- **Models in RPC.** `promptCache` and `inputLimits` are not sent, and `thinkingLevelMap` leaves out a level that the
  provider calls by its own name.
- **Arguments in RPC.** An unknown thinking level, queue mode or `streamingBehavior`, an empty message and a line that is
  `null` get an error. Pi takes the first four as they are, and ends on the last.
- **Images.** `@image` arguments work with `-p` and `--mode json`; interactive mode refuses them.

### Left out of milestone 13

- **Client ID Metadata Documents.** Pi identifies itself with a document on pi.dev. That document is Pi's and
  names Pi; we have not published one, so we register instead.
- **Problems of MCP servers in RPC mode.** The notice about them comes with the first prompt. Pi sends it once
  the servers have been tried after startup.
- **Replacing the MCP support by an extension.** The one that is built in connects the servers of extensions too.
- **Prompts, sampling and elicitation.** Pi's MCP page describes no use of server prompts, and Pi refuses the
  other two as well.
- **`2026-07-28` extensions and servers started elsewhere (`PipeTransport`).** Pi's package has them for other
  programs; `pi` itself does not use them with `mcp.json`.

### Left out of milestone 14

- **Extensions.** They are Blood programs that run as processes of their own, built by the `blood` toolchain when they are first
  used, and speak lines of JSON. `packages/extension` is the API for them. It depends on no other package and none depends on it: a copy of
  its source is part of `coding-agent` (`tools/extension_api.py` writes it), so that the program can build extensions by itself.
  Its README lists what is not there: components, overlays and editors of an extension's own, Markdown transformers, pending
  namespaces, and `prepareLoadout`.
- **Packages.** npm sources and the npm dependencies of a git package: there is no JavaScript here, and Blood has no central
  registry, so packages come from git and local paths. TypeScript extensions are listed as not loadable. Git's own output is not passed on. Packages for one run with `-e git:…` are
  not fetched.
- **Codemode.** Scripts are Blood, so those that Pi's documents show do not run. They start slower, as they are compiled, and
  none run without the `blood` toolchain. The functions have Blood's names, so a call to a model shows as
  `models.generate_images` where Pi has `models.generateImages`.
- **SDK.** The public functions of the packages, in Blood ([docs/sdk.md](docs/sdk.md)). There is no JavaScript client.

## Verified on 2026-12-24 with Blood 0.0.22

- `http` over Blood's TLS completes requests to `api.anthropic.com` and `api.openai.com`.
- `tui`'s counter example builds and its test passes.

- SSE events arrive one by one while the response is still open, from a local server.
- Cancelling kills a command's whole session. A process that calls `setsid` itself escapes.
- Pi 1.11.0 resumes our sessions and we resume Pi's. The Pi side is a manual check.

## Risks

- **TLS is unaudited.** Blood says not to use it in production, and real API keys would go
  through it. Use a separate key with a low spending limit. The alternative is running `curl`.
- **Blood is pre-alpha.** No compatibility before 1.0, and known ownership-checker gaps.
  Upgrade the toolchain in its own commit.
- **The HTTP client dials IPv4 only.**
