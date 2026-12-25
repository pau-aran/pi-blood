# Extensions

An extension of `pi_blood` is a Blood program written against this package, `pi_blood.extension`.
It offers what Pi's `extensions.md` offers to TypeScript, under the same names in Blood's spelling:
`pi.registerTool` is `pi.register_tool`, and `ctx.ui.notify` is `pi.notify`. `ctx` and `pi` are one value.

```blood
namespace hello

pub fn main() {
    provide { pi_blood.extension.Runtime } {
        pi_blood.extension.run { event, mut pi =>
            if event.name == "setup" {
                pi.register_command("hello", "Say hello")
                pi.on("tool_call")
                pi_blood.extension.Reply.None
            } else if event.is_command("hello") {
                pi.notify("Hello!")
                .None
            } else if event.is_call_of("bash") && event.input("command").contains("rm -rf") {
                pi_blood.extension.block("That is too dangerous")
            } else {
                .None
            }
        }
    }
}
```

Blood closures cannot be stored, so there is one handler instead of one per tool, command and event.
It gets everything as an `Event` and answers with a `Reply`. What it has to remember are variables of
`main`. The environment and other services that are not shared with tasks are out of reach inside `run`:
read them in `main` before it. `examples/extensions` in the repository has one example for each part of the API.

## Where extensions are

| Place | Loaded |
|---|---|
| `~/.pi/agent/extensions/*.blood` | always |
| `~/.pi/agent/extensions/*/package.blood` or `*/index.blood` | always |
| `.pi/extensions/`, laid out the same | when the project is trusted |
| paths in the setting `extensions` | always, or when the project is trusted |
| `--extension PATH`, `-e PATH` | always, even with `--no-extensions` |
| [packages](../../README.md#packages) | as their settings say |

- A single file starts with `namespace name` and has `name.main`.
- A directory with `index.blood` is the same, with more files beside it.
- A directory with `package.blood` is a Blood package. Its `entry` is started, and it lists
  `Dep { name: "pi_blood.extension" }` without a `source`, next to any other dependencies.

## How they run

Blood is compiled, so an extension is built the first time, which needs the `blood` toolchain of
<https://github.com/anomalyco/blood> on `PATH` and a few seconds. The program is kept in
`~/.cache/pi_blood/extensions` under a hash of its source, this package and the compiler's version, and
is built again when one of them changes. Without extensions the toolchain is not needed.

Each extension runs as a process of its own for as long as the session does. It handles one event at a
time, in the order of loading, and `pi_blood` waits for the answer. One that crashes is reported and left out.

`/reload` stops them all, builds what has changed and starts them again.

## Protocol

One JSON object to a line, over the extension's stdin and stdout. Anything else on stdout is ignored, and
stderr is shown when the extension fails. This package hides all of it.

From `pi_blood`:

| `type` | Fields | |
|---|---|---|
| `start` | `protocol`, `path`, `cwd`, `mode`, `hasUI` | The first line |
| `event` | `id`, `event` | `event.type` is the event's name. Answered by a `result` with the same `id` |
| `response` | `id`, `value` or `error` | Answers a `call` |
| `cancel` | `id` | The user has cancelled what event `id` is about. The `result` is still expected |

The end of stdin asks the extension to exit.

From the extension:

| `type` | Fields | |
|---|---|---|
| `call` | `method`, `params`, `id` if an answer is wanted | Works during an event, and between events for what `timer` handlers do |
| `result` | `id`, `value` or `error` | Ends an event |

Besides Pi's lifecycle events, whose fields and results are those of Pi's `extensions.md`, there are:

| Event | Fields | `value` |
|---|---|---|
| `setup` | | |
| `tool` | `toolName`, `toolCallId`, `params` | `content`, `details`, `isError`, `terminate` |
| `command` | `name`, `args` | |
| `shortcut` | `key` | |
| `complete` | `name`, `prefix` | `items`, each with `value`, `label` and `description` |
| `route` | `model`, `thinkingLevel`, `reason`, `messages`, `previous`, `failed`, `state` | `model` (`provider/id`), `thinkingLevel`, `state` |
| `stream` | `model`, `systemPrompt`, `messages`, `tools`, `thinkingLevel` | `stopReason`, `usage`, `errorMessage`, after calls of `streamEvent` |
| `render_call` | `toolName`, `toolCallId`, `args`, `expanded` | `lines`, or nothing for the usual look |
| `render_result` | `toolName`, `toolCallId`, `content`, `details`, `isError`, `expanded` | `lines` |
| `render_message`, `render_entry` | `message` or `entry`, `expanded` | `lines` |
| `timer` | `name` | Comes from this package, not over the protocol |

Where a TypeScript handler changes its event in place, the `value` has the new field: `input` for `tool_call`, and `headers`
for `before_provider_headers`. `user_bash` is answered with another `command`, or with the `result`.

A line in `lines` is a text, or a list of parts with `text` and maybe `color`, `background` and `bold`. Colors are the names of
the theme, such as `accent`.

Methods have the names of Pi's functions, with `ui.` or `session.` in front where Pi has `ctx.ui` and
`ctx.sessionManager`. Each function in `src/register.blood`, `src/ui.blood` and `src/session.blood` is one
method; look there for the `params`.

## What is different from Pi

- **Lines in place of components.** The screen belongs to `pi_blood`, and an extension only sends it lines. There are widgets, a
  header, a footer, lines in place of the editor that get every key (`Pi.custom`), and drawings of tools, messages and
  entries. There are no overlays, no editor of one's own, no focus, no mouse and no images, and an extension does not learn how wide the screen is:
  lines are wrapped.
- **No Markdown transformers.**
- **No pending namespaces.** Tools can be registered at any time, but a script does not wait for them.
- `add_autocomplete_provider` completes words that start with a text. It cannot replace the completion of commands and paths.
- An extension handles one event at a time, so a tool cannot call a tool of its own extension, and `Pi.exec` and dialogs keep its other events waiting.
- Partial results of a tool are shown as text, also if the extension draws the result.
- `context` in `turn_end` and `agent_before_settle` has `contextMessages`, `llmMessages` and `canContinue`, but neither `contextEntries` nor
  `pendingMessages`, and is not built again from what an earlier handler proposes.
- `systemPromptOptions` in `before_agent_start` has no `sections`, `hiddenTools`, `promptGuidelines` or `toolGuidelines`.
- **No keys.** `before_provider_headers` shows the headers that the user has set for the model, and neither the key nor another one whose name or
  value looks like a credential. It can still set or remove any header. Such fields are left out of `after_provider_response` and
  `get_settings` too, and `get_mcp_servers` and `mcp_servers_change` leave out `env` and `headers`. An extension that streams a provider itself
  has to find its key itself: `stream` has none. Only what is in the environment of `pi_blood` is in that of its extensions, as with Pi.
- `prepareLoadout` and `directCallError` are not asked for. Only the built-in `codemode` changes how tools are declared.
- The hooks of requests, such as `before_provider_request`, do not see providers that an extension streams itself.
- `cache_warming_decision` never comes, as caches are not kept warm.
- A `project_trust` handler runs before there is a screen, so `hasUI` is false in it.
- `/login` for a provider of an extension takes a key; `oauth` in its configuration has no effect.
