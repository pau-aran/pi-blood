import json, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
calls = {"n": 0}
def chunk(delta, finish=None, usage=None):
    d = {"id": "c1", "object": "chat.completion.chunk", "model": "demo", "choices": [{"index": 0, "delta": delta, "finish_reason": finish}]}
    if usage: d["usage"] = usage
    return "data: " + json.dumps(d) + "\n\n"
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_POST(self):
        n = int(self.headers.get("content-length", 0)); body = json.loads(self.rfile.read(n) or b"{}")
        has_tool = any(m.get("role") == "tool" for m in body.get("messages", []))
        self.send_response(200); self.send_header("content-type", "text/event-stream"); self.end_headers()
        out = []
        usage = {"prompt_tokens": 14200, "completion_tokens": 206, "total_tokens": 14406}
        if not has_tool:
            out.append(chunk({"role": "assistant", "content": "I'll look at the parser and run its tests.\n"}))
            out.append(chunk({"tool_calls": [{"index": 0, "id": "call_1", "type": "function", "function": {"name": "read", "arguments": json.dumps({"path": "src/parser.py"})}}]}))
            out.append(chunk({"tool_calls": [{"index": 1, "id": "call_2", "type": "function", "function": {"name": "bash", "arguments": json.dumps({"command": "python3 -m unittest -q 2>&1 | tail -4"})}}]}))
            out.append(chunk({"tool_calls": [{"index": 2, "id": "call_3", "type": "function", "function": {"name": "edit", "arguments": json.dumps({"path": "src/missing.py", "oldText": "a", "newText": "b"})}}]}))
            out.append(chunk({}, "tool_calls", usage))
        else:
            text = "## What I found\n\nThe parser drops the **last token** when the input has no trailing newline.\n\n- `tokenize` stops one character early\n- the test for it was never run\n\n```python\ndef tokenize(text):\n    return text.split()  # keeps the last token\n```\n\nSee [the notes](https://example.com/notes) for the history.\n"
            for i in range(0, len(text), 40): out.append(chunk({"content": text[i:i+40]}))
            out.append(chunk({}, "stop", usage))
        out.append("data: [DONE]\n\n")
        for o in out:
            self.wfile.write(o.encode()); self.wfile.flush(); time.sleep(0.02)
ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), H).serve_forever()
