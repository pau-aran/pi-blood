# pi-blood

A terminal coding agent written in [Blood](https://github.com/anomalyco/blood).

It is an independent, unofficial implementation modelled on the documented behaviour of
[Pi](https://github.com/earendil-works/pi) (MIT, Copyright (c) 2026 Earendil Inc.).
The code, prompts and themes here are its own.

Status: interactive, print and RPC modes work in offline tests, but not yet tried with a live model.
It runs on Linux; Windows is not supported.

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

Each provider has its own key. Models are named `<provider>/<id>`, and `--list-models` shows those that the keys give access to.
The first provider in this table with a key is the one to start with. Without any key the interactive mode opens all the same, and `/login` saves one.

| Provider | Key |
|---|---|
| `amazon-bedrock` | `AWS_BEARER_TOKEN_BEDROCK`, or AWS credentials |
| `ant-ling` | `ANT_LING_API_KEY` |
| `anthropic` | `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN` or `ANTHROPIC_OAUTH_TOKEN`, or a sign-in |
| `openai` | `OPENAI_API_KEY` |
| `azure` | `AZURE_OPENAI_API_KEY` |
| `nvidia` | `NVIDIA_API_KEY` |
| `deepseek` | `DEEPSEEK_API_KEY` |
| `google` | `GEMINI_API_KEY` |
| `google-vertex` | `GOOGLE_CLOUD_API_KEY`, or Google Cloud credentials |
| `openrouter` | `OPENROUTER_API_KEY` |
| `vercel-ai-gateway` | `AI_GATEWAY_API_KEY` |
| `xai` | `XAI_API_KEY` |
| `groq` | `GROQ_API_KEY` |
| `cerebras` | `CEREBRAS_API_KEY` |
| `zai` | `ZAI_API_KEY` |
| `zai-coding-cn` | `ZAI_CODING_CN_API_KEY` |
| `mistral` | `MISTRAL_API_KEY` |
| `minimax` | `MINIMAX_API_KEY` |
| `minimax-cn` | `MINIMAX_CN_API_KEY` |
| `moonshotai` | `MOONSHOT_API_KEY` |
| `moonshotai-cn` | `MOONSHOT_API_KEY` |
| `huggingface` | `HF_TOKEN` |
| `fireworks` | `FIREWORKS_API_KEY` |
| `together` | `TOGETHER_API_KEY` |
| `baseten` | `BASETEN_API_KEY` |
| `opencode` | `OPENCODE_API_KEY` |
| `opencode-go` | `OPENCODE_API_KEY` |
| `kimi-coding` | `KIMI_API_KEY` |
| `meta` | `META_API_KEY` |
| `cloudflare-workers-ai` | `CLOUDFLARE_API_KEY` |
| `cloudflare-ai-gateway` | `CLOUDFLARE_API_KEY` |
| `qwen-token-plan` | `QWEN_TOKEN_PLAN_TEAM_API_KEY` or `QWEN_TOKEN_PLAN_API_KEY` |
| `qwen-token-plan-cn` | `QWEN_TOKEN_PLAN_TEAM_CN_API_KEY` or `QWEN_TOKEN_PLAN_CN_API_KEY` |
| `qwen-token-plan-individual` | `QWEN_TOKEN_PLAN_INDIVIDUAL_API_KEY` or `QWEN_TOKEN_PLAN_API_KEY` |
| `qwen-token-plan-individual-cn` | `QWEN_TOKEN_PLAN_INDIVIDUAL_CN_API_KEY` or `QWEN_TOKEN_PLAN_CN_API_KEY` |
| `xiaomi` | `XIAOMI_API_KEY` |
| `xiaomi-token-plan-cn` | `XIAOMI_TOKEN_PLAN_CN_API_KEY` |
| `xiaomi-token-plan-ams` | `XIAOMI_TOKEN_PLAN_AMS_API_KEY` |
| `xiaomi-token-plan-sgp` | `XIAOMI_TOKEN_PLAN_SGP_API_KEY` |
| `typesafe` | `TYPESAFE_API_KEY`, for [decisions in scripts](docs/codemode.md#models) only |

A provider also takes ids that are not in the list, as in `openrouter/<vendor>/<model>`; they are taken to be like its usual model.
With a key for OpenRouter the list is what that key may use, asked for when a session starts, with `/model` and after `/login`.
[`models.json`](#models-and-keys) can say more about them. The Cloudflare providers also need `CLOUDFLARE_ACCOUNT_ID`, and the gateway
`CLOUDFLARE_GATEWAY_ID`.

Azure also needs `AZURE_OPENAI_BASE_URL`, such as `https://<resource>.openai.azure.com`, or
`AZURE_OPENAI_RESOURCE_NAME`. `AZURE_OPENAI_DEPLOYMENT_NAME_MAP=<id>=<deployment>,...` is for deployments that
are not named after their model, and `AZURE_OPENAI_API_VERSION` replaces the API version `v1`.

Without a key, `google-vertex` uses what `gcloud auth application-default login` saved, or the file that
`GOOGLE_APPLICATION_CREDENTIALS` names, and needs `GOOGLE_CLOUD_PROJECT` and `GOOGLE_CLOUD_LOCATION`. The file can also be of a
service account, of workload identity federation (with a token from a file, an address or AWS), or of a service account to
act as. On a machine of Google's, `GCE_METADATA_HOST=metadata.google.internal` takes the machine's own account.

Without a token, `amazon-bedrock` signs with the profile that `AWS_PROFILE` names, the access keys of the environment, the default
profile, or the credentials of an EKS or ECS role. A profile can have access keys, a role to assume, a web identity, a
`credential_process`, or a sign-in of `aws sso login`, which is renewed when it can be. On a machine of EC2,
`AWS_EC2_METADATA_SERVICE_ENDPOINT=http://169.254.169.254` takes the machine's own role, and so does a profile with
`credential_source = Ec2InstanceMetadata`. The region is `AWS_REGION`, then `AWS_DEFAULT_REGION`, then the profile's, then `us-east-1`.
`AWS_BEDROCK_FORCE_CACHE=1` caches the prompt of a model that is not recognised as Claude, and `AWS_BEDROCK_SKIP_AUTH=1` is for a
proxy that signs by itself.

Without a key, `anthropic` exchanges the token of a workload for one of Anthropic's if `ANTHROPIC_FEDERATION_RULE_ID`,
`ANTHROPIC_ORGANIZATION_ID` and `ANTHROPIC_IDENTITY_TOKEN_FILE` are set; `ANTHROPIC_SERVICE_ACCOUNT_ID` and `ANTHROPIC_WORKSPACE_ID`
are optional.

What a cloud lends is used until five minutes before it ends, and then asked for again.

Keys can also be in a file, and other models added: see [Models and keys](#models-and-keys).

Blood's TLS is unaudited, so use a separate key with a low spending limit.

The model can use `read`, `bash`, `edit` and `write` in the current directory, without asking first.
The output of a command shows while it runs; what is too long for the model is kept in a temporary file.
`read` also shows PNG, JPEG, GIF, WebP and BMP images to models that see them. Images over 2000 by 2000 pixels or 4.5 MiB
are made smaller first, or to what `inputLimits.images.resize` in `models.json` says for the model, and photos are turned the
right way up for that, unless `images.autoResize` is false; `images.blockImages` keeps all images from the models.
A path that names nothing is also tried with the look-alike spaces, apostrophes and accents that file names may have;
only `write` takes it literally.
`grep`, `find` and `ls` are off until a tool option or `defaultTools` in `settings.json` turns them on; they skip what `.gitignore` names.

In a terminal, `pi_blood` opens the interactive view and asks the prompt, if there is one, at once.

| Key | Action |
|---|---|
| Enter | Send the prompt. While a turn runs, the model gets it before its next reply |
| Alt-Enter | The same, but while a turn runs the prompt waits until the model has finished |
| Alt-Up | Put prompts that are still waiting back in the editor; cancelling does that too |
| Shift-Enter, Ctrl-J | New line |
| Up, Down | Move, and past the first or last line go through the prompts sent before |
| Tab | Complete the command or path before the cursor |
| Escape | Cancel the turn and kill the running command; twice in an empty editor opens `/tree`, or what `doubleEscapeAction` says |
| Ctrl-C | Clear the editor; twice within half a second exits |
| Ctrl-D | Exit when the editor is empty |
| Ctrl-X | Copy the last reply |
| Ctrl-L | Choose a model; Ctrl-P and Ctrl-Shift-P go to the next and the previous one |
| Shift-Tab | Next thinking level, which the color of the editor's border shows |
| Ctrl-O | Show tool output in full, or cut to its last lines |
| Ctrl-T | Show or hide thinking, also in later sessions (`hideThinkingBlock` in the settings) |
| Ctrl-G | Edit the prompt, or what a dialog asks for in several lines, in the `externalEditor` of the settings, `$VISUAL`, `$EDITOR` or `nano` |
| Ctrl-V | Paste copied files (macOS), an image or text. An image becomes the path of a new file, which the model can `read`; Linux needs `wl-paste`, `xclip` or `xsel` |
| Ctrl-Z | Suspend; `fg` in the shell goes on. The turn stops meanwhile, but not the commands it runs |
| Page Up, Page Down, mouse wheel | Scroll; Ctrl-Home and Ctrl-End go to the ends, Ctrl-Up and Ctrl-Down to a prompt or an answer. Alt makes the wheel five times as fast |

The view stays where it was scrolled to while the conversation goes on; a click on the line at its foot goes back to the
end. A scrollbar shows while the view moves and under the pointer, and can be dragged; `fullscreenScrollbar` (`"auto"`,
`"always"`, `"hidden"`) changes that, and `fullscreenWheelScrollLines` how many rows a step of the wheel moves.

Ctrl-Shift-F searches the conversation, whatever the capitals: Enter and Shift-Enter go to the next and the previous match,
Escape closes the search. The mouse selects text, also in the editor and below it, a double click words and a triple click rows, and what is selected is
copied. With `fullscreenCopyOnSelect` `false` Ctrl-X copies it instead. A click opens a link.

With `"notices": {"cacheMisses": true}` the conversation says when much of a prompt that the cache should have is billed
again, with `"cacheWarming": true` what it costs to keep prompts there, with `"compactionCosts": true` what the summaries
of compactions and branches cost, and with `"reasoningDrops": true` when Anthropic or OpenAI leaves out thinking of earlier
replies. `/session` adds up what was billed again.

Below the editor are the directory, the git branch and the session's name, then the tokens sent (`↑`), received (`↓`),
read from the cache (`R`) and written to it (`W`), the share of the last request that the cache had (`CH`), the cost, with `(sub)` if a subscription pays, and
how full the context is: a warning color above 70%, an error color above 90%, and `?` after a compaction until the next
reply. On the right are the model and its thinking level, and its provider if there are models of several.

Images in tool results are shown in Kitty, Ghostty, iTerm2 and WezTerm, and elsewhere as a line of text.
`terminal.images` (`"kitty"`, `"iterm2"`, `false`) or `PI_IMAGE_PROTOCOL` decides where that is not found out, and
`terminal.showImages` and `terminal.imageWidthCells` say whether and how wide.

Where the terminal is known to open links (OSC 8), a click on a link, or on the path of a tool, opens it, and the
address is not written out unless `markdown.showLinkUrls` is on. `markdown.codeBlockIndent` is what the
lines of code blocks start with, two spaces if not set. `terminal.hyperlinks` (`true`, `false`, `"auto"`) goes
before `PI_HYPERLINKS` (`1`, `0`, `auto`), and that before what is found out. `terminal.trueColor` and `PI_TRUE_COLOR` do
the same for 24-bit colors; without them the view uses 256.

A paste of more than 10 lines or 1000 characters shows as a marker such as `[paste #1 +50 lines]`; the prompt gets
the whole text.

The keys, their action names and `keybindings.json` in the agent directory follow
[Pi's keybindings](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/keybindings.md),
with the editor's word, delete, yank and undo keys. A value replaces the default, and an empty list turns
the action off. Mistakes in the file are reported at startup and by `/reload`.

Typing `/` lists the commands, and `@` searches the files of the directory, without those that `.gitignore`
names. Up, Down and Tab or Enter choose, and Escape closes the list. Enter also sends a command that it completes,
and the arguments of `/model` and `/thinking` are completed too. The `@` goes when a file is chosen, and a path with
spaces gets quotes. What starts with `/` but is no command is sent as a prompt,
and so is a command with an argument that it does not take. `autocompleteMaxVisible` in the settings is
its height, from 3 to 20.

A line that starts with `/` is a command:

| Command | Action |
|---|---|
| `/model [provider/model]` | Switch to a model, or choose from those that have a key. Tab goes between all of them and the scoped ones |
| `/login [provider]` | Sign in with an account or save an API key; what is typed is saved in `auth.json` |
| `/logout [provider]` | Remove what `/login` saved |
| `/thinking [level]` | Set how much the model thinks, or choose from the levels it has |
| `/new` | Start a new session, cancelling the turn |
| `/resume` | Continue another session. Tab switches between those of this directory and all; typing searches what was said, with `"phrases"` and `re:patterns`. Ctrl+S orders, Ctrl+N shows only named ones, Ctrl+R renames and Ctrl+D deletes, with the `trash` command if there is one |
| `/tree` | Go back to an earlier point of the session, on any of its branches. Typing searches the entries, the keys on top fold branches, filter the entries, copy one and label it |
| `/fork` | Start a new session from an earlier prompt |
| `/scoped-models` | Choose and order the models that Ctrl-P goes through, at once for this session; Ctrl-S saves them as `enabledModels` |
| `/settings` | Change settings in the settings file of the agent directory. Enter goes through the values, and typing searches |
| `/name [name]` | Name the session, or show its name |
| `/session` | Show the session's file, id, messages, tokens and cost, and whether its prompt is kept in the provider's cache |
| `/clone` | Go on in a copy of the session |
| `/compact [instructions]` | Replace older messages with a summary, cancelling the turn |
| `/import <path>` | Copy a session file to where sessions are kept and continue it |
| `/export [path]` | Write the session as HTML, or as JSONL when the path ends in `.jsonl` |
| `/copy` | Copy the last reply |
| `/reload` | Read settings, `keybindings.json`, `models.json`, themes, skills, prompt templates, context files and MCP servers again |
| `/llama` | Load, unload and download the models of a [llama.cpp router](#llamacpp) |
| `/mcp [server]` | Show the MCP servers and change how they are used |
| `/trust` | Show what is decided about the project, and trust it, the folder above or neither from the next run on |
| `/hotkeys` | Show the keyboard shortcuts |
| `/quit` | Exit |
| `/skill:name [text]`, `/template [text]` | Send the skill's or the prompt template's text |

In a list, typing narrows it down, Enter chooses and Escape closes it. In the lists of models and thinking levels
Ctrl-S also makes the choice the default of new sessions. In the list of sessions Ctrl-R renames, Ctrl-D twice deletes,
Ctrl-S sorts by name, Ctrl-N leaves out sessions without one and Ctrl-P shows the files.
In the tree, choosing a prompt puts it back in the editor and choosing anything else goes on from there; leaving
messages behind asks whether to summarize them. Shift-L labels an entry, Ctrl-O changes what is shown, Ctrl-Left and
Ctrl-Right fold and unfold a branch or jump between branches, and Ctrl-X copies the entry.

During a turn the other commands run at once as well: a model, a thinking level or a setting counts from the next
request on, and going to another session or point of the tree aborts the turn once it is chosen. A line that starts with `!` is a shell command, whose output the
model gets to see; with `!!` it does not. It runs at once, also beside a turn, whose end it then waits for to
join the conversation. Copying uses `pbcopy`, `wl-copy`, `xclip` or `xsel`. Over SSH,
with `PI_CLIPBOARD_OSC52=1` and where those are missing, it also asks the terminal, by OSC 52.

The view is laid out as Pi's is. A header stays above the conversation: Pi's mark in three reds, the
version and the first keys, then the context files, skills and prompt templates that were loaded, by name.
The key for full tool output, ctrl+o, also opens the header: every key, one to a line, and each file with its
full path below where it comes from. Skills, templates and themes that were left out, or look wrong, are listed
below with the reason. `quietStartup` set to `true` hides all but those, and `"header"` keeps the mark and the
keys without the lists. A settings or key file that cannot be read, a theme that does not exist and a project
that is not trusted are told of in the conversation. Prompts and tool results sit on tinted panels. A command is
shown as `$ command` with how long it took; a file that was read shows only its path until full output is
on, and an edit shows its diff. Replies, prompts and thoughts are laid out as Markdown,
with framed tables, and a code block keeps its fences and is colored by the rules of the language it names; a language
without rules has one color. A code block in the language `mermaid` is drawn as a diagram if it is a flowchart, a
sequence, state, class or entity diagram, a pie, a mindmap, a timeline or a Git graph and fits the width; else its
source stays, with the reason below. `markdown.mermaid` is `"streaming"` (the default), `"final"` for drawing it only once the
reply is complete, or `"off"`. Formulas in LaTeX between `$`, `$$`, `\(` and `\)` or `\[` and `\]` are shown as Unicode text, on
lines of their own also with stacked fractions and limits; one that is not known or too wide stays as written. The editor is
between two rules in the color of the thinking level. It breaks long lines between words and takes up to three tenths
of the screen; the rules then say how many rows are above and below. A click puts the cursor in the text. A backslash
before Enter also makes a new line, for terminals that do not tell Shift-Enter from Enter. `editorPaddingX` (0 to 3)
is the margin beside the text, `outputPad` (0 or 1) the one beside messages and tool output, and `showHardwareCursor` or `PI_HARDWARE_CURSOR=1` shows the terminal's own cursor in
place of a block. While the model works, waits to retry or compacts, a sign
turns on the upper rule beside what goes on.

With `tuiMode` set to `regular`, or `--tui-mode regular`, the view stays on the terminal's main screen: it takes only the
rows it needs, and what no longer fits goes into the terminal's own history, so that its scrolling, search and
selection work. It begins below what the terminal shows already. The history is written again when the terminal changes its size, or
something in it changes, as with the key for full tool output, or after Ctrl-Z. `terminal.clearOnShrink`, or
`PI_CLEAR_ON_SHRINK=1`, does so too whenever the view gets shorter. The usual full screen writes the conversation to the
main screen when it ends, unless `fullscreenExitOutput` is `"resume-hint"`. Both end with the command that goes on
with the session.

The view uses the terminal's own colors, and mixes panels and faint text from them where the terminal tells
what they are. The built-in `dark` and `light` themes take their greys, red accent
and other inks from Blood's `ui.tokens`.
`--use-theme` or the `theme` setting picks `dark`, `light` or a theme of yours; `light/dark` follows the terminal's background. Themes are files in
[Pi's format](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/themes.md), read
from `themes/` in the agent directory, `.pi/themes/` in a trusted project and the `themes` setting. One
that cannot be used is reported at startup and by `/reload`. Saving the file of the theme in use changes the view at once.

With `-p`, the last reply goes to stdout once every prompt has been answered. If it failed, the reason goes to stderr
instead and the exit status is 1; it is 0 only when that reply is complete. Of tools, retries and compaction nothing is said. Ctrl-C, SIGTERM and SIGHUP
abort the turn, kill the running command and exit with 130, 143 or 129, which for Ctrl-C is what a shell makes of the signal; a second one does not wait for the turn to end. Piped stdin,
without the space around it, goes right in front of the first prompt; without any prompt nothing happens.

When the model asks for several tools at once, they run at the same time. Only `edit` and `write` calls for the same
file, and calls to the same MCP server, wait for each other. The model gets the results in the order it asked.

Several prompts run one after the other. `@path` puts a text file or an image in front of the first one, and `--` ends the options:

```sh
./pi_blood -p @notes.txt "Summarize this" "Now list the open questions"
```

With `--mode json`, the session header and then every event come out as JSON lines on stdout, for the same prompts. The exit status is 0 even if a reply failed: the events say so. It is 1 if there is no key to ask a model with.

With `--mode rpc`, another program drives it: commands go in as JSON lines on stdin, and responses
and events come out as JSON lines on stdout, in the format of
[Pi's RPC mode](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/rpc.md).

```sh
(echo '{"type":"prompt","message":"Hello"}'; sleep 20) | ./pi_blood --mode rpc --no-session
```

It serves these commands of [Pi's list](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/rpc-commands.md),
and answers any other with an error:

- `prompt`, `steer`, `follow_up`, `abort`, `clear_queue`, `set_steering_mode`, `set_follow_up_mode`
- `compact`, `set_auto_compaction`, `set_auto_retry`, `abort_retry`
- `set_model`, `cycle_model`, `get_available_models`
- `set_thinking_level`, `cycle_thinking_level`, `get_available_thinking_levels`
- `get_state`, `get_messages`, `get_last_assistant_text`, `get_session_stats`
- `new_session`, `switch_session`, `fork`, `clone`, `set_session_name`
- `get_fork_messages`, `get_entries`, `get_tree`, `export_html`
- `get_commands`, for `/llama` and `/mcp`, the prompt templates and the skills
- `extension_ui_response`, for what `/mcp` asks
- `bash`, `abort_bash`

After an `abort`, queued messages stay queued until the next `prompt`; `clear_queue` removes them. Messages can have
`images`. A new model or thinking level goes for the next request, also during a run; `compact` ends the run first. The
queue modes and the two `set_auto` commands are kept in `settings.json`, as in Pi. Up to eight `bash` commands run
beside each other, and `abort_bash` ends them all. Queries are answered at once, also during a run. Closing stdin, or SIGTERM,
cancels what is running, kills its processes and exits; a second signal only kills the processes and exits. Once stdin is
closed only answers are written, and no more events. Without a key for any model it starts with one named `unknown`, and a
`prompt` fails.

A prompt that starts with `/name` is replaced by the prompt template `name.md` from `.pi/prompts` in a trusted
project or `prompts` in the agent directory, with its arguments filled in. The `prompts` setting lists more files
and directories. `SYSTEM.md` in the same two
directories replaces the default system prompt, and `APPEND_SYSTEM.md` adds to it.

`AGENTS.md` files and skills are read from the places Pi reads them, and a prompt that starts with
`/skill:name` loads that skill unless `enableSkillCommands` is false. Pi Blood reads `settings.json`
from the agent directory, then `.pi/settings.json` in trusted projects. Nested settings merge;
skill paths are combined and resolved relative to their settings file. Model defaults, compaction,
session storage, shell path and command prefix take effect at startup, and with `/reload` all but the model does.
Invalid JSON is reported.

Project trust uses the nearest saved directory decision in the agent directory's `trust.json`, then
`defaultProjectTrust` (`ask`, `always` or `never`). `ask` asks at the start of interactive mode, where an answer can
also be for that run only, and skips protected resources elsewhere. A project without anything to protect is
trusted, also with what it gets later: `/reload` then saves the decision. Use `/trust` to save a decision for future
runs. Context files and the initial `sessionDir` lookup do not require trust. Trust does not sandbox tools.

A request that fails for a reason that may pass, such as an overloaded provider, is sent again up to three
times, after two, four and eight seconds. The `retry` settings change that, and with `retry.provider.maxRetries`
the request itself is opened again first, as soon as the provider's `retry-after` allows. A reply that failed stays
in the session, but the model does not see it.

Anthropic forgets a cached prompt after five minutes. As in Pi, the last request is sent again for a single token shortly before
that, for up to an hour in a run and half an hour after it, when it is likely to save at least 5 cents. `"cacheWarming"` in the
agent directory's settings can be `"idle"`, the default, `"streaming"` for only while a run goes on, or `"off"`;
`notices.cacheWarming` shows what it costs, and `promptCache` in `models.json` says how long another provider keeps prompts.

When the context is nearly full, a summary replaces its older messages. That also happens, once, when the
provider finds a request too long or cuts the reply short, and the model is then asked again.

## MCP servers

`pi_blood` reads the same `mcp.json` as Pi: `~/.pi/agent/mcp.json`, and `.pi/mcp.json` of a trusted
project. [Pi's page](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/mcp.md)
describes the file.

```sh
./pi_blood mcp add files -- npx -y @modelcontextprotocol/server-filesystem .
./pi_blood mcp add docs --url https://example.com/mcp --bearer-token-env-var DOCS_TOKEN
./pi_blood mcp list
./pi_blood mcp remove docs
./pi_blood mcp login sentry
./pi_blood mcp logout sentry
```

`add` and `remove` take `-l` for the project's file. `list` connects to every enabled server and exits
with 1 if one does not work or an entry is invalid; `--json` is for programs.

The model sees tools with `"exposure": "direct"` at once. The tools of other servers are for `codemode`, a tool that runs
scripts the model writes; a server that needs it turns it on. Pi's scripts are JavaScript and ours are Blood, so this needs the
`blood` toolchain, and without it the model finds those tools with `tool_search`. [docs/codemode.md](docs/codemode.md)
describes the scripts and the `codemode` settings. `--exclude-tools` and entries of `--tools` that start with `mcp__` choose among
MCP tools too. A `--tools` list without such entries has to name `codemode` or `tool_search` for the model to reach them. What a server logs goes to
`~/.pi/agent/mcp.log`. A session that goes on in another directory gets the servers of that project in place of the
earlier ones.

`/mcp` lists the servers of a session, those that need you first; choose one to see its tools, reconnect it, sign in or
out, change its exposure, or enable and disable it, and go back with Escape. The list shows servers as they connect, and what is
wrong in the files. `/mcp login`, `/mcp logout` and
`/mcp reconnect` need no name when only one server can be meant. The choices can be typed too, such as
`/mcp expose docs direct` or `/mcp disable docs --project`. A change is saved in the file that defines the server.
With `--project` it goes to the project's `.pi/mcp.json`, and later choices for that server too.
`login`, `logout` and `reconnect` need no name if it is clear which server is meant, and ask otherwise.
`pi_blood -p /mcp` prints the list. In RPC mode the answer to a prompt with `/mcp` is a `notify` of `extension_ui_request`, and
what it asks a `select` or an `input`, as in Pi; what is wrong with the servers comes as a `notify` once all have been tried. With `--mode json` it goes to stderr.

A server over HTTP that wants a sign-in needs nothing in `mcp.json`. `login` opens its page in the browser and
waits for the answer on this machine; if the browser runs elsewhere, paste the address it ends at. Tokens are
kept in `~/.pi/agent/mcp-auth.json`, in Pi's format, and renewed when needed. pi_blood always registers itself
with the server, or uses `oauth.clientId`: it has no Client ID Metadata Document, so
`"clientRegistration": "cimd"` is refused. With `"auth": { "provider": "..." }` a server gets the key of a
model provider instead.

## Packages

A package brings extensions, skills, prompt templates and themes from a git repository or a local directory:

```sh
./pi_blood install git:github.com/user/repo@v1     # a tag, branch or commit; without one the newest commit
./pi_blood install https://github.com/user/repo
./pi_blood install ./local/path
./pi_blood list
./pi_blood update --extensions                     # or: update <source>
./pi_blood remove git:github.com/user/repo
./pi_blood config                                  # choose single resources in the terminal
```

`-l` changes the project's `.pi/settings.json` instead of the user's. Commands, the setting `packages` with its
filters, and the directories are those of
[Pi's page](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/packages.md), so the two
programs see each other's packages. A package that is in the settings but not on the disk is fetched at the start,
unless `PI_OFFLINE` is `1`.

A package says what it contains in `pi.json`, or in the key `pi` of `package.json` if it is made for Pi:

```json
{ "extensions": ["./extensions"], "skills": ["./skills"], "prompts": ["./prompts/*.md"], "themes": ["./themes"] }
```

Without either, its directories `extensions/`, `skills/`, `prompts/` and `themes/` are searched. An extension is a
Blood package, a directory with `package.blood`.

What is different from Pi:

- **No npm.** Blood has no registry, and pi_blood does not run npm. An `npm:` source cannot be installed or updated,
  but what Pi has installed from npm is found.
- **Extensions in TypeScript or JavaScript are not loaded.** They are named in a warning at the start. The skills,
  prompt templates and themes of the same package work.
- `update` never updates pi_blood itself or its list of models.

## Extensions

An extension is a Blood program that adds tools, commands, keys, flags, providers, virtual models and MCP servers, reacts to what happens in a
session, and talks to the user. It is what an extension in TypeScript is to Pi, with the same events and functions:

```sh
mkdir -p ~/.pi/agent/extensions
cp examples/extensions/hello.blood ~/.pi/agent/extensions/
./pi_blood                       # or, for one run: ./pi_blood -e examples/extensions/hello.blood
```

The first start builds it, which needs the [`blood` toolchain](https://github.com/anomalyco/blood) on `PATH`; without extensions the toolchain
is not needed. An extension runs with your rights and can do what you can, so read one before you use it.
`/reload` builds and starts extensions again, and `--no-extensions` leaves them out, with the parts of pi_blood that `pi_blood config` lists beside
them: MCP, `codemode`, `tool_search` and llama.cpp. They work in interactive, print, JSON and RPC mode.

[packages/extension/README.md](packages/extension/README.md) describes the API, where extensions are looked for, the protocol, and what is
different from Pi. [examples/extensions](examples/extensions) has a tool, commands, hooks, a provider, a virtual model, widgets, dialogs and drawings.

## Options

| Option | Meaning |
|---|---|
| `-p`, `--print` | Run the prompt and exit; implied when stdin or stdout is redirected |
| `--mode <mode>` | `text`, the default; `json`: write events as JSON lines; `rpc`: serve JSON commands on stdin; a prompt on the command line is passed over |
| `--model <id>` | `<provider>/<id>`, an id, or part of one; defaults to the resumed model, then settings, then the usual model of the first provider with a key |
| `-c`, `--continue` | Continue the newest session of the current directory |
| `-r`, `--resume` | Choose the session to continue from all saved ones, also before `-p`, `--mode json` and `--mode rpc`; the list is then on stderr |
| `--session <path or id>` | Continue a session in the directory it belongs to. The start of an id is enough |
| `--session-id <id>` | Continue the session of the current directory with this id, or start it |
| `--fork <path or id>` | Copy a session into a new one in the current directory; `--session-id` can choose its id |
| `--session-dir <dir>` | Keep and look for sessions here. Overrides `PI_CODING_AGENT_SESSION_DIR`, then `sessionDir`; relative paths start in the working directory |
| `-n`, `--name <name>` | Name the session |
| `--agent-dir <dir>` | Keep settings, keys and resources here instead of in `~/.pi/agent`, also for `auth` and `mcp`. Overrides `PI_CODING_AGENT_DIR` |
| `--no-session` | Do not save the session |
| `--export <file> [output]` | Write a session file as one HTML page and exit; the default is `pi-session-<file>.html` |
| `-t`, `--tools <list>` | Only these tools, separated by commas; `*` matches any characters. `+name` and `-name` change the default set instead |
| `-xt`, `--exclude-tools <list>` | Turn these tools off; `*` works here too |
| `-nbt`, `--no-builtin-tools` | Start from no built-in tools; `--tools` can add some |
| `-nt`, `--no-tools` | No tools, except those `--tools` names |
| `--thinking <level>` | Think at `off`, `minimal`, `low`, `medium`, `high`, `xhigh` or `max`, or the closest the model has; `--model name:high` does it too |
| `--use-theme <name>` | Theme of the interactive view for this run, or `light/dark` with the names of two |
| `--theme <path>` | Also load this theme file or directory. Repeatable |
| `--no-themes` | Load only the built-in themes and those of `--theme` |
| `--verbose` | Start with the header open, whatever `quietStartup` says |
| `--tui-mode <mode>` | `fullscreen`, the default, or `regular`; goes before the setting `tuiMode` |
| `--skill <path>` | Also load this skill file or directory. Repeatable |
| `-ns`, `--no-skills` | Load only the skills of `--skill` |
| `--prompt-template <path>` | Also load this template file or directory. Repeatable |
| `-np`, `--no-prompt-templates` | Load only the templates of `--prompt-template` |
| `-nc`, `--no-context-files` | Do not read `AGENTS.md` files |
| `--system-prompt <text or file>` | Replace the default system prompt |
| `--append-system-prompt <text or file>` | Add to the system prompt. Repeatable |
| `--no-mcp` | Do not connect to MCP servers |
| `-a`, `--approve` | Trust the settings, skills, prompts and MCP servers of the project for this run |
| `-na`, `--no-approve` | Skip them for this run. The last of the two counts |
| `--offline` | Set `PI_OFFLINE=1` for the programs that pi_blood starts. pi_blood itself never looks for updates |
| `-h`, `--help` and `-v`, `--version` | Show the help or the version and exit |

A command line that makes no sense ends with status 1. An unknown `--thinking` level only brings a warning.

Sessions are saved in Pi's own format and place, `~/.pi/agent/sessions/`, so Pi can continue them
and the reverse. `PI_CODING_AGENT_DIR` replaces `~/.pi/agent`. Files in Pi's older formats, versions 1
and 2, are rewritten as version 3 when a session continues, but not by `--fork` or `--export`.

In a terminal, `--session` asks before it forks a session of another directory, and what to do when the
session's directory is gone. Elsewhere it refuses.

An exported page has a list of all entries with a search and filters, each tool's result in the box of its call, and
the other branches folded. `/export` gives it the colors of the theme, whose `export.pageBg`, `export.cardBg` and
`export.infoBg` are for the page alone. T folds thinking,
O tool output and H shows messages that extensions hide; a button gives the session back as JSONL. The page holds all of
the session, the system prompt and hidden messages too, so read it before you share it.

Prompts are cached at the provider. `PI_CACHE_RETENTION=long` keeps Anthropic's for an hour instead of five
minutes, at a higher price.

`HTTP_PROXY`, `HTTPS_PROXY` and `NO_PROXY` count, in either case of letters, and `httpProxy` in the settings of the
agent directory stands in for the first two, also for the commands that run. The proxy has to be an `http://` one that allows tunnels (`CONNECT`).

## Models and keys

Choose the model with these flags. A pattern is an id, with or without its provider, or part of an id or name;
`:high` or another thinking level can follow it. If several providers have it, the one with a key is meant.

| Flag | Use |
|---|---|
| `--model <pattern>` | The model to use, such as `sonnet:high` |
| `--provider <name>` | Look for `--model` at this provider only |
| `--thinking <level>` | `off`, `minimal`, `low`, `medium`, `high`, `xhigh` or `max`, or the closest that the model has |
| `--models <patterns>` | Comma-separated patterns, also with `*`, to start with and cycle through |
| `--api-key <key>` | A key for this run only, for the provider of `--model` or `--models` |
| `--list-models [search]` | List the models that have a key |

Without them, a resumed session keeps its model and level, and a new one takes `defaultProvider`, `defaultModel`,
`defaultThinkingLevel`, `modelThinkingLevels` and `enabledModels` from the settings. `thinkingBudgets` sets the tokens for
models that take a number.

`auth.json` in the agent directory, `~/.pi/agent`, holds keys that go before those in the environment:

```json
{ "anthropic": { "type": "api_key", "key": "!pass show anthropic" } }
```

A key is written as itself, as `$NAME` or `${NAME}` for a variable, or as `!command` for what a command prints
within ten seconds; `$$` and `$!` stand for `$` and `!`. The command runs once. An `env` object next to `key` holds
variables that count for this provider only.

The file also holds sign-ins, in Pi's format and with Pi's lock: a sign-in from Pi works here and the other way around.
Tokens are renewed when they are about to expire, and the new ones are written back.

| Command | What it does |
|---|---|
| `pi_blood auth login <provider>` | Signs in with an account in the browser, or asks for a key if the provider has no accounts; `--api-key` always asks for a key, and `--no-browser` signs in with a device code or a code to paste |
| `pi_blood auth logout <provider>` | Removes what is saved |
| `pi_blood auth check --provider <provider>`, or `status` | Prints `ready`, `not_ready` or `invalid` and exits with 0, 1 or 2; takes `--json`, `--credentials`, which prints the key, and `--no-refresh` |
| `pi_blood auth print-api-key --provider <provider>` | Prints the key |
| `pi_blood auth print-bearer-token --provider <provider>` | Prints the token of a sign-in, good for `--min-expiry` (30m) |

The last three take `--model` in place of `--provider`. `ANTHROPIC_AUTH_TOKEN` is sent as a bearer token and goes before
`ANTHROPIC_OAUTH_TOKEN` and `ANTHROPIC_API_KEY`.

A sign-in takes an OAuth client, and Pi's belong to Pi. `openai` and `openrouter` need none. For the others, register your own
with the provider and put it in `settings.json`, or in variables such as `PI_OAUTH_XAI_CLIENT_ID`:

```json
{ "oauth": { "xai": { "clientId": "..." } } }
```

That works for `anthropic`, `openai-codex`, `github-copilot`, `google-ai-ultra`, `kimi-coding`, `meta` and `xai`. There are also
`clientSecret`, `scope`, `authorizeUrl`, `tokenUrl`, `deviceUrl` and `redirectUri`. These count in your own settings only, not
in those of a project. Whether a subscription accepts requests from another client is up to its provider: pi_blood says
who it is and does not pretend to be another program. A sign-in from Pi works without a client until its token expires;
those to `openai`, `openrouter`, `meta` and `github-copilot` can be renewed too.

`models.json` in the same directory adds servers that speak a known API, and changes built-in providers:

```json
{
  "providers": {
    "ollama": {
      "baseUrl": "http://localhost:11434/v1",
      "api": "openai-completions",
      "apiKey": "ollama",
      "models": [{ "id": "qwen2.5-coder:7b", "contextWindow": 32768 }]
    },
    "anthropic": { "baseUrl": "https://proxy.example.com" }
  }
}
```

That model is `ollama/qwen2.5-coder:7b`. The fields are those of
[Pi's reference](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/models-configuration.md), also for the image and decision models
that [scripts](docs/codemode.md#models) call;
left out are `oauth`, the APIs `pi-decision` and `pi-image`, `jpegQuality` and limits such as `maxPerMessage`. As in Pi, one wrong value makes the whole file unused, and a provider with a model that
cannot work, such as one without an `api`, is left out; a warning says why. Keys and headers are written as in `auth.json`, but their commands run for every request.

### llama.cpp

A `llama-server` that is started without a model is a router: it loads models when they are asked for. `/login llama.cpp` asks for
its address, `http://127.0.0.1:9931` if you type none, and for a key if it wants one. `LLAMA_BASE_URL` and `LLAMA_API_KEY` do as well.

Its models are then `llama.cpp/<id>` in `/model`, with where they are from: a preset, the models directory or the cache of Hugging Face.
Those that are loaded or asleep are listed, and the others too if the router loads models by itself. The list is asked for when an interactive or
RPC session starts, with `/model` and by `/llama`, and kept for the other modes and for `PI_OFFLINE`. Scripts can use the models for
[decisions](docs/codemode.md#models).

`/llama` lists all models of the router. Enter loads the selected one, in place of those that are loaded or beside them, or unloads it. Escape
stops a load. The last row searches Hugging Face for a model, by name or as `owner/repository:quant`, and has the router download it. The search
uses your token in `HF_TOKEN` or where Hugging Face's own tools keep it; the router needs one of its own for models that ask for access.

`"extensions": ["-builtin:llama.cpp"]` in the settings turns all of it off, as `--no-extensions` does.

Programs that `pi_blood` starts see `AI_AGENT=pi` and `PI_CODING_AGENT=true`. Commands of the model's `bash` tool also see
`PI_SESSION_ID`, `PI_SESSION_FILE` if the session is saved, `PI_PROVIDER`, `PI_MODEL` and `PI_REASONING_LEVEL`.

## Develop

Needs Clang 16+ and Blood; `workspace.blood` pins the version. Run the commands from the repository
root, where the tests look for their data.

To use the packages in a program of your own, see [the SDK page](docs/sdk.md) and `examples/sdk`.

The drawing of Mermaid diagrams in `packages/tui/src/mermaid` is a port of
[lovely-mermaid](https://github.com/xl0/lovely-mermaid) and has [its license](packages/tui/src/mermaid/LICENSE), Apache 2.0.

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
