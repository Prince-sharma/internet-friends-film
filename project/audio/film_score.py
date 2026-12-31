"""The finished score, dialogue pencil, Foley and ambience for the whole film. 72 bpm, F major / D minor, one leitmotif.
   Each chapter is composed and rendered on its own (in parallel) into nine stems, then assembled.   python project/audio/film_score.py"""
import json,os,sys,numpy as np,soundfile as sf
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from synth import *
J=json.load(open('project/story/storyboard.json'));SH=J['shots'];Q=json.load(open('project/timing/film_cues.json'));LN=Q['lines'];PN=Q['panels'];X=60/72;END=SH[-1]['t1']
S0={s['id']:s for s in SH};A=lambda i:S0[i]['t0'];Z=lambda i:S0[i]['t1'];CT={c['id']:c for c in J['chapters']};PT={}
for s_ in SH:                                                  # where each panel begins: the storyboard's slot, refined by the picture's own cue
    t_=s_['t0']
    for p_,d_ in zip(s_['panels'],s_['slots']):PT.setdefault(p_[0],t_);t_+=d_
PT.update({p['k']:p['t'] for p in PN});pt=lambda k:PT[k]
STEMS=['music_piano','music_playful','music_organ','music_strings','music_synth_bass','dialogue_pencil','dialogue_voices','sfx_foley','ambience'];TAIL=8
G={'music_piano':1.0,'music_playful':.62,'music_organ':.60,'music_strings':.62,'music_synth_bass':.85}
LOUD={'2':-18.5,'3':-18.5,'4':-20.5,'5':-20.5,'6':-18.5,'7':-18.5,'8':-21.5,'9':-22,'10':-18.8,'11':-21.5}
class FB(Bus):
    def __init__(s,sec):s.n=int(sec*SR);s.x=np.zeros((2,s.n),'float32')
rng=np.random.RandomState(1);bus={};T0=0
def put(st,t,y,g=1,p=.5):bus[st].add(t-T0,y,g,float(np.clip(p,.04,.96)))
hum=lambda s=.012:float(np.clip(rng.randn()*s,-.03,.03));vq=lambda v:round(float(np.clip(v,.04,1)),2);dq=lambda d:round(float(d),2)
# ---- players: d in beats, t in seconds
def P(t,m,d,v,g=1):put('music_piano',max(T0,t+hum()),felt(m,dq(max(.35,d*X)),vq(v*rng.uniform(.9,1.08))),g,.38+.24*(m-48)/40)
def C(t,m,v,p=.55):put('music_playful',t+abs(hum(.006)),bar(m,vq(v),'cel'),1,p)
def M(t,m,v,p=.62):put('music_playful',t+abs(hum(.006)),bar(m,vq(v),'mar'),.9,p)
def GL(t,m,v,p=.5):put('music_playful',t,bar(m,vq(v),'glass'),.9,p)
def Z_(t,m,v,p=.36):put('music_playful',t+abs(hum(.006)),pizz(m,vq(v)),1,p)
def K(t,m,d,v,p=.5):put('music_playful',t,chip(m,dq(d*X),vq(v)),.55,p)
def O(t,ms,d,v,reg=.3,a=.35,r=.9):
    for m in ms:put('music_organ',t,organ(m,d*X,v,reg,a,r))
def S(t,ms,d,v,br=.7,a=.8,r=1.3):
    for m in ms:put('music_strings',t-.1,strings(m,d*X,v,a,r,br))
def E(t,ms,d,v,a=1.0,r=1.4):
    for m in ms:put('music_synth_bass',t,pad(m,d*X,v,a,r))
def U(t,m,d,v,a=.4,r=.7):put('music_synth_bass',t,sub(m-(12 if m>36 else 0),d*X,v,a,r))
CH={'F':(41,(57,60,65,69)),'C':(36,(55,60,64,67)),'Dm':(38,(57,62,65,69)),'Bb':(34,(58,62,65,70)),'Gm':(43,(58,62,67,70)),'Am':(45,(57,60,64,69)),'F/A':(45,(60,65,69,72)),'Csus':(36,(55,60,65,67)),'A':(45,(57,61,64,69)),'Eb':(39,(58,63,67,70)),'Dm9':(38,(57,60,64,65)),'Bbm7':(34,(58,62,65,69)),'Gm7':(43,(58,62,65,70)),'Fadd':(41,(57,60,67,69))}
MOT=[(0,65,1),(1,72,1.5),(2.5,70,.5),(3,69,1),(4,67,1),(5,69,.5),(5.5,72,2.5)];ANS=[(0,65,1),(1,72,1.5),(2.5,74,.5),(3,76,1),(4,74,1),(5,72,3)]
HER=[(0,72,1),(1,65,1.5),(2.5,67,.5),(3,69,1),(4,70,1),(5,69,.5),(5.5,65,2.5)];MIN=[(0,62,1),(1,69,1.5),(2.5,67,.5),(3,65,1),(4,64,1),(5,65,.5),(5.5,62,2.5)]
SUGAR=[(0,77,.5),(.5,81,.5),(1,84,.75),(1.75,82,.25),(2,81,.5),(2.5,79,.5),(3,81,1)]
def tune(t,N,f,v,tr=0,st=1):
    for i,(o,m,d) in enumerate(N):f(t+o*X*st,m+tr,d*st,v*(1.08 if i==1 else .94 if i>3 else 1))
pf=lambda t,m,d,v:P(t,m,d*1.2,v);ce=lambda t,m,d,v:C(t,m+12,v);gl=lambda t,m,d,v:GL(t,m+12,v);stg=lambda t,m,d,v:S(t,(m,),d,v,.9,.35,.7);pz=lambda t,m,d,v:Z_(t,m,v)
def seq(a,b,prog,fn):
    n=max(1,int(round((b-a)/(2*X))))
    for i in range(n):fn(a+i*2*X,CH[prog[i%len(prog)]],i,n)
def play(a,b,prog,den=1.,v=.45,mel=(MOT,ANS),low=0):
    def f(t,c,i,n):
        fill=i%4==3
        for o,g in(((0,1),(1,.7),(1.5,.5)) if i%2==0 else ((0,1),(.75,.45),(1,.7))):Z_(t+o*X,c[0]+(12 if o==1 else 0),v*1.35*g)
        for k in range(8):
            if rng.rand()<den*(.86 if k%2==0 else .5):M(t+k*.25*X,c[1][((0,2,1,2),(2,1,0,1),(0,1,2,3))[i%3][k%4]]+(12 if (k+i)%3==0 else 0),v*(.82 if k%2==0 else .55))
        if fill:
            for k in range(3):K(t+(1+k*.25)*X,c[1][k]+24,.1,.32,.3+.2*k)
        if mel and i%8==0:tune(t,[q for q in mel[(i//8)%len(mel)]],ce,v*.82)
        elif mel and i%8==5:C(t+.5*X,c[1][2]+24,v*.4);C(t+X,c[1][1]+24,v*.34)
        E(t,c[1][:2],2,.14,.3,.5)
    seq(a,b,prog,f)
PAT=((0,1,2,1),(0,2,1,3),(0,1,3,2))
def warm(a,b,prog,v=.32,arp=True,padv=.2,sp=1,bass=True):
    def f(t,c,i,n):
        w=PAT[(i//4)%3]
        if bass:P(t,c[0]+12,2.4,v*.85)
        if i%4==2 and bass:P(t+X,c[0]+19 if c[0]+19<62 else c[0]+12,1,v*.5)
        E(t,c[1][:2]+((c[1][2],) if i%4>1 else ()),2.1,padv)
        if arp:
            for k in range(0,4,sp):
                if i%4==3 and k==3:continue
                P(t+k*.5*X,c[1][w[k]],1.3,v*(.9 if k==0 else .66+.08*(k==2)))
    seq(a,b,prog,f)
def big(a,b,prog,v=.6,reg=.4,sv=.6,arp=0,bass=True,grow=True):
    def f(t,c,i,n):
        u=(i+1)/n if grow else 1
        O(t,(c[0],c[0]+12,*c[1][:3]),2,v*(.35+.65*u),reg*u,.3,.7);S(t,[m+(12 if u>.55 else 0) for m in c[1][:3]],2.1,sv*(.3+.7*u),.5+.5*u,.7,1.2)
        if bass:U(t,c[0],2,.6*u)
        for k in range(8 if arp else 0):P(t+k*.25*X,c[1][(0,1,2,1,3,2,1,2)[k]]+12*((k+i)%2),.9,arp*(.5+.5*u)*(1.1 if k%4==0 else .85))
    seq(a,b,prog,f)
q=lambda t:round((t-26.6667)/X)*X+26.6667
# ---- Foley kit
def nz(d,lo,hi,a=.01,r=.05,o=2):n=max(64,int(d*SR));return filt(rng.randn(n),'band',[lo,hi],o)*env(n,a,r)
def tone(f0,f1,d,a=.005,r=.02,h=(1,)):n=int(d*SR);ph=2*np.pi*np.cumsum(np.linspace(f0,f1,n) if not callable(f0) else f0(np.arange(n)/SR))/SR;return sum(g*np.sin(ph*(i+1)) for i,g in enumerate(h))*env(n,a,r)
fx=lambda t,y,g,p=.5:put('sfx_foley',t,y,g,p)
def pop(t,f=520,g=.25,p=.5,d=.09):n=int(d*SR);x=np.arange(n)/SR;fx(t,np.sin(2*np.pi*(f*x+f*.9*np.log1p(x*38)/19))*np.exp(-x/(d*.28))*(1-np.exp(-x/.0015)),g,p)
def click(t,g=.2,p=.5,f=2600):fx(t,nz(.018,f*.6,min(12000,f*2.2),.0006,.014),g,p);fx(t+.002,nz(.03,220,700,.001,.025),g*.5,p)
def knock(t,f=110,g=.25,p=.5,d=.12):n=int(d*SR);x=np.arange(n)/SR;fx(t,np.sin(2*np.pi*f*x*(1-.6*x))*np.exp(-x/(d*.3))+nz(d,300,1400,.001,d*.8)[:n]*.25*np.exp(-x/.02),g,p)
def keys(t,n,g=.17,p=.48,dt=.105):
    for k in range(n):click(t+k*dt+rng.uniform(-.025,.025),g*rng.uniform(.7,1.1),p,rng.uniform(2200,3000))
def creak(t,g=.05,p=.4,d=.45,f=80):n=int(d*SR);x=np.arange(n)/SR;fx(t,filt(np.sign(np.sin(2*np.pi*np.cumsum(f+24*np.sin(2*np.pi*1.5*x)+rng.randn(n)*5)/SR))*(.6+.4*rng.rand(n)),'band',[240,1500])*env(n,.06,.14),g,p)
def paper(t,g=.07,p=.5,d=.35):n=int(d*SR);fx(t,filt(rng.randn(n),'band',[1400,8000])*np.abs(np.interp(np.arange(n),np.linspace(0,n,14),rng.rand(14)))*env(n,.03,.12),g,p)
def whoosh(t,g=.06,d=.9,lo=250,hi=3000,p=.5):n=int(d*SR);c=env(n,d*.55,d*.4);w=rng.randn(n);k=np.linspace(0,1,n);y=(filt(w,'band',[lo,lo*3])*(1-k)+filt(w,'band',[hi*.4,hi])*k)*c;fx(t-d*.55,np.stack([y*np.linspace(1.2,.6,n),y*np.linspace(.6,1.2,n)]),g)
def zap(t,g=.05,p=.5,d=.22):n=int(d*SR);fx(t,filt(np.sign(np.sin(2*np.pi*np.cumsum(120+60*rng.randn(n))/SR))*(rng.rand(n)>.4),'band',[900,7000])*env(n,.002,.1),g,p)
def amb(a,b,lo,hi,g,fi=.8,fo=.8,shape=None):
    n=int((b-a)*SR);y=np.stack([filt(rng.randn(n),'band',[lo,hi]) for _ in'lr'])*env(n,min(fi,(b-a)/2),min(fo,(b-a)/2))
    if shape is not None:y=y*np.interp(np.linspace(0,1,n),np.linspace(0,1,len(shape)),shape)
    put('ambience',a,y,g)
def murmur(a,b,rate,g,lo=300,hi=900):
    t=a
    while t<b:
        f=rng.uniform(lo,hi);d=rng.uniform(.05,.16);put('ambience',t,filt(tone(f*rng.uniform(.8,1.2),f,d,.02,.05,(1,.5,.35,.2)),'low',1700,1),g*rng.uniform(.4,1),rng.uniform(.05,.95));t+=rng.exponential(1/rate)
def bird(t,g=.02,p=.5):
    for k in range(rng.randint(2,5)):fx(t+k*.13,tone(lambda x:rng.uniform(3300,4200)+900*np.sin(2*np.pi*9*x),0,.09,.01,.04),g*rng.uniform(.5,1),p)
# ---- lettering: a pencil on every line, and a small pitched breath for whoever is speaking
VOX=[69,65,72,62,74,67,77,60,70,64]
def letters(c0):
    for L in LN:
        if not(CT[c0]['t0']<=L['t']<CT[c0]['t1']):continue
        far=.45 if L.get('map') else 1;n=min(16,max(2,int(L['n']*.34)));w=max(.12,L['write'])
        for k in range(n):
            d=rng.uniform(.03,.075);f=rng.uniform(1700,3600);y=nz(d,f*.55,min(11000,f*2.4),.012,.03)*(1+.6*np.sin(2*np.pi*rng.uniform(55,95)*np.arange(int(d*SR))/SR));put('dialogue_pencil',L['t']+w*k/n,y,.16*far*rng.uniform(.5,1),L['pan'])
        if L.get('map'):pop(L['t'],rng.choice([523,587,698,784]),.05,rng.uniform(.2,.8),.07);continue
        syl=int(np.clip(L['n']/5.5,1,9)) if not L['bot'] else int(np.clip(L['n']/4,1,14));m=VOX[L['sp']%10] if L['sp']>=0 else 67
        for k in range(syl):
            if L['bot']:y=chip(m+12,.05,.5);t=L['t']+.08+k*.125;g=.10
            else:f=hz(m-12)*2**(rng.uniform(-2.2,2.2)/12);d=rng.uniform(.06,.11);y=filt(tone(f*1.03,f*.98,d,.018,.05,(1,.5,.22,.1)),'low',1100,1);t=L['t']+.06+k*rng.uniform(.105,.135);g=.062
            put('dialogue_voices',t,y,g*rng.uniform(.7,1),L['pan'])
# ================================================================= chapters
def ch2():
    a=26.6667;play(a,a+8*2*X,['F','C','Dm','Bb','F','Bb','Gm','C'],.85,.45)
    for t,m in zip([l['t'] for l in LN if l['k']=='4.1'],(77,81,84,79)):C(t+.1,m,.34)
    f=[l['t'] for l in LN if l['k']=='4.2'];C(f[2]+.75,93,.42,.7);C(f[2]+.95,96,.2,.75)                                     # the firefly note
    t=pt('4.3');play(q(t),pt('4.4')-.2,['Eb','C'],.6,.36,None);Z_(pt('4.4')+.75,41,.5);t=pt('4.4')+1;whoosh(t+.05,.11,.5,300,4000,.6);knock(t,150,.3,.55,.1);fx(t,tone(1300,420,.7,.01,.3,(1,.2)),.045,.7)
    a=q(A('2.07'));b=Z('2.15')-1.2;play(a,b,['F','Bb','Gm','C','Dm','Bb','C','F','Bb','F/A','Gm7','Csus'],1,.42,(ANS,HER,MOT));E(b,(41,48),2,.2)
    t=pt('5.2');[GL(t+1.2+k*.22,m,.2) for k,m in enumerate((77,84,88,93))];t=pt('5.3');[pop(t+.05+k*.09,300+40*k,.05,.4) for k in range(6)];click(t+.9,.26);click(t+1.02,.2);creak(pt('5a')+.1,.03)
    t=pt('5.4');[K(t+.5+k*.14,m,.14,.7,.45) for k,m in enumerate((77,72,74,69,72,65))];[K(pt('6.3')+.4+k*.2,m,.12,.6,.3+.1*k) for k,m in enumerate((65,65,72,70))]
    t=[l['t'] for l in LN if l['k']=='6.4'][1];fx(t-.05,tone(lambda x:700*np.exp(-x*3.4),0,.7,.01,.25,(1,.4,.2)),.05,.55);[GL(pt('6.4')+.5+k*.2,m,.18) for k,m in enumerate((77,84,89))]
    for k in ('5.1','5.2','6.1','6.2','6.3','6.4'):pop(pt(k)+.02,rng.choice([440,523,587]),.13,.6)
    fx(29.0,tone(300,520,.25,.05,.12,(1,.3)),.05,.45);amb(CT['2']['t0'],Z('2.15'),150,420,.010)
def ch3():
    a=A('3.01');play(a,a+8*2*X,['F','F/A','Bb','C','Dm','Gm','Eb','C'],1.15,.45,(ANS,));[K(a+2+k*1.9+j*.12,(72,77,74,81,79,84)[(k+j)%6],.1,.5,.15+.14*k) for k in range(6) for j in range(3)]
    play(q(A('3.02')),A('3.04'),['Bb','C','Dm','Gm','Bb','C','F','F'],.8,.38,(HER,));[pop(l['t'],660-60*i,.14,.7) for i,l in enumerate([l for l in LN if l['k']=='8.1'])];t=pt('8.2');[click(t+.6+k*X/4,.07*(1.6 if k%4==0 else 1),.6,3600) for k in range(int(7/(X/4)))]
    warm(q(A('3.04')),A('3.05'),['Bb','F/A','Gm7','C','Dm','Bb'],.22);tune(q(A('3.04'))+2*X,ANS[:4],pf,.24)
    [Z_(A('3.05')+i*X,m,.45-.03*i) for i,m in enumerate((38,45,41,38,38,38))];t=A('3.06');knock(t+.25,170,.35,.5,.14);[fx(t+.3+j*.26,tone(240*1.12**j,420*1.1**j,.16,.004,.1,(1,.4)),.10*.7**j,.55+.08*j) for j in range(4)];creak(pt('9a')+.1,.06)
    t=pt('9.3');keys(t+.25,9);amb(t,Z('3.07'),110,380,.02);t2=pt('9.4');[P(t2+.2+k*.5,m,.8,.3) for k,m in enumerate((60,65))];C(Z('3.07')-.55,84,.35);C(Z('3.07')-.4,89,.35)
    t=q(A('3.08'));P(t,41,3,.22);P(t,48,3,.2);P(t+.1,57,3,.2);P(t+.2,60,3,.2);P(t+.3,65,3,.24);E(t,(53,57,60),3,.3);fx(A('3.08')+1.6,tone(260,520,.4,.1,.2,(1,.3)),.05,.4);amb(A('3.01'),Z('3.06'),150,420,.010)
def ch4():
    a=140;warm(a,A('4.05')-.1,['F','Dm','Bb','C','F/A','Bb','Gm7','C'],.36);tune(q(A('4.02')),MOT,pf,.42);tune(q(A('4.02')),[(o,m-(3 if m not in(65,72) else 5 if m==65 else 3),d) for o,m,d in MOT],ce,.2);[paper(A('4.03')+.3+k*.9,.05,.3+.2*k) for k in range(3)]
    a=A('4.05');play(a,Z('4.05')-.4,['F','C','Dm','Bb','Gm','C','F'],1.2,.4,(HER,));[K(a+.8+k*1.45+j*.1,(77,84,81,74,86,79)[(k*2+j)%6],.08,.45,.1+.1*k) for k in range(7) for j in range(4)]
    b=q(A('4.06'));warm(b,A('4.14')-.2,['F','Dm','Bb','C','Am','Bb','Gm7','Csus','Dm','Bb','F/A','Gm7','C','C','F','Bb'],.34,padv=.22)
    tune(q(A('4.07')),MOT,pf,.36);fx(pt('12.2')+2,nz(.6,300,1300,.3,.25),.03,.4);tune(q(A('4.08'))+2*X,ANS,ce,.28);[Z_(l['t'],m,.3,l['pan']) for l,m in zip([l for l in LN if l['shot']=='4.08'],(53,57,60,55,58,62,65))];tune(q(A('4.09')),SUGAR,ce,.3);tune(q(A('4.09'))+8*X,SUGAR,ce,.24)
    tune(q(A('4.10'))+X,HER,ce,.36);[paper(A('4.11')+.2+k*.6,.07,.35+.12*k) for k in range(5)];t=q(A('4.12'));tune(t,MOT,pf,.42);tune(t+4*X,HER,ce,.3);[paper(l['t']+.4,.05) for l in LN if l['shot'] in('4.12','4.13')]
    t=q(A('4.13'));tune(t,MOT,pf,.38);tune(t,HER,pf,.26,-12);t=q(A('4.14'))+X;tune(t,MOT[:4],pf,.36,0,1.1);E(t,(53,57),4,.2)
    t=A('4.15');n=int(2.4*SR);x=np.arange(n)/SR;put('ambience',t+.3,filt(rng.randn(n),'band',[140,700])*np.exp(-x*1.3),.05);fx(t+.3,tone(lambda x:190*np.exp(-x*.9),0,2.0,.02,1.2,(1,.5,.3)),.02);click(t+.32,.14)
    t=pt('14.4');tune(t+.5,[(0,67,1),(1,69,.5),(1.5,72,2.5)],pf,.34,0,1.1);P(t+.5,41,4,.24);t=pt('14.5');tune(t+.5,[(0,69,1),(1,72,3)],pf,.3,0,1.1);P(t+.5,53,4,.22);P(t+1.5,57,3,.2);amb(A('4.16'),Z('4.16'),120,420,.018);amb(140,A('4.15')-.4,150,420,.009)
def ch5():
    a=250;warm(a,A('5.05')-.1,['Dm','Bb','F','C','Dm9','Gm7','Bb','C'],.31,padv=.25);tune(q(A('5.01'))+2*X,MIN,pf,.3);t=[l['t'] for l in LN if l['k']=='15.1'];O(t[2]-.1,(38,45,53),3.4,.42,.25,.4,1.4);U(t[2]-.1,38,3,.5)
    for i,(u,w) in enumerate(((A('5.02'),Z('5.02')),(A('5.06'),Z('5.06')))):
        for k in range(int((w-u)/X*4)):
            m=(65,69,72,74,77,81,79,72)[(k*3+i)%8]
            if rng.rand()<.72:(M if k%3 else C)(u+k*X/4,m+(12 if k%5==0 else 0),.26,rng.uniform(.15,.85))
        E(u,(41,53,57,60),(w-u)/X,.3+.08*i,1.5,1.5);O(u,(53,60),(w-u)/X,.22,.2,1.8,1.2)
    tune(q(A('5.03')),ANS,pf,.36);seq(q(A('5.03'))+8*X,Z('5.03')-.5,['Bb','F/A','Gm7','C'],lambda t,c,i,n:S(t,c[1][:3],2,.16,.5));t=pt('15b');keys(t+.2,16,.15,.5,.1);knock(t+5.6,70,.05)
    [Z_(l['t']+j*.16,m,.4,.4+.1*j) for l in LN if l['k']=='15c' for j,m in enumerate((46,50,46))];warm(q(A('5.05')),A('5.06'),['Gm7','C','Dm','Bb'],.22,True,.14,2)
    t=q(A('5.07'));tune(t,MOT,pf,.36);tune(t+8*X,HER,pf,.34);[P(t+o*X,m,4,.24) for o,m in((0,41),(.05,48),(4,38),(4.05,45),(8,34),(8.05,41),(11,36))]
    t=A('5.08')+.6;tune(t,[(0,65,2),(2,72,3),(5,69,3)],pf,.28);tune(t+1.6,[(0,57,2),(2,64,3)],pf,.2);E(t,(53,60),6,.12);t=[l['t'] for l in LN if l['k']=='15f'];zap(t[1]-.02,.06,.6);keys(t[2]-.5,4,.12);tune(q(t[0])+X,MOT,pf,.32);P(q(t[0])+X,41,4,.24);P(q(t[0])+5*X,46,3,.22);P(q(t[0])+7*X,41,4,.24)
    for k,g in(('15.1',.009),('15b',.02),('15d',.012),('15e',.012),('15f',.02)):s=next(p for p in PN if p['k']==k);amb(s['t'],s['t']+s['d'],130,430,g)
def ch6():
    a=A('6.01');[P(a+k*X,m,.9,.3) for k,m in enumerate((53,57,60,57,58))];tune(a,[(0,65,1),(1,72,2)],pf,.34);C(a+2*X,84,.24)
    a=A('6.02');n=int(2.0*SR);x=np.arange(n)/SR;[knock(a+.1+k*.39,115,.16,.36+.02*k,.08) for k in range(5)];fx(a+.1,filt(rng.randn(n),'band',[500,1900])*(.6+.4*np.sign(np.sin(2*np.pi*11*x)))*env(n,.1,.3),.035,.38);[bird(a+t,.03,p) for t,p in((.4,.8),(1.9,.2),(3.1,.7),(4.2,.35))];amb(a,Z('6.04'),900,5200,.012,1,1.5)
    a=q(A('6.03'));warm(a,Z('6.03')-.1,['F','Dm','Bb','C'],.3,padv=.16);[S(a+i*3*X,(m,m-12),3.4,.36,.9,1.2,1.6) for i,m in enumerate((69,74,77))];[bird(a+t,.022,p) for t,p in((1,.2),(2.7,.85),(4.6,.6))];amb(a,Z('6.03'),2200,7000,.016,1,1,[.5,1,.6,1,.5])
    a=A('6.04');P(a+.3,41,4,.22);tune(a+.3,[(0,65,1.5),(1.5,72,3)],pf,.34);P(a+4,69,2,.22)
    a=A('6.05');SONG=[(0,69,.5),(.5,70,.5),(1,72,1),(2,77,1.5),(3.5,76,.5),(4,74,.5),(4.5,72,.5),(5,69,2),(8,74,.75),(8.75,72,.25),(9,70,.5),(9.5,69,.5),(10,72,1),(11,67,2)]
    prog=['F','C','Dm','Bb','F/A','Gm','C'];play(a,Z('6.05')-.4,prog,.9,.36,None);tune(a,SONG,ce,.42);seq(a,Z('6.05')-.4,prog,lambda t,c,i,n:[U(t+k*.5*X,c[0],.32,.42,.012,.08) for k in range(4)]+[S(t,c[1][1:3],2,.14,.8)]);t=(A('6.05')+Z('6.05'))/2;pop(t,300,.22,.5,.16);C(t+.05,89,.4);C(t+.1,93,.3)
    a=A('6.06');big(a,Z('6.06')-.3,['F/A','Gm','Dm','Bb','F','C','F'],.62,.35,.62,.42);tune(a+2*X,MOT,lambda t,m,d,v:O(t,(m,m+12),d,v,.6,.15,.3),.34);amb(a,Z('6.06'),60,220,.09,2,2)
def ch7():
    warm(380,A('7.04')-.2,['Dm','Gm7','Bb','A','Dm','Bb','Gm','A'],.3,padv=.28);tune(q(A('7.01'))+2*X,MIN,pf,.34);tune(q(A('7.02')),[(0,62,1),(1,69,1.5),(2.5,68,.5),(3,65,2)],ce,.2)
    t=pt('19a');n=int(5*SR);x=np.arange(n)/SR
    for k in range(5):f=hz(86-k*12)*2**(-x/5*1.0);put('music_synth_bass',t+.3,np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,.8,2)*(np.interp(x/5,[0,1],[.2+.2*k,.4+.2*k])),.05,.3+.1*k)
    a=A('7.04');big(a,Z('7.04')-.2,['Dm','Eb','Dm','Eb'],.42,.2,.34);amb(a-.3,Z('7.04')+.5,35,120,.35,1,1.5)
    a=q(A('7.05'));warm(a,A('7.08'),['Dm','Bb','Gm7','A','Dm','C','Bb','A'],.27,padv=.16);[Z_(q(A('7.06'))+k*X,m,.34) for k,m in enumerate((50,45,41,38))];O(A('7.07')+.2,(26,38),8,.4,.12,1,1.2);E(A('7.08'),(50,57),6,.24)
    a=A('7.09');big(a,Z('7.09')-.2,['Dm','Bb','Eb','Gm','Dm','Bb','A'],.8,.85,.8);tune(a+4*X,MIN,lambda t,m,d,v:O(t,(m,m+12),d,v,.9,.12,.3),.42);amb(a,Z('7.09'),40,260,.3,3,1,[.3,.7,1,1]);[creak(a+2+k*2.2,.08,.3+.1*k,1.4,42) for k in range(4)]
    a=A('7.10');[P(a+k*X/4,(50,57,62,57)[k%4],.5,.32) for k in range(int((Z('7.10')-a)/X*4))];O(a,(74,81),7,.2,.3,1,.5);amb(a,Z('7.10'),700,2600,.045,.5,.3)
    a,b=A('7.11')+.35,Z('7.11')-.15
    for k in range(int((b-a)/X*8)):
        r=rng.rand();m=int(rng.choice([60,62,65,67,69,72,74,77]));p=rng.uniform(.1,.9);g=.5+.5*k/((b-a)/X*8)
        if r<.3:C(a+k*X/8,m+12,.36*g,p)
        elif r<.6:Z_(a+k*X/8,m,.45*g,p)
        elif r<.8:K(a+k*X/8,m+12,.08,.5*g,p)
        else:M(a+k*X/8,m,.46*g,p)
    amb(a,b,500,4500,.05,3,.05);click(Z('7.11')+.02,.2);fx(pt('24b')+.1,nz(.5,300,1100,.2,.25),.03);amb(A('7.12'),Z('7.13'),130,420,.022);tune(A('7.13')+2,[(0,65,3),(3.2,72,4)],pf,.3);creak(A('7.13')+.7,.025,.2,.9,60)
    a=q(A('7.14'));warm(a,Z('7.16')-1,['Dm9','Gm7','Bb','Csus','Dm9','Eb','Gm7','C','Dm','Bb','F/A','Gm7','Bb','Csus'],.28,padv=.2);tune(a+2*X,MOT,pf,.28,0);tune(a+2.02*X,MOT,ce,.12,1)
    for i,k in enumerate(('26.1','26.2','26.3')):tune(pt(k)+.8,SUGAR[:5],ce,.24,(-5,-2,1)[i])
    tune(q(A('7.16')),ANS,pf,.3);amb(A('7.14'),Z('7.16'),130,420,.010)
def ch8():
    amb(A('8.01'),Z('8.01'),300,1500,.04);E(A('8.01'),(53,60),3,.16);a=pt('27.2')
    for k,m in enumerate((65,72,72)):GL(a+.3+k*.8,m+12,.3)
    t=pt('27.4');[fx(t+.35+j*.35,tone(880,880,.16,.004,.02,(1,.15)),.07) for j in range(2)];t=pt('27.5');D=Z('8.03')-t
    for i in range(60):d=(i/60)**1.6*620;u=.1+D*.8*(d/620)**.62;put('music_playful',t+u,chip(84 if i%3 else 77,.04,.4),.25*(1-.5*i/60),rng.uniform(.3,.97))
    creak(A('8.04')+.3,.05);fx(A('8.04')+1.1,nz(.8,250,1000,.3,.45),.045);amb(A('8.04'),Z('8.04')+.5,130,420,.02)
    a=q(A('8.05'));warm(a,A('8.11')-.2,['Bb','F/A','Gm7','Dm','Bb','C','F','Dm','Gm7','Bb','C','C'],.28,padv=.15);[P(a+k*X*.5,69 if k%8 else 70,.6,.15) for k in range(int((Z('8.05')-a)/X*2))];C(pt('29.1')+.1,84,.22)
    t=q(A('8.07'));tune(t,MOT,pf,.36);tune(t,MOT[:3],pf,.24,-12);tune(t+4*X,[(0,64,1),(1,65,.5),(1.5,60,2.5)],pf,.24);[C(q(A('8.08'))+k*X*.5,77 if (k*7)%5>1 else 84,.17) for k in range(26)];tune(q(A('8.09'))+2*X,HER,pf,.28);[Z_(l['t'],m,.34,l['pan']) for l,m in zip([l for l in LN if l['shot']=='8.10'],(50,57,60,65))]
    t=A('8.11');E(t,(41,48),11,.3);[knock(t+rng.uniform(.5,9),rng.uniform(150,300),.05,rng.uniform(.2,.8),.06) for _ in range(12)];amb(t,Z('8.11'),60,240,.05)
    loop=(65,69,72,69,67,70,74,70);a=A('8.12');[GL(a+k*X*.5,loop[k%8]+12,.24) for k in range(int((Z('8.13')-a-.3)/X*2))];murmur(a,Z('8.13')-.6,9,.022)
    a=q(A('8.14'));warm(a,A('8.15'),['F','Dm','Bb','Csus'],.26);[S(a+i*4*X,(m-.22,),4,.3,.8) for i,m in enumerate((69,74,77))];a=A('8.15');[GL(a+k*X*.5,(81,86,89,89.35)[k%4],.24) for k in range(int((Z('8.15')-a)/X*2))]
    a,b=A('8.16'),Z('8.16');murmur(a,b,46,.030,240,1000);amb(a,b,300,1800,.035,2,.1,[.4,.8,1,1]);[P(a+2+k*4.6,m,4,.34) for k,m in enumerate((65,72,69))];amb(A('8.05'),Z('8.10'),130,420,.010)
def ch9():
    a=A('9.01');b=A('9.06');n=int((b-a)/(2*X))
    for i in range(n):
        c=CH[('F','Dm','Bb')[i%3]];t=a+i*2*X;tr=1 if t>=A('9.05')-.1 else 0
        for m in c[1][:3]:GL(t,m+12+tr,.21)
        E(t,[m+tr for m in c[1][:3]],2,.2,.5,.6)
    for t in(A('9.04'),A('9.04')+4*X):tune(q(t),SUGAR,ce,.34)
    GL(b+.15,89,.42);E(b,(65,72),3.5,.1);[click(a+k*3,.03,.5,4200) for k in range(12)];paper(pt('35.1')+.3,.05,.45);paper(pt('35.4')+.2,.06)
    a=A('9.08');creak(a+1.2,.03,.45,.6,60);amb(a-.1,Z('9.08')+.4,120,420,.026,.3,.5);P(a+3.3,53,3.5,.2);P(a+3.9,60,3.5,.2)
def ch10():
    a=A('10.01');keys(a+.2,3,.18);[P(a+1.0+k*.45,m,1.6,.3) for k,m in enumerate((74,81))];fx(a+1.0,tone(2100,2100,.3,.02,.1),.012);amb(a,Z('10.01'),130,420,.02)
    a=A('10.02');arr=A('10.02')+(Z('10.02')-A('10.02'))+1.3;big(a,Z('10.02')+.05,['Dm','Bb','F','C'],.42,.22,.42,.42);amb(a-.2,Z('10.03')+.2,600,7000,.045,.6,.8,[1,.9,.55,.5,.5]);n=int((arr-a)*SR);w=rng.randn(n);put('ambience',a,np.stack([filt(w,'band',[250,900]),np.roll(filt(w,'band',[250,900]),500)])*env(n,1,.5),.07)
    for i,(t,m) in enumerate(zip((arr,arr+3.0,arr+4.7,arr+5.6),(65,72,70,69))):P(t,m,4,.4);P(t,m-12,4,.26);knock(t,75,.4,.4+.08*i,.22);fx(t,tone(200,330,.22,.01,.14,(1,.4)),.07);[whoosh(t,.07,1.4) if i else None];E(t,(53,57,60,65)[i:i+1],8-i*1.6,.24)
    pop(arr+1.0,430,.16,.45);a=q(A('10.04'));O(a,(41,53,60,65),4,.34,.25,.6,1.4)
    warm(a,A('10.08')-.1,['F','Bb','F/A','C','Dm','Bb','Gm7','C','F','Dm','Bb','C','Am','Bb','Gm7','C'],.32,padv=.2);tune(q(A('10.05')),MOT,pf,.36);tune(q(A('10.06')),ANS,pf,.36);tune(q(A('10.06'))+8*X,HER,ce,.24);t=q(A('10.07'));tune(t,ANS,pf,.34);[S(t+8*X+i*2*X,CH[c][1][:3],2,.2+.03*i,.6) for i,c in enumerate(('Bb','F/A','Gm7','C'))];murmur(A('10.04'),Z('10.12'),4,.010,250,700)
    t=pt('40.3');[knock(t+.5+k*.16,95,.07+.02*k,.95-.02*k,.08) for k in range(9)];t=pt('40.4');n=int(1.1*SR);x=np.arange(n)/SR;fx(t+.02,filt(rng.randn(n),'band',[350,8500])*np.exp(-x/.17),.55,.6);fx(t+.02,sub(33,.7,1.0,.004,.5),.9);[fx(t+.12+rng.rand()*.7,tone(rng.uniform(1500,4200),900,.05,.001,.03),.07,rng.uniform(.3,.9)) for _ in range(14)];paper(t+.02,.35,.65,.5)
    a=A('10.09');O(a,(41,48,57,60,65),2.4,.5,.42,.2,.7);knock(a+1.2,300,.06);warm(q(A('10.10')),A('10.11'),['Bb','C','Dm','Bb'],.3);a=A('10.11');u=pt('41.4');O(a,(36,48,55,58,64),(u-a+.6)/X,.36,.3,2.2,.35);O(u+1.4,(41,53,57,60,65),2.6,.46,.4,.12,1.2)
    a=q(A('10.12'));warm(a,A('10.13')-.1,['F','Bb','Dm','C'],.34);[put('dialogue_pencil',a+k*X/4,nz(.05,1500,6500,.006,.03),.07*(1.7 if k%4==0 else 1),.6) for k in range(int((Z('10.12')-a)/X*4))]
    a=A('10.13');z1=pt('42.3')-a;z2=pt('42.4')-a;amb(a-.2,Z('10.13')+.3,600,7000,.035,.6,.8);big(a,Z('10.14')-.4,['Bb','F/A','Gm7','C','Dm','Bb','F/A','Bb','F','F','F'],.6,.32,.7,.42,False)
    pop(a+.75,240,.3,.6,.16);GL(a+.8,84,.34);GL(a+.9,89,.3);[GL(a+t,m,.26,p) for t,m,p in((z1+.2,72,.3),(z1+.45,77,.7),(z2+1.5,79,.2),(z2+1.7,81,.8),(z2+1.9,84,.35),(z2+2.1,86,.65),(z2+2.3,89,.5))];b=A('10.14');tune(q(b),MOT,stg,.62);tune(q(b),MOT,ce,.3);[GL(b+k*X*.5,(77,81,84,89,84,81)[k%6],.10,.2+.12*(k%6)) for k in range(24)];S(q(b)+8*X,(60,65,69,77),3,.4,.8,.5,2.5)
def ch11():
    a=A('11.01');murmur(a-.2,Z('11.01'),26,.022,220,700);amb(a,Z('11.01'),250,1300,.045,.6,1,[1,.55,.35,.3,.6]);tune(a+1,[(0,65,2),(2,72,3),(5,70,1),(6,69,3)],pf,.3);P(a+1,41,4,.22);P(a+1+5*X,46,4,.2)
    a=q(A('11.02'));warm(a,A('11.04')-.1,['F','C','Dm','Bb','F/A','Gm7','C'],.31,padv=.18);[C(l['t']+.1,m,.32,l['pan']) for l,m in zip([l for l in LN if l['k']=='45.1'],(81,84,77,86,82))];l=[l['t'] for l in LN if l['k']=='45.2'];C(l[-1]+.35,93,.42,.7);C(l[-1]+.55,96,.2,.75)
    a=q(A('11.04'));play(a,Z('11.04'),['F','Bb','C'],.6,.32,None);tune(a,SUGAR,ce,.26);[K(a+.6+k*.35,m,.1,.3,.3+.1*k) for k,m in enumerate((77,81,84,79,86))];zap(pt('45.4')+.15,.03,.4);knock(pt('45.4')+1.2,520,.05,.4,.05)
    a=q(A('11.05'));S(a,(65,69,74),3.2,.32,.8);P(a,38,4,.28);P(a+X,69,2,.28);P(a+2*X,72,2,.28);paper(A('11.05')+.3,.05,.4)
    a=A('11.06');amb(a-.2,pt('46.3')+.2,140,600,.032,.4,.15);amb(pt('46.3'),Z('11.06'),100,300,.010);creak(a+.3,.05,.35,1.1,52);creak(pt('46.3')+.3,.035,.65,1.0,48);P(a+3.6,72,4,.18)
    a=A('11.07');amb(a,Z('11.07')+.05,70,600,.16,.5,.06,[.35,.7,1,.9,.6]);amb(a,Z('11.07'),900,3200,.025,.5,.06);tune(a+.4,[(0,65,2),(2,72,3)],pf,.32);P(a+.4,41,4,.24);P(a+.4,48,4,.2)
    a=A('11.08');[P(a+2+i*.17,m,5,.26) for i,m in enumerate((41,48,57))];tune(a+4,MOT,pf,.36,0,1.35);[P(a+4+o,m,5,.2) for o,m in((4.5,46),(4.6,53),(9,41),(9.1,48))];tune(a+15.2,[(0,65,2),(1.25,72,2),(3,74,1),(3.75,72,4)],pf,.32,0,1.35);[P(a+15.2+i*.14,m,5,.22) for i,m in enumerate((38,45,53))];[P(a+22+i*.24,m,7,.24-.012*i) for i,m in enumerate((41,48,55,57,65,72))];E(a+2,(53,60),14,.10,3,4)
    b=Z('11.09');amb(a-.1,b,160,560,.055,2.5,2.5);amb(a+1,b,2500,6500,.0045,3,2.5)
    for c in range(3):                                                                                              # three crickets, each with its own patience
        per=(.71,.83,.97)[c];f=(4300,4010,4650)[c];t=a+3+c*2.1
        while t<b-1.2:
            n=int(.30*SR);x=np.arange(n)/SR;fade=min(1,(b-1.2-t)/4);put('ambience',t+rng.uniform(-.03,.03),np.sin(2*np.pi*f*x)*(np.sin(2*np.pi*(31+c)*x)>0)*np.hanning(n),.012*fade*(1,.6,.45)[c],(.25,.75,.5)[c]);t+=per*(1 if rng.rand()<.86 else 2)
FN={k:globals()['ch'+k] for k in LOUD}
def render(c):
    global bus,T0,rng
    T0=CT[c]['t0']-1.5;d=CT[c]['t1']-CT[c]['t0']+1.5+TAIL;bus={k:FB(d) for k in STEMS};rng=np.random.RandomState(100+int(c));R.seed(int(c)+7);FN[c]();letters(c)
    for s in SH:
        if s['ch']!=c or s['poc']:continue
        if s['out'] in('thru','iris','travel','ink') and s['id']!='10.02':whoosh(s['t1'],.085 if s['out']!='iris' else .05);pop(s['t1']-.32,300 if s['out']=='ink' else 420,.10,.5,.14)
    x={k:b.x for k,b in bus.items()};x['music_piano']=wow(x['music_piano'],3.0);W={'music_piano':(ROOM,.42),'music_playful':(ROOM,.36),'music_organ':(DOME,.85),'music_strings':(HALL,.8),'music_synth_bass':(HALL,.35),'dialogue_voices':(ROOM,.3),'sfx_foley':(ROOM,.25)};o={}
    for k in STEMS:
        y=x[k]
        if k in W and np.abs(y).max()>0:y=wet(y,*W[k])
        o[k]=(y*G.get(k,1)).astype('float32')
    mu=sum(o[k] for k in STEMS if k.startswith('music'));l=lufs(mu);g=10**((LOUD[c]-l)/20)
    for k in STEMS:
        if k.startswith('music'):o[k]*=g
    lv={k:round(float(lufs(o[k])),1) for k in STEMS};np.save(f'{TMP}/ch{c}.npy',np.stack([o[k] for k in STEMS]).astype('float32'));return c,round(float(l),1),lv
TMP='project/audio/.tmp'
FXG={'dialogue_pencil':.66,'dialogue_voices':1.15,'sfx_foley':1.5,'ambience':1.35}
def main():
    os.makedirs(TMP,exist_ok=True);os.makedirs('project/audio/film_stems',exist_ok=True)
    only=sys.argv[1:] or list(LOUD)
    with ProcessPoolExecutor(5) as ex:
        for r in ex.map(render,sorted(only,key=lambda c:CT[c]['t0']-CT[c]['t1'])):print(*r,flush=True)
    n=int(END*SR);st=np.zeros((len(STEMS),2,n),'float32')
    for c in LOUD:
        y=np.load(f'{TMP}/ch{c}.npy');i=int((CT[c]['t0']-1.5)*SR);e=min(n,i+y.shape[2]);st[:,:,i:e]+=y[:,:,:e-i]*np.array([FXG.get(k,1) for k in STEMS],'float32')[:,None,None]
    # the approved proof of concept: chapter 1 to the first party, and the pull-back from his face
    MAP=dict(music_piano='music_piano',music_playful='music_playful',music_organ='music_organ',music_strings='music_strings',music_synth_bass='music_synth_bass',dialogue_pencil='sfx_pencil',sfx_foley='sfx_foley',ambience='ambience')
    for a,b,t,fi,fo in((0,26.6667,0,.01,.7),(32.6,55.6,A('9.07'),.5,.5)):
        for k,src in MAP.items():
            y,_=sf.read(f'project/audio/stems/poc_{src}.wav',start=int(a*SR),stop=int((b+fo)*SR));y=y.T*.9;y*=env(y.shape[1],fi,fo);i=int(t*SR);st[STEMS.index(k),:,i:i+y.shape[1]]+=y.astype('float32')
    st*=env(n,.02,1.0).astype('float32');mix=st.sum(0);g=10**((-17.5-lufs(mix))/20);st*=g;out=limit(mix.astype('float64')*g,.86);print('mix %.1f LUFS, peak %.2f before limiting %.2f'%(lufs(out),np.abs(out).max(),np.abs(mix*g).max()))
    for i,k in enumerate(STEMS):sf.write(f'project/audio/film_stems/{k}.wav',st[i].T,SR,'PCM_24');print(k,round(float(lufs(st[i])),1))
    sf.write('project/audio/film_mix.wav',out.T.astype('float32'),SR,'PCM_24')
    for c in J['chapters']:
        y=out[:,int(c['t0']*SR):int(c['t1']*SR)];print('ch',c['id'],round(float(lufs(y)),1),'|',' '.join('%.0f'%(20*np.log10(np.sqrt((y[:,j:j+5*SR]**2).mean())+1e-6)) for j in range(0,y.shape[1]-SR,5*SR)))
    import shutil;shutil.rmtree(TMP)
if __name__=='__main__':main()
