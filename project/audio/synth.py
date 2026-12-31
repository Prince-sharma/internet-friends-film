"""Small physical/additive synthesiser. Everything is generated; no samples, no quoted melodies."""
import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve,lfilter
SR=48000
R=np.random.RandomState(3338)
hz=lambda m:440*2**((m-69)/12)
def filt(x,kind,f,o=2):
    f=np.clip(np.atleast_1d(f)/(SR/2),1e-5,.99); return sosfilt(butter(o,f if len(f)>1 else f[0],kind,output='sos'),x)
def env(n,a,r):
    e=np.ones(n);A=max(1,int(a*SR));Q=max(1,int(r*SR));A=min(A,n);Q=min(Q,n);e[:A]*=np.sin(np.linspace(0,np.pi/2,A))**2;e[-Q:]*=np.cos(np.linspace(0,np.pi/2,Q))**2;return e
_c={}
def memo(f):
    def g(*a):
        k=(f.__name__,*a)
        if k not in _c:_c[k]=f(*a)
        return _c[k]
    return g
@memo
def felt(m,d,v):
    f=hz(m);tail=.35;n=int((d+tail)*SR);t=np.arange(n)/SR;y=np.zeros(n);B=.00035*(f/262)**.9
    for k in range(1,15):
        fk=f*k*np.sqrt(1+B*k*k)
        if fk>9000:break
        a=np.exp(-(k-1)*(.95-.42*v))*(1 if k!=7 else .3);tau=4.6*(262/f)**.55/(1+.42*(k-1))
        for dt,ph in((1.00022,0),(.99981,1.1)): y+=a*.5*np.sin(2*np.pi*fk*dt*t+ph*k)*(.72*np.exp(-t/(tau*.35))+.28*np.exp(-t/tau))
    y*=1-np.exp(-t/.0045)
    h=filt(R.randn(n),'band',[90,520])*np.exp(-t/.022)*.5+filt(R.randn(n),'band',[900,2400])*np.exp(-t/.007)*.05
    y=filt(y+h*(.35+.5*v),'low',1500+2600*v,1); e=np.ones(n);q=int(d*SR);e[q:]=np.exp(-(t[q:]-d)/.09);return y*e*v*.5
@memo
def bar(m,v,kind):
    f=hz(m);P={'cel':([1,2,4.02,6.7],[1,.10,.20,.05],[1.5,.8,.35,.1]),'mar':([1,3.93,9.4],[1,.22,.06],[.42,.1,.04]),'glass':([1,2.0,3.01,5.4],[1,.2,.1,.04],[3.2,1.6,.9,.3])}[kind];n=int(P[2][0]*4*SR);t=np.arange(n)/SR;s=(523/f)**.5
    y=sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t/(d*s)) for r,a,d in zip(*P));y*=1-np.exp(-t/.0012);y+=filt(R.randn(n),'band',[700,3500])*np.exp(-t/.004)*(.12 if kind=='mar' else .04);return y*v*.4*env(n,.0005,.05)
@memo
def pizz(m,v):
    f=hz(m);N=int(round(SR/f-.5));n=int(1.1*SR);b=filt(R.uniform(-1,1,N*3),'low',2600)[-N:];b-=b.mean();x=np.zeros(n);x[:N]=b
    a=np.zeros(N+2);a[0]=1;g=.9925 if m<60 else .987;a[N]=-g*.5;a[N+1]=-g*.5;y=lfilter([1],a,x);t=np.arange(n)/SR
    y=filt(y,'low',3200,1);y+=filt(y,'band',[180,420])*.8;y+=filt(R.randn(n),'band',[300,1800])*np.exp(-t/.006)*.1;return y/np.abs(y).max()*v*.5*env(n,.0008,.2)
@memo
def chip(m,d,v):
    f=hz(m);n=int((d+.05)*SR);t=np.arange(n)/SR;y=sum(np.sin(2*np.pi*f*k*t)/k for k in range(1,16,2) if f*k<7000);return y*np.exp(-t/(d*.6))*env(n,.002,.04)*v*.16
def organ(m,d,v,reg=1.0,att=.25,rel=.6):
    f=hz(m);n=int((d+rel)*SR);t=np.arange(n)/SR;L=np.zeros(n);Q=np.zeros(n)
    ranks=[(.5,.55*min(1,reg*1.2)),(1,1),(2,.55*reg),(3,.22*reg**1.5),(4,.32*reg**1.7),(6,.10*reg**2.2),(8,.10*reg**2.5)]
    for i,(r,a) in enumerate(ranks):
        if a<.01 or f*r>7000:continue
        det=1+R.uniform(-.0009,.0009);y=np.zeros(n)
        for k in range(1,7):
            if f*r*k>8000:break
            y+=np.sin(2*np.pi*f*r*k*det*t+R.rand()*6.28)*(.42**(k-1))*(1+.03*np.sin(2*np.pi*(.3+.13*i)*t+i))
        e=env(n,att*(1+.4/r),rel);p=.5+.33*np.sin(i*2.1+m);L+=y*a*e*np.sqrt(1-p);Q+=y*a*e*np.sqrt(p)
    ch=filt(R.randn(n),'band',[min(6000,f*2),min(9000,f*4+300)])*env(n,.05,rel)*.012;return np.stack([L+ch,Q-ch])*v*.13
def strings(m,d,v,att=.9,rel=1.4,bright=1.0):
    f=hz(m);n=int((d+rel)*SR);t=np.arange(n)/SR;L=np.zeros(n);Q=np.zeros(n)
    for i in range(5):
        vb=1+.0022*np.sin(2*np.pi*(4.7+.35*i)*t+i*1.7)*np.minimum(1,t/1.6);ph=np.cumsum(f*(1+R.uniform(-.0035,.0035))*vb)/SR*2*np.pi+R.rand()*6.28;y=np.zeros(n)
        for k in range(1,18):
            if f*k>6500:break
            y+=np.sin(ph*k)/k*np.exp(-(f*k/(1500*bright+300))**1.1)
        p=.12+.19*i;L+=y*np.sqrt(1-p);Q+=y*np.sqrt(p)
    return np.stack([L,Q])*env(n,att,rel)*v*.16
def pad(m,d,v,att=1.2,rel=1.8):
    f=hz(m);n=int((d+rel)*SR);t=np.arange(n)/SR;o=[]
    for s in(0,1):
        y=np.zeros(n)
        for j,dt in enumerate((-.0028,.0009,.0031)):
            for k in(1,2,3,5): y+=np.sin(2*np.pi*f*k*(1+dt*(1 if s else -1))*t+j*2+k+s)*(1,.34,.16,.05)[(1,2,3,5).index(k)]*(1+.25*np.sin(2*np.pi*(.11+.05*j)*t+k+s*1.4))
        o.append(y)
    return np.stack(o)*env(n,att,rel)*v*.09
def sub(m,d,v,att=.5,rel=1.2):
    f=hz(m);n=int((d+rel)*SR);t=np.arange(n)/SR;y=(np.sin(2*np.pi*f*t)+.22*np.sin(4*np.pi*f*t+.4)+.07*np.sin(6*np.pi*f*t))*env(n,att,rel)*v*.3;return y
def ir(rt,size,bright=5200,pre=.012,seed=1):
    r=np.random.RandomState(seed);n=int(rt*1.25*SR);t=np.arange(n)/SR;o=[]
    for s in(0,1):
        w=r.randn(n);lo=filt(w,'low',900)*np.exp(-6.9*t/(rt*1.1));mi=filt(w,'band',[900,2600])*np.exp(-6.9*t/(rt*.85));hi=filt(w,'band',[2600,bright*1.6])*np.exp(-6.9*t/(rt*.42))*.7;y=(lo+mi+hi)*(1-np.exp(-t/size));y=np.concatenate([np.zeros(int(pre*SR)),y]);o.append(y/np.sqrt((y**2).sum()))
    return np.stack(o)
ROOM=ir(1.5,.008,seed=2);HALL=ir(3.6,.03,seed=5);DOME=ir(8.0,.09,4200,.03,seed=8)
def wet(x,I,amt):
    n=x.shape[1];return x+amt*np.stack([fftconvolve(x[i],I[i])[:n] for i in(0,1)])
class Bus:
    def __init__(s,sec): s.n=int(sec*SR);s.x=np.zeros((2,s.n))
    def add(s,t,y,g=1,p=.5):
        i=int(round(t*SR))
        if y.ndim==1: y=np.stack([y*np.cos(p*np.pi/2),y*np.sin(p*np.pi/2)])*1.18
        if i<0: y=y[:,-i:];i=0
        e=min(s.n,i+y.shape[1])
        if e>i: s.x[:,i:e]+=g*y[:,:e-i]
def curve(n,pts):
    t=np.arange(n)/SR;return np.interp(t,[p[0] for p in pts],[p[1] for p in pts])
def wow(x,cents=5):
    n=x.shape[1];t=np.arange(n)/SR;d=(np.sin(2*np.pi*.55*t)*.6+np.sin(2*np.pi*.23*t+1)+.12*np.sin(2*np.pi*6.1*t))*cents*3.6;i=np.clip(np.arange(n)+d,0,n-1);return np.stack([np.interp(i,np.arange(n),c) for c in x])
def lufs(x): # K-weighted, gated
    y=np.stack([filt(filt(c,'high',60),'high',1500,1)*.6+filt(c,'high',60) for c in x]);b=int(.4*SR);h=b//4;P=np.array([(y[:,i:i+b]**2).mean(1).sum() for i in range(0,y.shape[1]-b,h)])+1e-12;L=-.691+10*np.log10(P);g=P[L>-70]
    if len(g)==0:return -99
    th=-.691+10*np.log10(g.mean())-10;g=P[(L>-70)&(L>th)];return -.691+10*np.log10(g.mean())
def limit(x,c=.89):
    from scipy.ndimage import maximum_filter1d,uniform_filter1d
    pk=maximum_filter1d(np.abs(x).max(0),int(.006*SR));g=np.minimum(1,c/np.maximum(pk,1e-9));return x*uniform_filter1d(g,int(.006*SR))
