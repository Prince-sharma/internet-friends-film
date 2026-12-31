"""Score + Foley for the proof of concept, cut to timing/poc.json. Writes one WAV per stem and the mix."""
import json,os,sys,numpy as np,soundfile as sf
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);os.chdir(os.path.dirname(HERE));from synth import *
J=json.load(open('timing/poc.json'));T=J['T'];D=T['dur'];B=60/72;b=lambda x:x*B
rng=np.random.RandomState(7)
piano,play,orgs,strg,elec=[Bus(D+4) for _ in range(5)];fol,atm,ink=[Bus(D+4) for _ in range(3)]
hum=lambda:rng.uniform(-.012,.012)
P=lambda bt,m,d,v,g=1:piano.add(b(bt)+max(0,hum()),felt(m,round(d*B,2),round(v,2)),g,.38+.24*(m-48)/40)
# ---- I. nostalgia (bars 1-3). The motif: a rising fifth, a small step down, home.
for bt,ms,v in[(0,(41,48,57),.34),(4,(38,45,53),.32),(8,(34,41,50),.32),(10,(36,43,52),.3)]:
    for i,m in enumerate(ms):P(bt+i*.5,m,4-i*.5 if bt<8 else 2-i*.3,v-.03*i)
MOTQ=[(1,65,1,.42),(2,72,1.5,.5),(3.5,70,.5,.38),(4,69,1.5,.44),(5.5,67,.5,.34),(6,69,.5,.36),(6.5,72,1.8,.46)];MOTA=[(8,65,1,.4),(9,72,1,.46),(10,74,.5,.44),(10.5,72,1.4,.38)]
for q in MOTQ+MOTA:P(*q)
for bt,ms in[(0,(53,60)),(4,(53,57)),(8,(50,58)),(10,(48,55))]:
    for m in ms:elec.add(b(bt),pad(m,b(4 if bt<8 else 2.2),.34))
# ---- the line is busy: only a held breath under the modem
for m in(48,53,55):elec.add(10.1,pad(m,3.0,.24,1.2,1.2))
P(15,48,2,.26)
# ---- II. the screen opens (13.3 - 18.33)
elec.add(13.5,sub(29,4.4,.75,1.6,.5))
for k,(m,t0) in enumerate([(41,13.9),(48,14.4),(53,14.9),(57,15.6),(60,16.2),(64,16.8),(67,17.2),(72,17.5)]):
    y=pad(m,18.33-t0,.42+.05*k,1.3,.35);elec.add(t0,y*curve(y.shape[1],[(0,.5),(18.33-t0,1.35)]))
for i,bt in enumerate(np.arange(18,22,.5)):P(bt,[53,60,64,67,72,76,79,84][i],1.2,.2+.03*i)
# ---- III. WHEEE (beat 22 = 18.33 s .. beat 34 = 28.33 s)
Z=22;CH=[(41,(60,65,69)),(40,(60,64,67)),(38,(57,62,65)),(34,(58,62,65)),(45,(60,65,69)),(36,(58,60,64))]
play.add(b(Z)+.04,bar(96,.5,'cel'),1,.5);play.add(b(Z)+.12,bar(89,.35,'cel'),1,.6)
for c,(bs,tr) in enumerate(CH):
    s=Z+c*2
    for k,(o,v) in enumerate([(0,.95),(1,.7),(1.5,.55)]):play.add(b(s+o),pizz(bs+(12 if o==1 else 0),v),1,.36)
    for k in range(8):
        if c==0 and k<4:continue
        n=tr[(0,2,1,2,0,1,2,1)[k]]+(0 if k%3 else 12);play.add(b(s+k*.25)+abs(hum())*.4,bar(n,(.5 if k%2==0 else .32),'mar'),.9,.62)
    if c>=2:
        for k in(1,3,5):play.add(b(s+k*.5-.25),chip(tr[k%3]+24,.09,.42),.55,.25+.5*(k%2))
HOP=[(1.5,77,.25),(1.75,79,.25),(2,84,.75),(2.75,82,.25),(3,81,.5),(3.5,79,.25),(3.75,81,.25),(4,84,1),(5.25,86,.25),(5.5,84,.5),(6,77,.5),(6.5,84,.75),(7.25,86,.25),(7.5,88,.5),(8,86,.5),(8.5,84,.5),(9,81,.5),(9.5,84,.5),(10,82,.5),(10.5,79,.5),(11,76,.5),(11.5,79,.4)]
for o,m,d in HOP:play.add(b(Z+o),bar(m,.62,'cel'),1,.52);play.add(b(Z+o)+.004,pizz(m-12,.34),.8,.42)
for c in range(6):
    for m in CH[c][1][:2]:elec.add(b(Z+c*2),pad(m,b(2),.2,.3,.5))
# ---- IV. they go quiet, one by one
for i,(o,m,v) in enumerate([(0,84,.42),(1,77,.36),(2.1,84,.27),(3.4,77,.2)]):play.add(b(34+o),bar(m,v,'cel'),1,.5)
P(34,50,3,.28);P(34.02,57,3,.22);P(38.8,69,3,.24)
# ---- V. how many there are (beat 41 = 34.2 s .. beat 60 = 50 s)
def O(bt,ms,d,v,reg,a=.5,r=.9):
    for m in ms:orgs.add(b(bt),organ(m,b(d),v,reg,a,r))
def S(bt,ms,d,v,br=1,a=1.1,r=1.2):
    for m in ms:strg.add(b(bt),strings(m,b(d),v,a,r,br))
O(41,(38,45),4,.5,.05,2.2);O(44.8,(34,46,53),4.3,.55,.12,1.1);elec.add(b(44.8),sub(34,b(4.2),.45,1.6,1))
ARP=[(45,(58,62,65,69),4,.24),(49,(57,60,65,72),2,.32),(51,(55,58,62,70),2,.38),(53,(57,62,65,74),2,.45),(55,(58,62,65,77),2,.52),(57,(60,64,67,79),1.5,.58),(58.5,(60,65,67,81),1.5,.64)]
for bt,ch,d,v in ARP:
    st=.25;n=int(d/st)
    for k in range(n):
        m=ch[(0,1,2,3,2,1,2,1)[k%8]];P(bt+k*st,m,.8,v*(1.12 if k%4==0 else .82))
        if bt>=53:P(bt+k*st,m+12,.6,v*.5*(1.1 if k%4==0 else .8),.8)
BIG=[(49,(41,45,53,60),2,.7,.25,41),(51,(43,46,55,62),2,.78,.4,43),(53,(38,50,57,62,65),2,.86,.6,38),(55,(34,46,58,62,65),2,.95,.8,34),(57,(36,48,60,64,67),1.5,1.05,1.0,36),(58.5,(36,48,60,65,67,72),1.5,1.18,1.2,36)]
for bt,ms,d,v,rg,s0 in BIG:
    last=bt==58.5;O(bt,ms,d-(0 if not last else .02),v*.82,rg,.22,.35 if not last else .03);O(bt,(ms[0]-12,),d,v*.7,.1,.3,.03 if last else .5)
    S(bt-.15,ms[-3:],d+.1,v*.62,.6+rg*.5,.7,.04 if last else 1.0);elec.add(b(bt),sub(s0-(12 if s0>36 else 0),b(d),v*.85,.4,.04 if last else .7))
for bt,m,d,v in[(49,65,1,.5),(50,72,1.75,.62),(51.75,70,.75,.6),(52.5,69,1.4,.66),(53.9,67,.6,.7),(54.5,69,.5,.74),(55,77,2,.86),(57,79,1.5,.95),(58.5,84,1.5,1.05)]:
    last=bt==58.5;O(bt,(m,m+12) if bt>=55 else(m,),d,v*.55,.7,.12,.03 if last else .3);S(bt-.08,(m,m+12) if bt>=53 else(m,),d,v*.75,1.1,.35,.04 if last else .5)
# ---- VI. after
for o,m,v in[(63.9,65,.3),(65,72,.36),(66.6,70,.26)]:P(o,m,3.5,v)
for i,(m,v) in enumerate([(41,.3),(48,.26),(55,.24),(57,.26),(65,.3),(72,.24)]):P(68.35+i*.16,m,5,v)
# ================= Foley =================
def nz(d,lo,hi,a=.01,r=.05,o=2):
    n=int(d*SR);return filt(rng.randn(n),'band',[lo,hi],o)*env(n,a,r)
def scratch(t0,t1,n,g=.2,p=.5): # a pencil: one stroke per letter part
    for k in range(int(n*1.7)):
        d=rng.uniform(.035,.085);c=rng.uniform(1700,3600);y=nz(d,c*.55,min(11000,c*2.4),.012,.03);y*=1+.6*np.sin(2*np.pi*rng.uniform(55,95)*np.arange(len(y))/SR);ink.add(t0+(t1-t0)*k/(n*1.7),y,g*rng.uniform(.5,1),p)
def tone(f0,f1,d,a=.005,r=.02,h=(1,)):
    n=int(d*SR);f=np.linspace(f0,f1,n) if not callable(f0) else f0(np.arange(n)/SR);ph=2*np.pi*np.cumsum(f)/SR;return sum(g*np.sin(ph*(i+1)) for i,g in enumerate(h))*env(n,a,r)
def pop(t,f,g=.3,p=.5,d=.09):
    n=int(d*SR);x=np.arange(n)/SR;fol.add(t,np.sin(2*np.pi*(f*x+f*.9*np.log1p(x*38)/38*2))*np.exp(-x/(d*.28))*(1-np.exp(-x/.0015)),g,p)
def click(t,g=.25,p=.45,f=2600):
    fol.add(t,nz(.018,f*.6,min(12000,f*2.2),.0006,.014),g,p);fol.add(t+.002,nz(.03,220,700,.001,.025),g*.5,p)
def knock(t,f=130,g=.3,p=.5,d=.12):
    n=int(d*SR);x=np.arange(n)/SR;fol.add(t,np.sin(2*np.pi*f*x*(1-.6*x))*np.exp(-x/(d*.3))+nz(d,300,1400,.001,d*.8)[:n]*.25*np.exp(-x/.02),g,p)
scratch(T['mom'],T['momEnd'],14,.17,.42);scratch(T['okay'],T['okayEnd'],22,.14,.66);scratch(T['need'],T['needEnd'],15,.14,.66)
knock(T['okay']-.16,240,.05,.8,.2)
fol.add(6.3,nz(.12,400,1500,.04,.07),.05,.45);knock(6.6,95,.22,.45)                      # he hops
for k in range(6):knock(T['walk']+.12+k*.283,105+rng.uniform(-12,12),.2*(.55 if 2<=k<=4 else 1),.52-.07*k,.1)
n=int(.5*SR);x=np.arange(n)/SR;fol.add(T['chair'],filt(np.sign(np.sin(2*np.pi*np.cumsum(74+22*np.sin(2*np.pi*1.7*x)+rng.randn(n)*5)/SR))*(.6+.4*rng.rand(n)),'band',[240,1500])*env(n,.05,.12),.075,.36) # chair on floor
knock(T['sit']-.06,82,.3,.38,.2);fol.add(T['sit'],tone(410,350,.13,.02,.08,(1,.5,.3)),.018,.38)
for k in range(5):click(T['keys']+.02+k*.085+rng.uniform(-.012,.012),.24,.42)
# modem (original synthesis of the familiar negotiation)
m0,m1,m2=T['modem'];ph=lambda y:filt(y,'band',[320,3300],3)
for t0,d,f in((m0,.13,(697,1209)),(m0+.17,.12,(770,1336)),(m0+.33,.19,(852,1477))):fol.add(t0,ph(tone(f[0],f[0],d)+tone(f[1],f[1],d)),.10,.56)
fol.add(m1,ph(tone(2100,2100,.26)),.10,.56);fol.add(m1+.27,ph(tone(lambda x:1300-260*x+60*np.sin(2*np.pi*14*x),0,.33,.01,.03,(1,.25))),.12,.56)
d=T['modemEnd']-m2+.08;n=int(d*SR);x=np.arange(n)/SR;q=rng.choice([-1,1],size=n//20+2).repeat(20)[:n];y=filt(rng.randn(n),'band',[700,2900])*.8+filt(q*np.sin(2*np.pi*1800*x),'band',[600,3000])*.9;y*=1+.35*np.sin(2*np.pi*7*x);fol.add(m2,ph(y)*env(n,.02,.14),.085,.56)
for i,mm in enumerate((72,77,81)):fol.add(T['welcome']+i*.07,bar(mm,.5,'glass'),.5,.56)
scratch(m0,T['modemEnd'],16,.05,.5)
# night / CRT / dolly
d=1.9;n=int(d*SR);y=filt(rng.randn(n),'low',420)*curve(n,[(0,0),(1.0,1),(1.55,.5),(1.9,0)]);atm.add(T['ink']-.15,np.stack([y,np.roll(y,700)]),.5)
fol.add(T['inkEnd']-.12,tone(92,44,.55,.003,.5,(1,.4)),.34);fol.add(T['inkEnd']-.12,nz(.5,2500,9000,.003,.45)*np.exp(-np.arange(int(.5*SR))/SR/.09),.09)
d=T['white']-T['inkEnd']+.3;n=int(d*SR);x=np.arange(n)/SR;y=sum(np.sin(2*np.pi*60*k*x+k)*g for k,g in((1,.5),(2,1),(3,.25),(4,.45),(6,.2),(8,.12)))+filt(rng.randn(n),'band',[3000,7000])*.10
atm.add(T['inkEnd']-.1,np.stack([y,np.roll(y,300)])*curve(n,[(0,0),(.2,.35),(d-.5,1),(d-.1,.0)]),.055)
d=2.3;n=int(d*SR);y=nz(d,300,5200,1.9,.18);atm.add(T['white']-2.12,np.stack([y,-np.roll(y,900)])*curve(n,[(0,0),(1.4,.25),(2.12,1),(2.3,0)]),.10)
# flight: air moving at the speed he moves
sp=np.array(J['speed']);n=int((T['rest']-T['fly']+.5)*SR);v=np.interp(np.arange(n)/SR+T['fly'],sp[:,0],sp[:,1])/900;w=rng.randn(n);air=sum(filt(w,'band',[lo,hi])*np.exp(-((v-c)/.33)**2) for lo,hi,c in((180,520,.15),(420,1100,.5),(900,2300,.95)))*np.minimum(1,v*1.5);pn=.5+.3*np.sin(np.arange(n)/SR*1.3)
atm.add(T['fly'],np.stack([air*np.sqrt(1-pn),air*np.sqrt(pn)]),.20)
pop(T['dot']+.05,420,.5,.5,.14);scratch(T['whee'],T['whee']+.32,6,.12,.5)
gl=[65,67,69,70,72,74,76,77,79,81,84,86];[play.add(20.45+i*.055,bar(m,.26+.012*i,'cel'),.8,.3+.03*i) for i,m in enumerate(gl)]
fol.add(T['whee']-.02,tone(lambda x:520+620*np.sin(np.pi*np.minimum(1,x/.62))**1.2+9*np.sin(2*np.pi*6*x),0,.7,.05,.2,(1,.12)),.055,.5)
for i in range(10):
    t=19.75+i*.28;pop(t,rng.choice([523,587,698,784,880]),.07,rng.uniform(.15,.85))                       # others arriving
for k in range(26):
    t=24.3+rng.rand()*2.6;pop(t,rng.choice([349,392,440,523,587,698]),rng.uniform(.05,.12),.62-.12*(t-24.3)/2.6+rng.uniform(-.12,.12),.07) # a room that notices him
for i in range(10):pop(T['fade']-.24+i*.16,[880,784,698,587,523,440,392,349,294,262][i],.26-.012*i,[.2,.75,.35,.85,.5,.15,.7,.4,.8,.5][i],.11)  # and leaving
d=T['pull1']-30.2+3;n=int(d*SR);y=filt(rng.randn(n),'band',[110,260])+.12*filt(rng.randn(n),'band',[1500,4000]);atm.add(30.2,np.stack([y,np.roll(y,2000)])*curve(n,[(0,0),(1.2,1),(d-1.5,1),(d,0)]),.045)  # room tone, a laptop fan
scratch(T['face']+.5,T['faceEnd']+.5,4,.10,.52)
# the crowd: every one of them says something; together they say nothing
PEN=[58,60,62,65,67,69,72,74,77,79,81,84];t=36.0
while t<49.95:
    u=(t-36)/14;rate=2+260*u**3.1;g=.075*(1-.72*u);m=PEN[rng.randint(len(PEN))]+(12 if rng.rand()<.35 else 0);dd=rng.uniform(.025,.07);y=tone(hz(m)*rng.uniform(.985,1.015),hz(m)*rng.uniform(.94,1.08),dd,.004,.02,(1,.35,.15));fol.add(t,y,g*rng.uniform(.5,1),rng.uniform(.03,.97));t+=rng.exponential(1/rate)
n=int((57.3-43)*SR);L=filt(rng.randn(n),'band',[500,7800],1);Q=filt(rng.randn(n),'band',[500,7800],1);c=curve(n,[(0,0),(3,.10),(5.4,.5),(6.95,1),(7.0,.20),(9,.15),(12.5,.12),(14.2,0)]);atm.add(43,np.stack([L,Q])*c,.085)
n=int(8*SR);y=filt(rng.randn(n),'low',85,3)*curve(n,[(0,0),(4,.35),(7,1),(7.02,0),(8,0)]);atm.add(43,y,2.1)
n=int(8*SR);L=filt(rng.randn(n),'band',[160,520]);Q=filt(rng.randn(n),'band',[170,560]);c=curve(n,[(0,.0),(.5,.9),(3,.7),(6,.5),(8,0)])*(1+.4*np.sin(2*np.pi*.21*np.arange(n)/SR));atm.add(50,np.stack([L,Q])*c,.05)
fol.add(T['notf']-.02,nz(.2,300,900,.06,.12),.03);scratch(T['notf'],T['notfEnd'],20,.17,.54);scratch(T['miss'],T['missEnd'],15,.19,.5);scratch(T['credit'],T['credit']+1.4,46,.06,.5)
# tape
n=int(D*SR);y=filt(rng.randn(n),'band',[900,8000],1)*curve(n,[(0,1),(12.5,1),(14,0),(52.5,0),(54,.6),(58,.6),(60,0)]);atm.add(0,np.stack([y,np.roll(y,4000)]),.0075)
# ================= buses =================
nn=int(D*SR);cut=lambda x:x[:,:nn]
piano.x=wow(piano.x,3.2)
near=curve(piano.n,[(0,1),(33.5,1),(40,.35),(64,.35)])
st={'music_piano':wet(piano.x*near,ROOM,.42)+wet(piano.x*(1-near),HALL,.75),'music_playful':wet(play.x,ROOM,.34),'music_organ':wet(orgs.x,DOME,1.05),'music_strings':wet(strg.x,DOME,.85),'music_synth_bass':wet(elec.x,HALL,.35),
    'sfx_foley':fol.x+0,'sfx_pencil':ink.x,'ambience':atm.x}
far=curve(fol.n,[(0,0),(38,0),(46,.5),(50,.7),(64,.7)]);st['sfx_foley']=wet(st['sfx_foley'],ROOM,.22)+wet(fol.x*far,HALL,.5)-fol.x*far
G={'music_piano':1.0,'music_playful':.62,'music_organ':.62,'music_strings':.60,'music_synth_bass':.85,'sfx_foley':2.1,'sfx_pencil':1.5,'ambience':1.7}
if __name__=='__main__':
    st={k:cut(v)*G[k] for k,v in st.items()};mix=sum(st.values());f=env(nn,.05,.35);g=10**((-17-lufs(mix))/20);m=mix*f*g
    print('peak',np.abs(m).max());os.makedirs('audio/stems',exist_ok=True)
    out=limit(m)
    for k,v in st.items():v=v*f*g;sf.write(f'audio/stems/poc_{k}.wav',v.T,SR,'PCM_24');print(k,round(lufs(v),1),round(float(np.abs(v).max()),2))
    sf.write('audio/poc_mix.wav',out.T,SR,'PCM_24');print('mix',lufs(out))
    e=[np.sqrt((out[:,int(t*SR):int((t+1)*SR)]**2).mean()) for t in range(60)];print(' '.join(f'{20*np.log10(v+1e-6):.0f}' for v in e))
    import itertools
    for k,v in st.items():print(k[:14].ljust(15),' '.join(f'{20*np.log10(np.sqrt((v[:,int(t*SR):int((t+2)*SR)]**2).mean())*g+1e-6):4.0f}' for t in range(0,60,3)))
