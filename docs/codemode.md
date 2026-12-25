# Codemode

`codemode` is a tool that runs a script the model writes. The script calls the other tools, and only what it shows
goes back to the model. One script can read a hundred files and answer with three lines.

Pi's scripts are JavaScript. Here they are Blood, and everything else is as in Pi: the tool has the same name, the same
`code` parameter, the same options and the same form of result, and session files have the same entries.

Scripts are compiled, so the `blood` toolchain has to be on the machine (on `PATH`, or in `~/.blood/bin`). A script takes a
few seconds to start the first time, and about a second once the compiler is warm. `~/.cache/pi_blood/codemode` keeps up to 300 MB
for each of the four scripts that can be compiled at the same time; it can be deleted at any time.

## Turn it on

- An MCP server whose tools have the exposure `codemode`, which is the default, turns it on. `"autoEnableCodemode": false`
  in `mcp.json` stops that. Without the `blood` toolchain, `tool_search` takes its place.
- `"defaultTools": ["+codemode"]` in `settings.json`, or `--tools +codemode`, turns it on without one.

```json
{ "codemode": { "mode": "only", "inlineBudget": 2000 } }
```

- `mode`: with `on`, the default, the model can call its tools directly too. With `only`, scripts are the one way to
  them.
- `inlineBudget`: about how many tokens of signatures of MCP tools the system prompt may have. The default is 0:
  the prompt has the names of the servers, and scripts look the rest up.

## Scripts

A script is the body of a function: statements, with functions and types behind them, at the start of a line.

```blood
let list = tools.bash(command: "git ls-files '*.md'")?
let files = list.output.lines()
let texts = std.tasks.par_map(files) { path => try tools.read(path: path.clone()) }
for i in 0..files.len() {
    if texts[i] is .Ok(found) && has_todo(found) { text(files[i]) }
}

fn has_todo(page: str) -> bool { page.contains("TODO") }
```

A tool is a function with named arguments. Optional ones are `Option`s: `tools.read(path: "a", limit: .Some(20))?`.
`?` ends the script when the call fails, and `try` makes a `Result` of it. Most tools give their text. `bash` gives a
struct with `output`, `truncated`, `exit_code` and `wall_time_seconds`, also when the command fails. An MCP tool gives its
whole result (`content`, `structuredContent`, `isError`), also when it reports an error. Up to 16 calls run at the same time.
Calls that `pi_blood` would not run side by side, such as two edits of one file, wait for each other.

| Function | What it does |
|---|---|
| `text(value)` | Adds to the output: a string as it is, anything else as JSON |
| `log(value)` | Adds a line to the console output, which goes behind the rest |
| `image(value)?` | Shows an image: from `tools.read_image`, an MCP result, or a `data:` URL |
| `tools.read_image(path: "a.png")?` | Reads an image, as `data`, `mimeType` and `note` |
| `store("key", value)?`, `load("key")`, `forget("key")` | Keep values for later scripts of the session. `load` gives an `Option<std.json.Value>` |
| `json(text)?` | Reads JSON |
| `pick(value, "items.0.name")` | What is at a place in a `std.json.Value`, or `Null` |
| `call("name", arguments)?` | Calls a tool whose name is only known now. Takes and gives a `std.json.Value` |
| `api(names: ["github"])`, `api(query: "close an issue", space: "github")` | The signatures of tools as text, by the name of a tool or namespace, or by what they do |
| `all_tools()`, `search_tools("words", "github", 5)` | Lists of `name` and `description` |
| `describe_tool("name")`, `describe_namespace("github")` | One tool, or one server with its instructions. `.None` if there is none |

A script cannot reach files, commands, the network, the clock or the environment by itself. The compiler refuses one
that tries, and it runs without an environment and with at most 256 MB of memory. Tools have the same rights as when the model calls them
directly.

## Models

Scripts can ask models that do not chat: decision models, which answer questions about a state with probabilities, and
image models. They need the key of their provider, as chat models do.

| Function | What it does |
|---|---|
| `models.of_type("classifier")?`, `models.of_type("image", "openrouter")?` | The models of a type, `chat`, `image` or `classifier`, and maybe of one provider |
| `models.available("classifier")?` | Only those whose provider has a key |
| `models.find("classifier", "typesafe", "jev-latest")?` | One model, or `Null` |
| `models.classify("typesafe", "jev-latest", context)?` | Answers the questions in `context` |
| `models.generate_images("openrouter", id, context, "16:9", "2K")?` | Makes images. The aspect ratio and the size can be left out |

```blood
let context = json(r#"
{
  "state": {"message": "My order never came"},
  "questions": {
    "topic": {"type": "choice", "instructions": "What is it about?", "criteria": {"order": "An order", "other": "Anything else"}},
    "anger": {"type": "score", "instructions": "How angry is it?", "criteria": ["Calm", "Annoyed", "Furious"]},
    "reply": {"type": "bool", "instructions": "Does it need a reply?", "criteria": {"true": "Someone has to answer", "false": "Nobody has to"}}
  }
}
"#)?
let result = models.classify("typesafe", "jev-latest", context)?
text(pick(result, "answers.topic.choice"))
text(pick(result, "answers.reply.probability"))
```

`state` is any object, and `images` beside it can be a list of what `tools.read_image` gives. A choice is answered with
`choice`, `probabilities` and `confidence`, a score with `score`, which can lie between two levels, and `confidence`, and
a question for yes or no with `probability`. For images, `context` is `{"input": [{"type": "text", "text": "A cat"}]}`,
and an image in the list is something to start from. The result has the images in `output`; show one with
`image(pick(result, "output.0"))?`.

A mistake in a call fails. A provider that fails does not: `stopReason` is then `error`, and `errorMessage` says why.
Up to 4 such calls run at the same time. What they cost is part of the cost of the session. Models of your own go into
`models.json` with `"type": "classifier"` or `"type": "image"`, as in Pi.

## Options and limits

The first line may be a comment with options:

```blood
// @options: {"max_output_tokens": 20000, "timeout_ms": 60000}
```

- `max_output_tokens`: longer output loses its middle and is saved to a file, whose name the model gets. The default is 10000.
- `timeout_ms`: how long the script may take, compiling included. There is no limit by default.

`store` takes values of up to 262144 characters as JSON, and 1048576 in total. A script that shows more than 16777216
characters fails. When a script fails, the model gets what it had shown, the reason, and the calls it had made, which are
not undone. Values that it stored are dropped.
