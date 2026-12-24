# pi-blood

A terminal coding agent written in [Blood](https://github.com/anomalyco/blood).

It is an independent, unofficial implementation modelled on the documented behaviour of
[Pi](https://github.com/earendil-works/pi) (MIT, Copyright (c) 2026 Earendil Inc.).
The code, prompts and themes here are its own.

Status: scaffold only. See [PLAN.md](PLAN.md).

## Develop

Needs Clang 16+ and Blood; `package.blood` pins the version.

```sh
export PATH="$HOME/.blood/bin:$PATH"
blood test
blood check && blood lint
blood run
```
