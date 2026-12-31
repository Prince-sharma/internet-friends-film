"""Rough animatic of the entire film: real timings, real camera, original art, dialogue arriving in reading order.
   python tools/animatic.py [out.mp4] [from_s] [to_s]      python tools/animatic.py --stills out.png shot shot ...
Shots already finished in the proof of concept are dropped in as finished footage."""
import sys,os,json,subprocess,numpy as np,cv2;from concurrent.futures import ProcessPoolExecutor
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.chdir(ROOT);sys.path.insert(0,'project/story');import storyboard as B
cv2.setNumThreads(1);FPS=24;W,H=1280,720;F=B.FILM;R=B.RECT;S=None
PLACES=[tuple(r) for k,r in R.items() if k in('5a','5b','5c','8a','12a','19a')]
BLEED={'2.1','2.2','2.3','2.4','36.2','36.3','38.1','38.2','38.3','38.4','42.2','42.3','42.4','47.1','27.1','46.4'}
def src():
    global S
    if S is None:S=cv2.imread('source/internet_friends_2x.png',0)
    return S
sm=lambda x:(lambda v:v*v*v*(v*(v*6-15)+10))(min(1,max(0,x)))
rs=np.random.RandomState(3)
gx,gy=np.meshgrid(np.arange(W,dtype='float32'),np.arange(H,dtype='float32'))
BOIL=[]
def boil():
    if not BOIL:
        for i in range(4):
            r=np.random.RandomState(i);n=[cv2.resize(r.randn(19,33).astype('float32'),(W,H),interpolation=cv2.INTER_CUBIC)*.62 for _ in 'xy'];BOIL.append(cv2.convertMaps(gx+n[0],gy+n[1],cv2.CV_16SC2))
    return BOIL
CACHE={}
def panel(k,D,talk=True):
    """crop of one panel without its border, plus a per-pixel time map: when each pen stroke of lettering arrives"""
    key=(k,round(D,2),talk)
    if key in CACHE:return CACHE[key]
    x,y,w,h=R[k];g=src()[y:y+h,x:x+w].copy();dark=k in('14.3','47.1','2.1','2.2','2.3','2.4');bg=0 if dark else 255
    if k not in BLEED:
        for q in PLACES:
            if q!=(x,y,w,h):
                a,b,c,d=q[0]-x-3,q[1]-y-3,q[0]+q[2]-x+3,q[1]+q[3]-y+3
                if c>0 and d>0 and a<w and b<h:g[max(0,b):max(0,d),max(0,a):max(0,c)]=bg
        e=7;g[:e]=bg;g[-e:]=bg;g[:,:e]=bg;g[:,-e:]=bg
    T=np.zeros(g.shape,'float32');nb=0
    if talk and k not in BLEED and k!='27.5':
        m=(g<120).astype('uint8');n,l,s,_=cv2.connectedComponentsWithStats(m,connectivity=8);s=s[:]
        gl=[i for i in range(1,n) if 11<=s[i][3]<=40 and s[i][2]<=130 and (s[i][4]<s[i][2]*s[i][3]*.75 or s[i][2]<=11)]
        gm=np.isin(l,gl).astype('uint8');ln=cv2.dilate(gm,np.ones((1,19),'uint8'));n2,l2,s2,_=cv2.connectedComponentsWithStats(ln,connectivity=8);L=[]
        for j in range(1,n2):
            a,b,c,d=s2[j][:4];cnt=len(np.unique(l[b:b+d,a:a+c][gm[b:b+d,a:a+c]>0]))
            if cnt>=2 and c>=50 and d<=52 and not(k in('15.1','15a','32.1','32.2','32.3','7.1') and b>h*.7):L.append([a+9,b,c-18,d])
        L.sort(key=lambda r:r[0]);M=[]                                   # words on one baseline are one line
        for r in L:
            q=next((q for q in M if abs(q[1]-r[1])<9 and abs(q[1]+q[3]-r[1]-r[3])<12 and -4<r[0]-q[0]-q[2]<46),None)
            if q:y1=max(q[1]+q[3],r[1]+r[3]);q[1]=min(q[1],r[1]);q[3]=y1-q[1];q[2]=r[0]+r[2]-q[0]
            else:M.append(r)
        L=sorted(M,key=lambda r:r[1]);BL=[]
        for r in L:
            for q in BL:
                z=q[-1];gap=r[1]-(z[1]+z[3])
                if -14<gap<13 and min(r[0]+r[2],z[0]+z[2])-max(r[0],z[0])>.25*min(r[2],z[2]):q.append(r);break
            else:BL.append([r])
        BL.sort(key=lambda q:q[0][1]+.12*q[0][0])
        if BL:
            nb=len(BL);wt=[sum(r[2] for r in q)+130 for q in BL];lead=min(.45,.1*D);tail=min(1.1,.22*D);c0=0;t0s=[]
            for q,v in zip(BL,wt):
                a=lead+(D-lead-tail)*c0/sum(wt);sl=(D-lead-tail)*v/sum(wt);c0+=v;tot=sum(r[2] for r in q);z=0;t0s.append(a)
                for r in q:
                    x0,y0,ww,hh=max(0,r[0]-6),max(0,r[1]-9),r[2]+12,r[3]+18;ramp=a+sl*.6*(z+np.arange(ww)/ww*r[2])/tot;z+=r[2];sub=T[y0:y0+hh,x0:x0+ww];sub[:]=np.maximum(sub,ramp[None,:sub.shape[1]])
            for i in range(1,n):                                           # speech tails belong to the words they touch
                a,b,c,d,ar=s[i];dg=np.hypot(c,d)
                if any(r[0]-8<a+c/2<r[0]+r[2]+8 and r[1]-4<b+d/2<r[1]+r[3]+4 for q in BL for r in q):continue
                if i in gl or dg<14 or dg>330 or ar>dg*7.5:continue
                ys,xs=np.nonzero(l[b:b+d,a:a+c]==i);ends=[(xs[ys.argmin()]+a,ys.min()+b),(xs[ys.argmax()]+a,ys.max()+b),(xs.min()+a,ys[xs.argmin()]+b),(xs.max()+a,ys[xs.argmax()]+b)];best=None
                for q,t in zip(BL,t0s):
                    for r in q:
                        for ex,ey in ends:
                            v=max(r[0]-ex,ex-r[0]-r[2],0)+max(r[1]-ey,ey-r[1]-r[3],0)
                            if v<20 and(best is None or v<best[0]):best=(v,t)
                if best:sub=T[b:b+d,a:a+c];sub[cv2.dilate((l[b:b+d,a:a+c]==i).astype('uint8'),np.ones((5,5),'uint8'))>0]=best[1]
    CACHE[key]=(g,T,bg,nb)
    if len(CACHE)>12:CACHE.pop(next(iter(CACHE)))
    return CACHE[key]
def warp(img,cx,cy,h,bg):
    s=H/h
    if s<.8:                                                               # clean minification
        img=cv2.resize(img,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA);cx,cy,s=cx/2,cy/2,s*2
    return cv2.warpAffine(img,np.float32([[s,0,W/2-cx*s],[0,s,H/2-cy*s]]),(W,H),flags=cv2.INTER_CUBIC if s>1.05 else cv2.INTER_AREA,borderMode=cv2.BORDER_CONSTANT,borderValue=bg)
def lerpk(P,p):
    p=min(1,max(0,p))
    for a,b in zip(P,P[1:]):
        if p<=b[0]:
            u=(p-a[0])/(b[0]-a[0]);return [a[i]+(b[i]-a[i])*u for i in(1,2)]+[a[3]*(b[3]/a[3])**u]
    return list(P[-1][1:])
def smoothpath(P,p):                                                       # soften the corners of a camera path
    q=[lerpk(P,sm(p)*.0+p*.0+v) for v in np.clip(ease(p)+np.linspace(-.09,.09,9),0,1)];return np.mean(q,0)
ease=lambda p:p*.35+.65*sm(p)
POC={}
def poc(t):
    n=int(round(t*FPS));b=n//48
    if b not in POC:
        if len(POC)>2:POC.pop(next(iter(POC)))
        r=subprocess.run(['ffmpeg','-v','error','-ss',str(b*2),'-t','2','-i','project/renders/poc_1080p.mp4','-vf',f'scale={W}:{H}:out_range=pc,format=gray','-f','rawvideo','-'],capture_output=True).stdout;POC[b]=np.frombuffer(r,'uint8').reshape(-1,H,W)
    a=POC[b];return a[min(n-b*48,len(a)-1)]
def credit():
    f=255-poc(59.6);o=np.zeros((H,W),'uint8');ys=[(425,490),(495,540),(545,580)];o[ys[0][0]-120:ys[0][1]-120]=f[ys[0][0]:ys[0][1]];o[ys[1][0]-120:ys[1][1]-120]=f[ys[1][0]:ys[1][1]]
    q=f[545:580].copy();q[:,735:]=0;o[430:465]=np.roll(q,140,axis=1);return o
def shot(i,t,scale=1.,boilon=True):
    s=F[i];D=s['t1']-s['t0'];u=t-s['t0'];p=min(1,max(0,u/D));ks=[k for k,_ in s['panels']]
    if s['poc']:im=poc(s['poc'][0]+min(D-1/FPS,max(0,u)));return im if scale==1 else warp(im,W/2,H/2,H/scale,255)
    if ks==['credit']:return (credit()*sm(u/1.2)).astype('uint8')
    if s['path']:
        if ks[0]=='24.1' and p>.72:pass
        cx,cy,h=smoothpath(s['path'],p);k=ks[0]
        if k in('15 net (upper)','15 net (lower)'):g=src();x=y=0;bg=255;lim=None
        else:
            x,y,w0,h0=R[k]
            if k=='44.1':x,y,w0,h0=0,22814,1480,574
            e=8 if k!='17.1' else 0;g=src()[y+e:y+h0-e,x+e:x+w0-e];x+=e;y+=e;bg=int(g[4,4]) if k=='47.1' else 255
            if k=='44.1':g=g.copy();g[:,714:750]=g[:,678:714];g[250:318,714:750]=255
            vw=min(h*W/H,(w0-16)*(1 if h0*W/H>=w0 or k in('47.1','37.2','43.1','20.1','22.1','23.1','24.1','44.1') else 9));h=vw*H/W
            if k in('47.1','37.2','43.1','20.1','22.1','23.1','44.1'):h=min(h,h0-16,(w0-16)*H/W);cx=np.clip(cx,x+h*W/H/2,x+w0-16-h*W/H/2);cy=np.clip(cy,y+h/2,y+h0-16-h/2)
        im=warp(g,cx-x,cy-y,h/scale,bg)
        if k=='47.1':im=(im*sm(u/2.5)*(1-.0*p)).astype('uint8')
        return im
    n=len(ks);w=[R[k][2]*.3+200 if k not in('8a','12a','5a','5b','5c','9.2') else 150 for k in ks]
    if s['words']==0:w=[1]*n
    c=np.cumsum([0]+w)/sum(w);j=min(n-1,int(np.searchsorted(c,p,'right'))-1);seg=D*(c[j+1]-c[j]);v=(p-c[j])*D;k=ks[j]
    g,T,bg,nb=panel(k,seg);hh,ww=g.shape
    if nb:g=np.where(T<=v,g,bg).astype('uint8')
    HM=max(R[a][3] for a in ks if a not in('8a','12a')) if n>1 else hh;q=ease(p)
    h={'push':1.2-.2*q,'pull':1.0+.42*q,'hold':1.1-.01*q,'drift':1.12,'iso':2.25-.12*q,'path':1.1}[s['cam']]*HM
    if hh<260 and k not in BLEED:h=hh*(1.75-.15*q)
    cx,cy=ww/2,hh/2
    if s['cam']=='drift' and k not in BLEED:cx+=(q-.5)*70
    if k in BLEED:
        h=min(ww-14,(hh-14)*W/H)*H/W;z={'push':1-.12*q,'pull':.86+.13*q}.get(s['cam'],.97);h*=z;cy=np.clip(7+h/2+(hh-14-h)*(ease(min(1,v/seg*1.15)) if nb else .5),h/2+7,hh-h/2-7);return warp(g,cx,cy,h/scale,bg)
    im=warp(g,cx,cy,h/scale,bg)
    if boilon and bg:im=cv2.remap(im,*boil()[int(t*8)%4],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return im
def blob(r,t,jag=.03,seed=0):
    a=np.linspace(0,2*np.pi,180,endpoint=False);q=int(t*8);d=1+jag*(np.sin(3*a+seed+q)+.6*np.sin(5*a+2*seed-q*1.7)+.4*np.sin(9*a+q));return np.stack([W/2+np.cos(a)*r*d*1.06,H/2+np.sin(a)*r*d],1).astype('int32')
def frame(n):
    t=n/FPS;i=next(k for k,s in enumerate(F) if t<s['t1']-1e-6);s=F[i];HALF=.42
    for a,b in((i,i+1),(i-1,i)):
        if a<0 or b>=len(F):continue
        k=F[a]['out'];tc=F[a]['t1'];k='thru' if k=='travel' else k
        if F[b]['poc'] and F[a]['poc']:k='cut'
        if k in('thru','iris') and abs(t-tc)<HALF:
            p=sm((t-tc+HALF)/(2*HALF));e=9**p if k=='thru' else 1+.25*p;f=9**(p-1) if k=='thru' else .75+.25*p
            A,Bm=shot(a,min(t,tc-.02),e),shot(b,max(t,tc),f);r=30+(870*p*p if k=='iris' else 850*9**(p-1)*(.35+.65*p));m=np.zeros((H,W),'uint8');c=blob(r,t);cv2.fillPoly(m,[c],255);o=np.where(m>0,Bm,A)
            cv2.polylines(o,[c],True,0 if o.mean()>60 else 200,5,cv2.LINE_AA);return o
        if k=='ink' and abs(t-tc)<.8 and not F[b]['poc'] and not F[a]['poc']:
            p=(t-tc+.8)/1.6;r=np.random.RandomState(5);ang=np.linspace(0,2*np.pi,360,endpoint=False);f=np.interp(ang*20/(2*np.pi),np.arange(21),np.r_[z:=r.rand(20),z[0]]);o=(shot(a,min(t,tc-.02)) if p<.5 else shot(b,tc)).copy();q=abs(p-.5)*2;rad=(900*sm(q)*(1.05-.5*f*(1-q)))if q>.04 else ang*0
            m=np.zeros((H,W),'uint8');cv2.fillPoly(m,[np.stack([W/2+np.cos(ang)*rad,H/2+np.sin(ang)*rad],1).astype('int32')],255);m=cv2.GaussianBlur(m,(5,5),0);return (o*(m/255.)).astype('uint8')
        if k=='black' and 0<=t-tc<.5:return np.zeros((H,W),'uint8')
    return shot(i,t)
def label(o,n):
    t=n/FPS;s=next(s for s in F if t<s['t1']-1e-6);o=o.copy();d=o[-34:,:300].mean()<110
    if s['panels'][0][0]!='credit':cv2.putText(o,f"{s['id']}   {int(t//60)}:{t%60:04.1f}"+('   finished' if s['poc'] else ''),(18,H-16),cv2.FONT_HERSHEY_SIMPLEX,.45,150 if d else 140,1,cv2.LINE_AA)
    return o
def work(a):
    n0,n1,out=a;ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','gray','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-threads','1','-crf','23','-tune','animation','-vf','scale=in_range=pc:out_range=tv,format=yuv420p,lutyuv=u=128:v=128',out],stdin=subprocess.PIPE)
    for n in range(n0,n1):ff.stdin.write(label(frame(n),n).tobytes())
    ff.stdin.close();return ff.wait()
if __name__=='__main__':
    a=sys.argv[1:]
    if a and a[0]=='--stills':
        im=[]
        for z in a[2:]:
            k,_,f=z.partition('@');t=next(s['t0']+(s['t1']-s['t0'])*float(f or .85) for s in F if s['id']==k) if '.' in k and '=' not in z else float(z[1:]);im.append(cv2.resize(label(frame(int(t*FPS)),int(t*FPS)),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
        while len(im)%3:im.append(im[-1]*0+128)
        cv2.imwrite(a[1],np.vstack([np.hstack([cv2.copyMakeBorder(q,2,2,2,2,cv2.BORDER_CONSTANT,value=90) for q in im[r:r+3]]) for r in range(0,len(im),3)]));sys.exit()
    out=a[0] if a else 'project/renders/animatic_silent.mp4';T0=float(a[1]) if len(a)>1 else 0;T1=float(a[2]) if len(a)>2 else F[-1]['t1'];n0,n1=round(T0*FPS),round(T1*FPS);d='project/renders/.an';os.makedirs(d,exist_ok=True);K=max(8,(n1-n0)//240);J=[(n0+(n1-n0)*i//K,n0+(n1-n0)*(i+1)//K,f'{d}/{i:03d}.mp4') for i in range(K)]
    with ProcessPoolExecutor(8) as ex:assert not any(ex.map(work,J))
    open(d+'/l.txt','w').write('\n'.join(f"file '{os.path.basename(j[2])}'" for j in J));subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',d+'/l.txt','-c','copy',out],check=True);[os.remove(j[2]) for j in J];os.remove(d+'/l.txt');os.rmdir(d);print(out)
