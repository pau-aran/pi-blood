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
`main`. `examples/extensions` in the repository has one example for each part of the API.

## Where extensions are

| Place | Loaded |
|---|---|
| `~/.pi/agent/extensions/*.blood` | always |
| `~/.pi/agent/extensions/*/package.blood` or `*/index.blood` | always |
| `.pi/extensions/`, laid out the same | when the project is trusted |
| paths in the setting `extensions` | always, or when the project is trusted |
| `--extension PATH`, `-e PATH` | always, even with `--no-extensions` |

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

`tool_call` changes the arguments of a call with a `value` that has `input`.

Methods have the names of Pi's functions, with `ui.` or `session.` in front where Pi has `ctx.ui` and
`ctx.sessionManager`. Each function in `src/register.blood`, `src/ui.blood` and `src/session.blood` is one
method; look there for the `params`.
