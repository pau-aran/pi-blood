# Handoff, 2026-12-25

For whoever picks this up next. Read `AGENTS.md` and `PLAN.md` first; this file only says where
the last round stopped.

## State

- All work is on `daisy/affectionate-babbage-5gj0ap`, 209 commits ahead of `main`. Nothing from
  milestones 7 to 13 is on `main`, and no pull request is open, so CI has not run on it.
- On the tip, with Blood 0.0.22: `blood check` and `blood lint` pass, and `blood test` passes
  712 of 712.
- Milestones 1 to 13 are implemented and tested offline. Milestone 14 is not started.
- The older remote branches (`integration`, `m7-*` to `m13-*` and the rest) are all contained in
  this branch and can be deleted.

## First steps

1. Open a pull request from this branch to `main` and get CI green. It is the first CI run of
   about 25,000 new lines.
2. Try a live model. Nothing has ever been run against a real provider. Start with Anthropic and
   OpenAI in print mode, then one turn each in interactive and RPC mode. Use a separate key with
   a low spending limit (see Risks in `PLAN.md`).
3. Update the status line and the "Verified" section of `PLAN.md`; both still describe
   2026-12-24 and milestones 1 to 6 only.

## Not verified

- Google, Mistral, Azure, Vertex and Bedrock were written without access to the vendors'
  documentation, from Pi's docs and the vendors' npm packages. Least certain: the thinking fields
  Bedrock passes to Nova, leaving out `maxTokens` for Nova at high effort, and `reasoning_effort`
  for other Bedrock models. Bedrock's fixture is generated, not recorded from AWS.
- The base URLs of the 14 Chat Completions providers in `packages/ai/src/compatible.blood` were
  checked by web search only.
- Inline images were checked by the escape sequences sent, not in a real Kitty or iTerm2 window.
- Clipboard paste was tried only with a stand-in `wl-paste`; `xclip`, `xsel` and `pbpaste` are
  untested. The hidden key prompt of `pi_blood auth login` was not run on a real terminal.
- Pi resuming a session written by this branch, and the reverse, has not been repeated since
  milestone 3.

## To trace

- **A test may reach the network.** Twice during full runs the sandbox proxy logged refused
  connections to `api.z.ai`, `api.moonshot.ai` and `open.bigmodel.cn`. A later full run logged
  none. Those hosts appear in `packages/ai/src/compatible.blood`. `AGENTS.md` forbids tests that
  use the network.
- **Tests that failed once under load and passed alone:**
  - `an aborted command cannot outrun the kill by starting more jobs` (`bash_tests`). It races a
    cancel against 400 spawns.
  - `Escape ends a turn that is running a command` (`interactive_run_tests`).
  - `only a tool that ran has a duration` (`packages/agent/test/agent_tests.blood:172`).
- `fork, clone, new_session and switch_session move between session files` was flaky from a real
  lock race. It was fixed in the code and then passed 25 of 25; watch it on CI.

## Documented by Pi, neither implemented nor listed in PLAN.md

- Cloudflare as a provider.
- `terminal.hyperlinks` and `terminal.trueColor` with their `PI_*` variables (`terminal-setup.md`).
- `retry.provider.maxRetries` and `maxRetryDelayMs` are read but not used.
- In print mode a failed tool's stderr line does not name the tool, which is ambiguous now that
  calls run in parallel.
- Bedrock lists only the `global.` Claude models and Nova 2 Lite; other ids work without a price.
- An EKS identity token or a new `gcloud` sign-in is read only when the registry loads.

Everything else that was left out has a reason under "Left out of milestone N" in `PLAN.md`.

## Decisions waiting on the owner

- **Extensions, packages and codemode (milestone 14).** A Node or Bun helper process, or leave
  them out. The RPC extension-UI protocol and several MCP items depend on it.
- **Subscription sign-in.** It needs an OAuth client registered with each provider.

## Working notes

- New code since milestone 6 follows one pattern: a new file per feature, small edits to
  `cli/main.blood` and `core/conversation.blood`.
- `conversation.start(model, cwd, storage, settings, options: StartOptions = {})`. Anything that
  reaches `Conversation.run` needs the `pi_blood.coding_agent.mcp.Mcp` service; tests provide
  `Mcp.None`.
- Sessions are saved on the `.ToolMessage` event, not `.ToolEnd`. Code that matches on `Event`
  must handle both.
- A provider is added in `packages/ai/src/catalog.blood`.
- Blood 0.0.22 treats a callback as moved after a loop that forks; `start_queues` in
  `packages/agent/src/agent.blood` recurses instead, with a comment.
- Parallel work went well with every agent pushing to one branch and merging it before each
  push. Separate long-lived branches were what left the previous round half merged.
