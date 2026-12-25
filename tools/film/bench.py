"""Opening time, memory and print time of pi_blood against the real Pi: bench.py PI_BLOOD PI_CLI_JS [RUNS]"""
import os,pty,time,json,select,fcntl,termios,struct,subprocess,shutil,statistics as st,signal,sys
D=os.path.dirname(os.path.abspath(__file__)); H=D+'/out/home'; P=H+'/parser'; shutil.rmtree(H,ignore_errors=True); os.makedirs(H+'/.pi/agent'); os.makedirs(P+'/src')
open(P+'/src/parser.py','w').write("def tokenize(text):\n    return text[:-1].split()\n"); open(P+'/AGENTS.md','w').write('# demo\nKeep changes small.\n')
json.dump({"providers":{"demo":{"baseUrl":"http://127.0.0.1:8765/v1","api":"openai-completions","apiKey":"x","models":[{"id":"demo-1","name":"Demo","contextWindow":272000,"maxTokens":8000,"cost":{"input":3,"output":15,"cacheRead":0,"cacheWrite":0}}]}}},open(H+'/.pi/agent/models.json','w'))
json.dump({"theme":"dark","defaultProvider":"demo","defaultModel":"demo-1"},open(H+'/.pi/agent/settings.json','w'))
E={"HOME":H,"PATH":os.path.dirname(shutil.which("node"))+":/usr/bin:/bin","TERM":"xterm-256color","COLORTERM":"truecolor","LANG":"C.UTF-8","NO_PROXY":"127.0.0.1","no_proxy":"127.0.0.1","PI_OFFLINE":"1","PI_SKIP_VERSION_CHECK":"1"}
NODE=shutil.which('node'); A={'blood':[os.path.abspath(sys.argv[1])],'pi':[NODE,os.path.realpath(sys.argv[2])]}
def pss(pid):
    t=0; todo=[pid]
    while todo:
        p=todo.pop()
        try:
            t+=sum(int(l.split()[1]) for l in open(f'/proc/{p}/smaps_rollup') if l.startswith('Pss:'))
            todo+=[int(x) for x in open(f'/proc/{p}/task/{p}/children').read().split()]
        except OSError: pass
    return t/1024
def tui(who,turn):
    a=A[who]+["--model","demo/demo-1","--no-session","--approve"]; t0=time.perf_counter(); pid,fd=pty.fork()
    if pid==0: os.chdir(P); fcntl.ioctl(0,termios.TIOCSWINSZ,struct.pack("HHHH",40,110,0,0)); os.execve(a[0],a,E)
    buf=b''; first=None; end=t0+15; seen={}
    def pump(until,stop=None):
        nonlocal buf
        while time.perf_counter()<until:
            r,_,_=select.select([fd],[],[],.005)
            if r:
                try: d=os.read(fd,65536)
                except OSError: return None
                buf+=d
                for q,ans in ((b'\x1b[c',b'\x1b[?62;22c'),(b'\x1b[?u',b'\x1b[?0u'),(b'\x1b]11;?',b'\x1b]11;rgb:0000/0000/0000\x07'),(b'\x1b]10;?',b'\x1b]10;rgb:ffff/ffff/ffff\x07'),(b'\x1b[6n',b'\x1b[1;1R'),(b'\x1b[16t',b'\x1b[6;18;9t')):
                    n=buf.count(q)
                    if n>seen.get(q,0): os.write(fd,ans*(n-seen.get(q,0))); seen[q]=n
                if stop and stop in buf: return time.perf_counter()
        return None
    first=pump(end,b'demo-1'); mem=memt=None
    pump(time.perf_counter()+1.2); mem=pss(pid)
    if turn: buf=b''; seen.clear(); os.write(fd,b'Why does the parser lose the last token?\r'); ok=pump(time.perf_counter()+10,b'history'); pump(time.perf_counter()+.6); memt=pss(pid) if ok else None
    os.kill(pid,9); os.waitpid(pid,0); os.close(fd); return (first-t0)*1000 if first else None,mem,memt
def run(who,args):
    t=time.perf_counter(); r=subprocess.run(A[who]+args,cwd=P,env=E,capture_output=True,stdin=subprocess.DEVNULL,timeout=20); return (time.perf_counter()-t)*1000,r
srv=subprocess.Popen(['python3',D+'/../compare/server.py','8765']); time.sleep(.7); N=int(sys.argv[3]) if len(sys.argv)>3 else 11; o={k:{m:[] for m in('ver','first','idle','turn','print')} for k in A}
try:
    for w in A: tui(w,False); print(w,run(w,['--version'])[1].stdout,run(w,['--model','demo/demo-1','--no-session','--approve','-p','Why?'])[1].stdout[-80:])
    for i in range(N):
        for w in (list(A) if i%2 else list(A)[::-1]):
            o[w]['ver'].append(run(w,['--version'])[0]); f,m,t=tui(w,i<5); o[w]['first'].append(f); o[w]['idle'].append(m); 
            if t: o[w]['turn'].append(t)
            o[w]['print'].append(run(w,['--model','demo/demo-1','--no-session','--approve','-p','Why?'])[0])
finally: srv.kill()
for w in o:
    for m,v in o[w].items():
        v=[x for x in v if x is not None]; print(w,m,'n',len(v),'median %.1f min %.1f max %.1f'%(st.median(v),min(v),max(v)) if v else None)
