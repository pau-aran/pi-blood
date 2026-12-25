# pi-blood

Read `PLAN.md` for scope and the current milestone. Stay inside it.

- Run `blood guide` for syntax and `blood guide std` for signatures before writing Blood.
- Code goes in `packages/<name>/src`, tests in `packages/<name>/test`. Dependencies point `coding-agent` -> `agent` -> `ai`, `coding-agent` -> `tui` and `coding-agent` -> `mcp` only.
- Inner loop: `blood test`, from the repository root. Before committing: `blood check && blood lint`.
- Implement from Pi's docs and behaviour. Do not paste its source, prompts or artwork.
- Tests never use the network or an API key.
- Commit as `pau-aran <pauaran@proton.me>`. One work unit per commit, short imperative subject.
