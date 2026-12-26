# Records what pi_blood sends to a terminal in one turn, with times: terminal.py PI_BLOOD. The program is real, the model a script.
import os,pty,time,json,select,fcntl,termios,struct,shutil,threading,base64,sys,tempfile
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
D=os.path.dirname(os.path.abspath(__file__)); H=tempfile.mkdtemp(dir='/tmp'); P=H+'/parser'; os.makedirs(H+'/.pi/agent'); os.makedirs(P+'/src')
open(P+'/src/parser.py','w').write("def tokenize(text):\n    return text[:-1].split()\n"); open(P+'/test_parser.py','w').write("import unittest\nfrom src.parser import tokenize\nclass T(unittest.TestCase):\n    def test_last(self):\n        self.assertEqual(tokenize('a bc'), ['a', 'bc'])\n"); open(P+'/AGENTS.md','w').write('# demo\nKeep changes small.\n')
M=lambda d,f=None,u=None:"data: "+json.dumps({"id":"c","object":"chat.completion.chunk","model":"demo","choices":[{"index":0,"delta":d,"finish_reason":f}],**({"usage":u} if u else {})})+"\n\n"
U={"prompt_tokens":14200,"completion_tokens":206,"total_tokens":14406}
def call(n,a): return M({"tool_calls":[{"index":0,"id":"call_"+n,"type":"function","function":{"name":n,"arguments":json.dumps(a)}}]})
class S(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def do_POST(self):
        b=json.loads(self.rfile.read(int(self.headers['content-length']))); n=sum(m.get('role')=='tool' for m in b['messages']); self.send_response(200); self.send_header('content-type','text/event-stream'); self.end_headers()
        if n==0: o=[M({"role":"assistant","content":"I'll read the parser."}),call('read',{"path":"src/parser.py"}),M({},"tool_calls",U)]
        elif n==1: o=[call('edit',{"path":"src/parser.py","edits":[{"oldText":"text[:-1].split()","newText":"text.split()"}]}),M({},"tool_calls",U)]
        elif n==2: o=[call('bash',{"command":"python3 -m unittest 2>&1 | tail -3"}),M({},"tool_calls",U)]
        else:
            t="Fixed. `tokenize` cut off the **last character** before it split the text. The test passes now."; o=[M({"content":t[i:i+4]}) for i in range(0,len(t),4)]+[M({},"stop",U)]
        for x in o+["data: [DONE]\n\n"]: self.wfile.write(x.encode()); self.wfile.flush(); time.sleep(.03)
s=ThreadingHTTPServer(('127.0.0.1',0),S); threading.Thread(target=s.serve_forever,daemon=True).start()
json.dump({"providers":{"demo":{"baseUrl":f"http://127.0.0.1:{s.server_port}/v1","api":"openai-completions","apiKey":"x","models":[{"id":"demo-1","name":"Demo","contextWindow":272000,"maxTokens":8000,"cost":{"input":3,"output":15,"cacheRead":0,"cacheWrite":0}}]}}},open(H+'/.pi/agent/models.json','w')); json.dump({"theme":"dark","defaultProvider":"demo","defaultModel":"demo-1"},open(H+'/.pi/agent/settings.json','w'))
E={"HOME":H,"PATH":os.environ['PATH'],"TERM":"xterm-256color","COLORTERM":"truecolor","LANG":"C.UTF-8","NO_PROXY":"127.0.0.1","no_proxy":"127.0.0.1"}; C,R=80,29; exe=os.path.abspath(sys.argv[1]); pid,fd=pty.fork()
if pid==0: time.sleep(.2); os.chdir(P); os.execve(exe,[exe,"--model","demo/demo-1","--no-session","--approve"],E)
fcntl.ioctl(fd,termios.TIOCSWINSZ,struct.pack("HHHH",R,C,0,0)); t0=time.time(); out=[]
def pump(d):
    e=time.time()+d
    while time.time()<e:
        if select.select([fd],[],[],.01)[0]: out.append([round(time.time()-t0,3),base64.b64encode(os.read(fd,65536)).decode()])
pump(.9)
for c in "Why does the parser lose the last token? Fix it.": os.write(fd,c.encode()); pump(.03)
pump(.3); os.write(fd,b'\r'); pump(3.2); os.kill(pid,9); shutil.rmtree(H); json.dump({"cols":C,"rows":R,"out":out},open(D+'/out/terminal.json','w')); print(len(out),out[-1][0])
