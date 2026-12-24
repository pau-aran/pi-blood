# Plan

Reference: `earendil-works/pi` v1.11.0 at `906b29b89b027b56a5c9b5234ab01f23de399835`.
Move that pin deliberately; Pi changes daily.

## Approach

- Implement from Pi's docs, file formats and observable behaviour. Do not translate its
  source file by file.
- Write our own prompts, themes, help text and artwork.
- If a piece of Pi's source is ever copied, keep its MIT notice next to it.
- Packages follow Pi's layout: `coding-agent` uses `agent`, which uses `ai`, never the reverse;
  `tui` stands alone under `coding-agent`. Add a package only with the code that goes in it. Add each
  dependency in the milestone that uses it.

## Scope

Pi's CLI, `ai`, `agent` and `tui` packages are about 137,000 lines of TypeScript.
Target the core workflow, not parity.

| In | Out |
|---|---|
| Streaming chat, agent loop | `chord`, `durable`, `evals`, everything in `apps/` |
| `read`, `bash`, `edit`, `write` | OAuth and subscription logins |
| Anthropic, then OpenAI, with API keys | Other providers |
| Sessions, compaction, skills, `AGENTS.md` | npm packages, TypeScript extensions |
| Print, interactive and RPC modes | Windows |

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

## Open decision

Extensions: Pi loads TypeScript, which Blood cannot run. Decide after milestone 6 between
none, external processes over JSONL, or the `lua` package.
