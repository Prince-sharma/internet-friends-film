"""Scratch score for the whole-film animatic: nine movements at 72 bpm around F / D minor, each its own stem, laid out from story/storyboard.json.
   Where the animatic uses finished proof-of-concept footage, the finished mix is used too. This is a sketch for timing and mood, not the final score."""
import json,os,sys,numpy as np,soundfile as sf
sys.path.insert(0,os.path.dirname(__file__));from synth import *
J=json.load(open('project/story/storyboard.json'));SH=J['shots'];B=60/72;END=SH[-1]['t1'];rng=np.random.RandomState(11)
rng_i=lambda i:np.random.RandomState(i);S0={s['id']:s for s in SH}
MV={c['id']:Bus(c['t1']-c['t0']+7) for c in J['chapters']};FX=Bus(END+2);CT={c['id']:c for c in J['chapters']}
MOT=[(0,65,1),(1,72,1.5),(2.5,70,.5),(3,69,1),(4,67,1),(5,69,.5),(5.5,72,2.5)];ANS=[(0,65,1),(1,72,1.5),(2.5,74,.5),(3,76,1),(4,74,1),(5,72,3)]
CH={'F':(41,(57,60,65)),'C':(36,(55,60,64)),'Dm':(38,(57,62,65)),'Bb':(34,(58,62,65)),'Gm':(43,(58,62,67)),'Am':(45,(57,60,64)),'F/A':(45,(60,65,69)),'Csus':(36,(55,60,65)),'A':(45,(57,61,64)),'Eb':(39,(58,63,67)),'Dm9':(38,(60,64,65))}
def add(ch,t,y,g=1,p=.5):
    if t>=CT[ch]['t0']-.5 and t<CT[ch]['t1']+3:MV[ch].add(max(0,t-CT[ch]['t0']),y,g,p)
def bars(ch,a,b,prog,fn):
    n=int(round((b-a)/(2*B)))
    for i in range(n):fn(a+i*2*B,CH[prog[i%len(prog)]],i,n)
def tune(ch,t,notes,inst,v=.4,tr=0,st=1,p=.5):
    for o,m,d in notes:add(ch,t+o*B*st,inst(m+tr,d*B*st,v),1,p)
pf=lambda m,d,v:felt(m,round(d*1.25,2),v);ce=lambda m,d,v:bar(m+12,v,'cel');pz=lambda m,d,v:pizz(m,v);ma=lambda m,d,v:bar(m,v,'mar');gl=lambda m,d,v:bar(m+12,v,'glass')
og=lambda m,d,v:organ(m,d,v,.3,.35,.9);st_=lambda m,d,v:strings(m,d,v,.7,1.2,.7)
def play(ch,a,b,prog,den=1.,v=.45,mel=True):      # chapters 2-3: marimba, pizzicato, chip
    def f(t,c,i,n):
        for o,g in((0,1),(1,.7),(1.5,.5)):add(ch,t+o*B,pizz(c[0]+(12 if o==1 else 0),v*1.5*g),1,.36)
        for k in range(8):
            if rng.rand()<den*(.85 if k%2==0 else .5):add(ch,t+k*.25*B,bar(c[1][(0,2,1,2)[k%4]]+(12 if k%3==0 else 0),v*(.8 if k%2==0 else .55),'mar'),.8,.62)
        if mel and i%8<4 and i%2==0:tune(ch,t,[(o,m,d) for o,m,d in(MOT if i%4==0 else ANS) if o<4],ce,v*.8)
        if i%6==4:
            for k in range(3):add(ch,t+(1+k*.25)*B,chip(c[1][k]+24,.08,.3),.5,.3+.2*k)
    bars(ch,a,b,prog,f)
def warm(ch,a,b,prog,v=.32,arp=True,padv=.2,oct=0):   # felt piano + pad
    def f(t,c,i,n):
        add(ch,t,felt(c[0]+12,round(2.6*B,2),v*.85),1,.42)
        for m in c[1][:2]:add(ch,t,pad(m,2.1*B,padv))
        if arp:
            for k,q in enumerate((0,1,2,1)):add(ch,t+(k*.5+.0)*B,felt(c[1][q]+oct,round(1.3*B,2),v*(.75 if k else .9)),1,.5+.06*k)
    bars(ch,a,b,prog,f)
def big(ch,a,b,prog,v=.6,reg=.4,sv=.6,arp=0,bass=True):
    def f(t,c,i,n):
        u=(i+1)/n
        for m in(c[0],c[0]+12,*c[1]):add(ch,t,organ(m,2*B,v*(.35+.65*u),reg*u,.3,.7),.6)
        for m in c[1]:add(ch,t-.1,strings(m+(12 if u>.5 else 0),2.1*B,sv*(.3+.7*u),.7,1.2,.5+.5*u),.55)
        if bass:add(ch,t,sub(c[0]-(12 if c[0]>36 else 0),2*B,.6*u,.4,.6))
        for k in range(8 if arp else 0):add(ch,t+k*.25*B,felt(c[1][(0,1,2,1)[k%4]]+12*(k%2),.9,arp*(.5+.5*u)),1,.4+.2*(k%2))
    bars(ch,a,b,prog,f)
A=lambda i:S0[i]['t0'];Z=lambda i:S0[i]['t1'];q=lambda t:round(t/B)*B
# II
play('2',A('2.02'),A('2.06'),['F','C','Dm','Bb'],.8);add('2',A('2.04')+7,bar(93,.4,'cel'),1,.7)
play('2',A('2.07'),Z('2.16')-2*B if '2.16' in S0 else CT['2']['t1']-2*B,['F','Bb','Gm','C','Dm','Bb','C','F'],1,.42)
# II var
play('3',A('3.01'),A('3.04'),['F','F/A','Bb','C','Dm','Gm','Eb','C'],1.15,.45);warm('3',A('3.04'),A('3.05'),['Dm9','Bb','F','C'],.32);play('3',A('3.05'),A('3.07'),['Dm','Gm'],.4,.34,False);warm('3',q(A('3.07')),CT['3']['t1'],['Bb','C','F','F'],.34)
# III
warm('4',A('4.01'),A('4.05'),['F','Dm','Bb','C','F/A','Bb','Gm','C'],.36);tune('4',A('4.02'),MOT,pf,.42);play('4',A('4.05'),A('4.06'),['F','C','Dm','Bb'],1.2,.4)
warm('4',A('4.06'),A('4.14'),['F','Dm','Bb','C','Am','Bb','Gm','Csus'],.34)
for k,sid in enumerate(('4.06','4.08','4.10','4.12')):tune('4',q(A(sid)),MOT if k%2==0 else ANS,pf if k<3 else ce,.42)
tune('4',q(A('4.12'))+8*B,[(o,m-12 if 0 else m+4 if m<70 else m-3,d) for o,m,d in MOT],pf,.34,p=.65);tune('4',q(A('4.14'))+B,MOT[:4],pf,.36);tune('4',A('4.16')+.8,MOT[4:],pf,.34,p=.3);tune('4',A('4.16')+4.3,[(0,69,1),(1,72,3)],pf,.3,p=.7)
# III deep
warm('5',A('5.01'),A('5.05'),['Dm','Bb','F','C'],.32,padv=.26);warm('5',A('5.05'),A('5.07'),['Dm','Bb','Gm','C'],.3,padv=.34);warm('5',A('5.07'),A('5.08'),['F','Dm9'],.27,arp=False,padv=.12);tune('5',q(A('5.07')),MOT,pf,.36);tune('5',q(A('5.07'))+8*B,ANS,pf,.36)
tune('5',A('5.08')+1,[(0,65,2),(2,72,3),(5,69,4)],pf,.28,p=.35);tune('5',A('5.08')+4,[(0,69,2),(2,77,3)],pf,.24,p=.68);tune('5',q(A('5.09')),MOT,pf,.34)
# IV
warm('6',A('6.01'),A('6.02'),['F','Bb'],.36);warm('6',A('6.03'),A('6.04'),['F','Dm','Bb','C'],.34);[add('6',A('6.03')+i*4*B,st_(m,4*B,.4),.6) for i,m in enumerate((69,74,77))]
tune('6',A('6.04')+.4,[(0,65,1.5),(1.5,72,3)],pf,.32);play('6',A('6.05'),A('6.06'),['Bb','C','Am','Dm'],1,.38,False);tune('6',A('6.05'),[(0,69,.5),(.5,70,.5),(1,72,1),(2,77,1.5),(4,76,1),(5,74,.5),(5.5,72,2),(8,74,1),(9,72,1),(10,69,2)],ce,.4)
big('6',A('6.06'),CT['6']['t1'],['F/A','Gm','Dm','Bb','F'],.62,.3,.6,.42)
# V
warm('7',A('7.01'),A('7.04'),['Dm','Gm','Bb','A'],.3,padv=.3);t=A('7.03')+3
for k in range(6):n=int(3.5*SR);x=np.arange(n)/SR;f=hz(62+12*(k%2))*2**(-x/3.5*.9);add('7',t+k*1.4,np.sin(2*np.pi*np.cumsum(f)/SR)*np.hanning(n)*.035)
big('7',A('7.04'),A('7.05'),['Dm','Eb','Dm','Eb'],.4,.2,.3);warm('7',A('7.05'),A('7.09'),['Dm','Bb','Gm','A'],.3);big('7',A('7.09'),Z('7.09'),['Dm','Bb','Eb','Gm','A'],.75,.8,.8)
for k in range(int((Z('7.10')-A('7.10'))/B*4)):add('7',A('7.10')+k*B/4,felt((50,57,62,57)[k%4],.5,.32),1,.5)
a,b=A('7.11'),Z('7.11')
for k in range(int((b-a)/B*8)):r=rng.rand();n=(60,62,65,67,69,72,74,77)[rng.randint(8)];add('7',a+k*B/8,(bar(n+12,.35,'cel') if r<.3 else pizz(n,.45) if r<.6 else chip(n+12,.06,.28) if r<.8 else bar(n,.45,'mar')),.8,rng.uniform(.1,.9))
tune('7',A('7.13')+2,[(0,65,3),(3.5,72,5)],pf,.3);warm('7',A('7.14'),CT['7']['t1'],['Dm9','Gm','Bb','Csus'],.28)
# VI
def loop(ch,a,b,ms,v,inst=gl,step=.5):
    for k in range(int((b-a)/B/step)):add(ch,a+k*B*step,inst(ms[k%len(ms)],step*B,v),1,.5)
[add('8',A('8.02')+k*B*1.5,gl(m,1,.3)) for k,m in enumerate((65,72,72))];loop('8',A('8.03'),Z('8.03'),(72,),.07,gl,.25)
warm('8',A('8.05'),A('8.11'),['Bb','F','Gm','Dm'],.28,padv=.16);loop('8',A('8.05'),A('8.06'),(69,69,69,69),.16,pf,.5);tune('8',q(A('8.07')),MOT,pf,.36);[add('8',q(A('8.08'))+k*B*.5,bar(77 if k%3 else 84,.22,'cel')) for k in range(12)]
[add('8',A('8.11'),pad(m,Z('8.11')-A('8.11'),.3)) for m in(41,48)];loop('8',A('8.12'),A('8.13'),(65,69,72,69,67,70,74,70),.24,gl,.5);warm('8',A('8.14'),A('8.15'),['F','Dm','Bb','Csus'],.28);[add('8',A('8.14')+i*4*B,st_(m-.18,4*B,.3),.6) for i,m in enumerate((69,74,77))];loop('8',A('8.15'),Z('8.15'),(69,74,77,77.3),.24,gl,.5)
for k,m in enumerate((65,72,69)):add('8',A('8.16')+1.5+k*4.6,felt(m,3,.34),1,.25+.25*k)
# VII
for a,b,tr,v in((A('9.01'),A('9.02'),0,.2),(A('9.02'),A('9.04'),0,.24),(A('9.04'),A('9.05'),0,.24),(A('9.05'),A('9.06'),1,.26)):
    def f(t,c,i,n,tr=tr,v=v):
        for m in c[1]:add('9',t,bar(m+12+tr,v,'glass'),.8,.5);add('9',t,pad(m+tr,2*B,.22))
    bars('9',a,b,['F','Dm','Bb'],f)
tune('9',q(A('9.04')),MOT[:4],ce,.3,2);add('9',A('9.06')+.2,bar(89,.4,'glass'))
# VIII
[add('10',A('10.01')+1.2+k*.5,felt(m,1.6,.28)) for k,m in enumerate((74,81))];big('10',A('10.02'),A('10.03'),['Dm','Bb','F','C'],.4,.2,.4,.4)
[add('10',A('10.03')+.6+k*2.5,felt(m,4,.36)) for k,m in enumerate((65,72,70,69))];[add('10',A('10.03')+.6+k*2.5,pad(m,8-k*2,.2)) for k,m in enumerate((53,57,60))]
warm('10',q(A('10.04')),A('10.08'),['F','Bb','F/A','C','Dm','Bb','Gm','C'],.32);tune('10',q(A('10.05')),MOT,pf,.36);tune('10',q(A('10.06')),ANS,pf,.36);tune('10',q(A('10.07')),MOT,ce,.3)
[add('10',A('10.09'),organ(m,Z('10.09')-A('10.09')+.6,.5,.4,.25,.9),.7) for m in(41,48,57,60,65)];warm('10',A('10.10'),A('10.11'),['Bb','C','Dm','Bb'],.32);[add('10',A('10.11'),organ(m,Z('10.11')-A('10.11')-2,.35,.3,2.5,.4),.6) for m in(36,48,55,58,64)]
warm('10',A('10.12'),A('10.13'),['F','Bb','Dm','C'],.34);big('10',A('10.13'),CT['10']['t1'],['Bb','F/A','Gm','Dm','Bb','F'],.6,.3,.7,.45,False);tune('10',A('10.14'),MOT,st_,.6,0,1)
# IX
tune('11',A('11.01')+1,[(0,65,2),(2,72,4)],pf,.3);warm('11',A('11.02'),A('11.04'),['F','C','Dm','Bb'],.32);[add('11',A('11.02')+1+k*1.0,bar(m,.32,'cel')) for k,m in enumerate((81,84,77,86,82))];add('11',A('11.03')+6.5,bar(93,.4,'cel'),1,.7)
play('11',A('11.04'),A('11.05'),['F','Bb','C'],.7,.32,False);warm('11',A('11.05'),A('11.06'),['Dm','Bb'],.3);[add('11',A('11.05'),st_(m,3.5,.3),.6) for m in(65,69)];tune('11',A('11.07'),[(0,65,2),(2,72,3)],pf,.28)
a=A('11.08');[add('11',a+1.2+i*.14,felt(m,5,.26)) for i,m in enumerate((41,48,57))];tune('11',a+3,[(o,m,d*1.6) for o,m,d in MOT],pf,.36,0,1.25);[add('11',a+12+i*.14,felt(m,5,.24)) for i,m in enumerate((38,45,53))];tune('11',a+13.2,[(0,65,2),(1.25,72,2),(3,74,1),(3.75,72,4)],pf,.32,0,1.25);[add('11',a+19.5+i*.2,felt(m,6,.24-.01*i)) for i,m in enumerate((41,48,55,57,65,72))]
# ---- effects worth timing in a rough cut
def nz(d,lo,hi,a=.01,r=.05):return filt(rng.randn(int(d*SR)),'band',[lo,hi])*env(int(d*SR),a,r)
def thing(t,k):
    if k=='pop':x=np.arange(int(.1*SR))/SR;FX.add(t,np.sin(2*np.pi*(420*x+300*x*x*9))*np.exp(-x/.025),.12)
    if k=='whoosh':FX.add(t-.45,nz(.9,250,3000,.45,.42),.07)
    if k=='crash':FX.add(t,nz(.8,400,8000,.001,.78)*np.exp(-np.arange(int(.8*SR))/SR/.15),.4);FX.add(t,sub(33,.6,.9,.004,.5),.6)
for s in SH:
    if s['poc']:continue
    if s['out'] in('thru','iris','travel','ink'):thing(s['t1'],'whoosh');thing(s['t1']+.1,'pop')
    n=int((s['t1']-s['t0'])*min(5,s['words']/(s['t1']-s['t0'])*1.6))
    for k in range(n if s['words'] else 0):FX.add(s['t0']+.4+(s['t1']-s['t0']-1.4)*k/max(1,n),nz(rng.uniform(.03,.07),1200,7000,.012,.03),.045*rng.uniform(.5,1))
thing(A('10.08')+2.2,'crash')
def noise(a,b,lo,hi,g,fade=.6):
    n=int((b-a)*SR);y=np.stack([filt(rng.randn(n),'band',[lo,hi]) for _ in'lr'])*env(n,fade,fade);FX.add(a,y,g)
noise(A('10.02'),Z('10.03'),500,6000,.035);noise(A('10.13'),Z('10.14'),500,6000,.02);noise(A('11.01'),Z('11.01'),300,2500,.03);noise(A('11.07'),Z('11.07'),90,700,.10);noise(A('11.08'),Z('11.09'),160,560,.05,2);noise(A('8.16'),Z('8.16'),300,1800,.03);noise(A('4.15'),Z('4.15')-1.8,100,500,.05,1.2);noise(A('6.03'),Z('6.04'),2500,6000,.012,1)
for k in range(44):                                                                 # crickets, synthesised
    t=A('11.08')+3+k*.72+rng.uniform(-.05,.05);x=np.arange(int(.32*SR))/SR;FX.add(t,np.sin(2*np.pi*4300*x)*(np.sin(2*np.pi*31*x)>0)*np.hanning(len(x)),.012,.3+.4*(k%2))
if __name__=='__main__':
    n=int(END*SR);mix=np.zeros((2,n));os.makedirs('project/audio/animatic_stems',exist_ok=True);pk={}
    for c in J['chapters']:
        if c['id']=='1':continue
        x=wet(MV[c['id']].x,HALL,.5);L=lufs(x) if np.abs(x).max()>1e-4 else -60;pk[c['id']]=x;t=int(c['t0']*SR);m=min(x.shape[1],n-t);mix[:,t:t+m]+=x[:,:m]
    g=10**((-20-lufs(mix))/20);mix*=g;fx=FX.x[:,:n]*1.6;mix+=fx
    for k,x in pk.items():sf.write(f"project/audio/animatic_stems/movement_{int(k):02d}.wav",(x*g).T.astype('float32'),SR,'PCM_16')
    sf.write('project/audio/animatic_stems/effects.wav',fx.T.astype('float32'),SR,'PCM_16')
    P,_=sf.read('project/audio/poc_mix.wav');P=P.T
    for s in SH:
        if s['poc'] and(s['id'] in('1.01','9.07') or s['id']=='2.01'):
            a=s['poc'][0];b=max(z['poc'][1] for z in SH if z['poc'] and z['poc'][0]>=a and z['poc'][1]<=(27.2 if a<30 else 60)) if s['id']!='2.01' else 0
            if not b:continue
            r=.6;y=P[:,int(a*SR):int((b+r)*SR)]*.8;y=y*env(y.shape[1],.02 if a==0 else .25,r);t=int(s['t0']*SR);mix[:,t:t+y.shape[1]]+=y[:,:n-t]
    mix*=env(n,.02,1.5);mix=limit(mix*10**((-19-lufs(mix))/20));sf.write('project/audio/animatic_mix.wav',mix.T.astype('float32'),SR,'PCM_16')
    print('%.1f LUFS'%lufs(mix));e=[20*np.log10(np.sqrt((mix[:,int(t*SR):int((t+10)*SR)]**2).mean())+1e-6) for t in range(0,int(END),10)];print(' '.join('%.0f'%v for v in e))
