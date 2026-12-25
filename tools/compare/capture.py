import os, pty, sys, time, json, select, subprocess, shutil, fcntl, termios, struct, pyte
S = os.path.dirname(os.path.abspath(__file__))
theme, out, COLS, ROWS = sys.argv[1], sys.argv[2], 104, 58
home = os.environ.get("COMPARE_HOME", S + "/home"); proj = home + "/parser"
shutil.rmtree(home, ignore_errors=True)
os.makedirs(home + "/.pi/agent"); os.makedirs(proj + "/src"); os.makedirs(proj + "/.pi/skills/commit", exist_ok=True); open(proj + "/.pi/skills/commit/SKILL.md","w").write("---\nname: commit\ndescription: Write a commit message for the staged change\n---\nWrite it.\n"); os.makedirs(home + "/.pi/agent/prompts", exist_ok=True); open(home + "/.pi/agent/prompts/review.md","w").write("---\ndescription: Review the change\n---\nReview $1\n")
open(proj + "/src/parser.py", "w").write("def tokenize(text):\n    return text[:-1].split()\n")
open(proj + "/test_parser.py", "w").write("import unittest\nfrom src.parser import tokenize\nclass T(unittest.TestCase):\n    def test_last(self):\n        self.assertEqual(tokenize('a b'), ['a', 'b'])\n")
open(proj + "/AGENTS.md", "w").write("# demo\nKeep changes small.\n")
json.dump({"providers": {"demo": {"baseUrl": "http://127.0.0.1:%s/v1" % os.environ.get("PORT", "8765"), "api": "openai-completions", "apiKey": "x", "models": [{"id": "demo-1", "name": "Demo", "contextWindow": 272000, "maxTokens": 8000, "cost": {"input": 3, "output": 15, "cacheRead": 0, "cacheWrite": 0}}]}}}, open(home + "/.pi/agent/models.json", "w"))
json.dump({"theme": theme, "defaultProvider": "demo", "defaultModel": "demo-1"}, open(home + "/.pi/agent/settings.json", "w"))
env = {"HOME": home, "PATH": os.environ["PATH"], "TERM": "xterm-256color", "COLORTERM": "truecolor", "LANG": "C.UTF-8", "NO_PROXY": "127.0.0.1", "no_proxy": "127.0.0.1"}
pid, fd = pty.fork()
if pid == 0:
    os.chdir(proj)
    if os.environ.get("REAL_PI"):
        env["PI_OFFLINE"]="1"; env["PI_SKIP_VERSION_CHECK"]="1"; os.execve("/usr/bin/env", ["env", "node", os.environ["REAL_PI"], "--model", "demo/demo-1", "--no-session", "--approve"], env)
    os.execve(os.environ.get("PI_BLOOD", S + "/pi_blood"), ["pi_blood", "--model", "demo/demo-1", "--no-session", "--approve"], env)
fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", ROWS, COLS, 0, 0))
class Screen(pyte.Screen):
    """pyte ignores CSI S and CSI T, which move the rows of the scroll region; terminals do not. pi_blood
    sends them when the transcript scrolls, so without these a partial update looks garbled or blank."""
    def scroll_up(self, n=1, **_): self.roll(n or 1)
    def scroll_down(self, n=1, **_): self.roll(-(n or 1))
    def roll(self, by):
        top, bottom = self.margins or (0, self.lines - 1)
        old = {y: self.buffer.pop(y, None) for y in range(top, bottom + 1)}
        for y in range(top, bottom + 1):
            if top <= y + by <= bottom:
                if old[y + by] is not None: self.buffer[y] = old[y + by]
            else:
                for x in range(self.columns): self.buffer[y][x] = self.cursor.attrs._replace(data=" ")
pyte.Stream.csi = dict(pyte.Stream.csi, S="scroll_up", T="scroll_down")
pyte.Stream.events = pyte.Stream.events | {"scroll_up", "scroll_down"}
screen = Screen(COLS, ROWS); stream = pyte.ByteStream(screen)
def pump(t):
    end = time.time() + t
    while time.time() < end:
        r, _, _ = select.select([fd], [], [], 0.05)
        if r:
            try: data = os.read(fd, 65536)
            except OSError: return
            # answer terminal queries minimally
            stream.feed(data)
def dump(name):
    rows = []
    for y in range(ROWS):
        line = screen.buffer[y]; rows.append([[line[x].data, line[x].fg, line[x].bg, line[x].bold, line[x].italics, line[x].underscore, line[x].reverse] for x in range(COLS)])
    json.dump({"cols": COLS, "rows": rows, "cursor": [screen.cursor.x, screen.cursor.y]}, open(f"{out}-{name}.json", "w"))
    print(f"--- {name}"); print("\n".join(l.rstrip() for l in screen.display))
pump(2.5); dump("start")
for step in sys.argv[3:]:
    name, keys, wait = step.split("|"); os.write(fd, keys.encode().decode("unicode_escape").encode()); pump(float(wait)); dump(name)
os.kill(pid, 9)
