# SDK

`pi_blood` is made of Blood packages, and a program in Blood can use them without the command line. For a program in
another language, or one that wants `pi_blood` in a process of its own, there are `--mode json` and `--mode rpc`, whose records
are those of [Pi's CLI integration](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/cli-integration.md).

| Package | What it offers |
|---|---|
| `pi_blood.ai` | Models, their prices and keys, messages, and one streamed reply from any provider |
| `pi_blood.agent` | The loop that asks a model, runs the tools it calls, and asks again |
| `pi_blood.coding_agent` | Conversations with sessions, settings, tools, skills, compaction and MCP: what `pi_blood` itself runs on |
| `pi_blood.extension` | What [extensions](../packages/extension/README.md) are written against. It uses none of the others |

There are no stable versions yet, so pin a commit. In `package.blood`:

```blood
Dep {
    name: "pi_blood.coding_agent"
    source: .Git { url: "https://github.com/pau-aran/pi-blood.git", rev: "<commit>", path: "packages/coding-agent" }
    caps: [.Clock, .Env, .Fs, .Net, .Process, .Random, .Scheduler, .Stdio, .Tty], allow_ffi: true
}
```

The packages that it uses need the `grants` that [`workspace.blood`](../workspace.blood) has. `blood map 'pi_blood.ai.*' --docs`
lists every function with its description.

## Examples

These are whole programs in [`examples/sdk`](../examples/sdk), which the tests of this repository run with a stand-in for the model.

| Program | Shows |
|---|---|
| [`minimal.blood`](../examples/sdk/src/minimal.blood) | A question with the user's own settings and keys, streamed, in a saved session |
| [`own_tools.blood`](../examples/sdk/src/own_tools.blood) | A chosen model, thinking level and system prompt, nothing on disk, and a tool of the program's own |
| [`one_reply.blood`](../examples/sdk/src/one_reply.blood) | A single reply through `pi_blood.ai` |

`blood build pi_blood.examples.sdk.minimal.main -o minimal` builds the first one. It allows HTTP without TLS and private addresses,
which `http.Client` refuses by default, so that models on the user's own machine work.

## Conversations

`pi_blood.coding_agent.conversation.start(model, cwd, storage, settings, registry, options)` makes a `Conversation`:

- `model` is what `--model` takes, or `.None` for the one of the session or the settings.
- `cwd` is where tools work, and where context files, skills and project settings are looked for. It has to be absolute.
- `storage` is `.Unsaved`, `.New(dir)`, `.Resume(session)` or `.Copy { session, dir }`. `pi_blood.coding_agent.session.dir_for` gives
  the usual directory, `session.open(path)` reads a session file, and `session.Store` finds them.
- `settings` come from `settings.load_settings(home, agent_dir, cwd, approval)`. Directories without a
  `settings.json` give the defaults. `approval` is whether to trust the project; `.None` asks the saved decisions.
- `registry` comes from `registry.load(agent_dir, env)`. It reads `auth.json` and `models.json`, and keys from `env`.
- `options` are `StartOptions`: which tools, skills, prompt templates and context files to use, the system prompt, the
  thinking level, and an API key.

`Conversation.run(cancel, incoming, report)` runs until the model stops calling tools, and returns why it stopped:

- `cancel` is a `std.tasks.CancelSource`. Another task can end the run with it at any time.
- `incoming` is asked for user messages before every request: first for the prompt, then for whatever is to steer the run.
  `run_inputs` takes images too. What to send after the run is the next call.
- `report` gets a `Progress` for everything that happens. `.Agent(event)` holds text as it arrives, whole replies,
  tool calls and their results; others are about compaction and retries. Each message has been saved before it is reported.

A request that failed is no failure of `run`: the last `AssistantEnd` has `stop` and `error`. Between runs,
`set_model`, `set_thinking`, `compact`, `fork`, `move_to`, `new_session` and `switch_session` change the conversation, and
`messages()`, `model()` and `history()` show it.

## Services

A program decides what a conversation can reach, by the layers that it provides:

| Service | Usually | For something else |
|---|---|---|
| `http.Client` | `http.Client.Reactor(…)`, with `http.DnsLookup` | `http.Client.Stub` answers in tests. Allow plain HTTP and private addresses in the configuration for a model on your own machine |
| `pi_blood.coding_agent.mcp.Mcp` | `Mcp.None` | `Mcp.Connected(servers)` for the servers of `mcp.json`, or a layer that adds tools, as in `own_tools.blood` |
| `pi_blood.coding_agent.extensions.Extensions` | `Extensions.None` | `Extensions.Running(hub)` for [extensions](../packages/extension/README.md) in programs of their own |
| `std.sys.Fs`, `std.sys.Process`, `std.sys.Env`, … | `std.sys.Host` | `std.sys.MemFs`, `std.sys.Env.Fixed` |
| `std.tasks.Tasks` | `std.tasks.PoolTasks` | |

For MCP servers, `mcp.load_config(agent_dir, cwd, trusted)` reads the configuration, `mcp.open_servers` prepares the servers, a
forked `servers.connect_all()` connects them, and `mcp.close` ends them. `codemode` is one of the tools and is turned on
with `StartOptions.tools`, or by servers that need it; see [Codemode](codemode.md).

## Differences from Pi

- There is no object to subscribe to and dispose of. A run reports to the closure that it was given, and nothing goes on after it.
- There is no prompt queue. The program answers `incoming`, so it decides what steers a run and what follows it.
- Tools of the program come from the service `Mcp` and not from a list, because Blood does not store closures.
- Extensions are programs of their own, so there are none inside the embedding program.
