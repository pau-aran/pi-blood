# Release film

A 31-second film: a silent-era vampire staircase, the real interface on a haunted monitor, the
measurements in red neon, and a crypt.
Everything is drawn and synthesised by these scripts. The music is the opening of Bach's BWV 565.

Needs Python 3.13, Node with Playwright and its Chromium, `ffmpeg`, and the Liberation Serif font.

```sh
cd tools/film && mkdir -p out/seq out/neon out/terminal
pip install bpy==5.3.1 numpy
npm install --no-save @fontsource/libre-caslon-condensed@6.0.0 @fontsource/jetbrains-mono@6.0.0 @xterm/xterm@5.5.0
python terminal.py ../../pi_blood
node terminal.js
python scenes.py stairs 1600 10 0:120:2 out/seq
python scenes.py study 1600 10 0:120:2 out/seq
python scenes.py crypt 1600 10 0:96:2 out/seq
node neon.js
python music.py
sh cut.sh
```

The three scenes take about three hours on four cores; an interrupted render goes on where it stopped.
For a sharper version, raise the width to 1920 and the samples to 64, on a machine with a GPU
(set `c.device` in `scenes.py`). For 24 drawings a second, leave out the `:2`, and 24 for
the first `-framerate` in `cut.sh`.

`terminal.py` runs the real program in a pseudo-terminal against a scripted model, and records what
it draws. The files, the edit and the test run in it are real.

## Where the numbers come from

Measured on 2026-12-25 with `bench.py`, on four-core x86-64 Linux: `pi_blood` 0.1.0 built with
Blood 0.0.22, against Pi 1.11.0 on Node 22.24.0. Medians of 11 alternating runs.

| | `pi_blood` | Pi |
|---|---|---|
| First full screen | 5.8 ms | 282.3 ms |
| Memory at rest (PSS of the process tree) | 9.3 MB | 104.6 MB |
| On disk | 8.9 MB | 125.1 MB of `node_modules`, without Node |

Pi does more than `pi_blood`, extensions above all. Measure again before changing a number in `neon.html`.

```sh
blood build pi_blood.coding_agent.main -o pi_blood
npm install --prefix /tmp/realpi --ignore-scripts @earendil-works/pi-coding-agent@1.11.0
python3 tools/film/bench.py ./pi_blood /tmp/realpi/node_modules/.bin/pi
```
