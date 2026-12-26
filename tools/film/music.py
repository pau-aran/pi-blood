# Score and effects, all synthesised: organ, heart, thunder, creaks, hits. Shots start at 0, 5, 8.2, 13.2, 17.1, 20.1, 23 and 27 s.
import numpy as np, wave, os
R=48000; T=31.2; N=int(R*T)+R*3
L=np.zeros(N); Q=np.zeros(N); rg=np.random.default_rng(3)
def add(x,t,g=1,pan=0,wet=None):
    i=int(t*R); e=min(N,i+len(x)); x=x[:e-i]*g; L[i:e]+=x*(1-max(0,pan)); Q[i:e]+=x*(1+min(0,pan))
f=lambda n:440*2**((n-69)/12)
def organ(n,d,g=.1,stops=((.5,.8),(1,1),(2,.7),(3,.28),(4,.42),(6,.16),(8,.2)),rel=.12):
    t=np.arange(int((d+rel)*R))/R; x=sum(a*np.sin(2*np.pi*f(n)*m*t*(1+.0006*k)+k) for k,(m,a) in enumerate(stops)); env=np.minimum(1,t/.012)*np.clip((d+rel-t)/rel,0,1); ch=np.exp(-t*60)*rg.normal(0,.25,len(t)); return (x*(1+.03*np.sin(2*np.pi*5.6*t))+ch)*env*g
def low(x,c):
    X=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/R); return np.fft.irfft(X/(1+(q/c)**4),len(x))
def heart(t,g=.8):
    for d,k in ((0,1),(.19,.7)): s=np.arange(int(.35*R))/R; add(np.sin(2*np.pi*(46*s+26*(1-np.exp(-s*26))/26*1.6))*np.exp(-s*14),t+d,g*k)
def boom(t,g=1,d=1.6): s=np.arange(int(d*R))/R; add(np.sin(2*np.pi*(34*s+3.2*(1-np.exp(-s*16))))*np.exp(-s*3.2)+low(rg.normal(0,1,len(s)),700)*np.exp(-s*9)*1.4,t,g)
def tick(t,g=.2,c=2400): s=np.arange(int(.05*R))/R; add(np.sin(2*np.pi*c*s)*np.exp(-s*140)+rg.normal(0,.3,len(s))*np.exp(-s*300),t,g)
def creak(t,d,g=.13):
    s=np.arange(int(d*R))/R; r=np.cumsum(38+34*np.sin(s*5)+18*np.sin(s*13+1))/R; p=(r%1)**9; add(low((p-p.mean())*np.sin(2*np.pi*(620+190*np.sin(s*3.1))*s),2600)*np.sin(np.pi*np.clip(s/d,0,1))**.5,t,g*6,.3)
def thunder(t,d=3.2,g=.9): s=np.arange(int(d*R))/R; n=low(rg.normal(0,1,len(s)),170); n/=abs(n).max(); add(n*np.exp(-s*1.3)*(1+.6*np.sin(s*11)*np.exp(-s))*np.minimum(1,s/.02),t,g)
def riser(t,d,g=.2): s=np.arange(int(d*R))/R; add(low(rg.normal(0,1,len(s)),3200)*(s/d)**3,t,g)
# Staircase: wind, a slow heart, a creak for every step, and a low pedal
s=np.arange(int(5*R))/R; w=low(rg.normal(0,1,len(s)),420); add(w/abs(w).max()*(.5+.4*np.sin(s*1.3))*np.minimum(1,s/.8)*np.clip((5-s)/.3,0,1),0,.28); add(organ(26,4.7,.10,((1,1),(2,.4),(1.01,.6)),.4),.1)
for t in (.3,1.35,2.35,3.2): heart(t)
for t,d in ((.55,.55),(1.55,.5),(2.7,.7)): creak(t,d)
for t,n in ((3.72,86),(3.86,89),(4.02,93)): add(organ(n,.10,.07,((1,1),(2,.3))),t)
riser(4.1,.9)
# BWV 565, opening: mordent and falling run (Bach, public domain)
t=5.05; boom(5.45,.9)
for n,d in ((81,.09),(79,.09),(81,.72)): [add(organ(n+o,d,.13),t) for o in (0,-12)]; t+=d
t+=.18
for n,d in ((79,.11),(77,.11),(76,.11),(74,.11),(73,.34),(74,.62)): [add(organ(n+o,d,.13),t) for o in (0,-12)]; t+=d
thunder(6.3,2.4,.6)
# Study: keys while the prompt is typed, a chime for each tool, and a soft organ under it
for n in (38,45,50,53): add(organ(n,4.7,.045,((1,1),(2,.4),(1.004,.7)),.3),8.25)
for k in range(24): tick(8.3+.8+k*.068,.16+.05*rg.random(),1500+500*rg.random())
for t in (8.5,9.6,10.7,11.8,12.4): heart(t,.5)
for k,(t,n) in enumerate(((10.95,69),(11.2,74),(11.45,77),(11.9,81))): add(organ(n,.18,.06,((1,1),(2,.35))),t,1,.2)
boom(8.2,.5); riser(12.3,.9,.18)
# Numbers: 123 bpm ostinato in D minor under each fact
bpm=60/123.; bars=[(50,57,62,65),(46,53,58,62),(43,55,58,62),(45,52,57,61)]; t=13.20; i=0
while t<22.90:
    ch=bars[(i//16)%4]; q=ch[[0,2,3,2,1,2,3,2][i%8]]+(12 if i%2 else 0); add(organ(q,.10,.075,((1,1),(2,.6),(3,.25),(4,.3)),.05),t,1,.25*(-1)**i)
    if i%4==0: add(organ(ch[0]-12,.36,.13,((1,1),(2,.5),(3,.2))),t); s=np.arange(int(.25*R))/R; add(np.sin(2*np.pi*(44*s+2.6*(1-np.exp(-s*30))))*np.exp(-s*13),t,.75)
    if i%8==4: s=np.arange(int(.16*R))/R; add(rg.normal(0,1,len(s))*np.exp(-s*32),t,.16)
    tick(t,.05 if i%2 else .09,5200); t+=bpm/2; i+=1
for a,b in ((13.20,.7),(17.10,.7),(20.10,.7)) : boom(a,b)
creak(13.75,.4,.2); boom(13.20+2.65,.8); creak(13.20+2.4,.6,.2); boom(17.10+.9,.6); boom(20.10+1.4,.9)
for k in range(9): tick(20.10+.2+k*.11,.14,900)
riser(22.20,.8,.22)
# Crypt: lid, thunder, swelling diminished chord, then the rise
thunder(23.00,3.6,1.0); creak(23.10,1.0,.3); heart(23.20); heart(23.90)
for k,n in enumerate((38,50,56,59,65,68)): add(organ(n,1.35-.16*k,.075),23.15+.16*k)
boom(24.45,1.2); 
for n in (26,38,50,57,62,65,69,74): add(organ(n,2.3,.085),24.50)
riser(26.20,.8,.22)
# End card: D minor resolves to D major
boom(27.00,1.1)
for n in (26,38,45,50,57,62,65,69): add(organ(n,.95,.085),27.00)
for n in (26,38,45,50,57,62,66,69,74): add(organ(n,1.9,.085,rel=.7),28.00)
for k in range(10): tick(27.90+k/22,.12,3000)
# Hall
ir=rg.normal(0,1,(2,int(2.4*R)))*np.exp(-np.arange(int(2.4*R))/R*2.6); M=N+ir.shape[1]
out=[]
for x,h in ((L,ir[0]),(Q,ir[1])):
    h=low(h,4200); h/=np.sqrt((h**2).sum()); y=np.fft.irfft(np.fft.rfft(x,M)*np.fft.rfft(h,M),M)[:N]; out.append(x+.30*y)
o=np.array(out)[:,:int(T*R)]; o=np.tanh(o/np.percentile(abs(o),99.6)*.95); o*=np.clip((T-np.arange(o.shape[1])/R)/.5,0,1); o*=.92/abs(o).max()
w=wave.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'out/score.wav'),'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((o.T*32767).astype('<i2').tobytes())
