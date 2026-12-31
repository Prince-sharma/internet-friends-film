"""Layers for the two painted panels: 14.3 (dark room) and 47.1 (the field).  -> project/assets/extras.json, project/assets/field.png"""
import sys,os,json,numpy as np,cv2;ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.chdir(ROOT);sys.path[:0]=['project/story','tools'];import storyboard as B,trace as T
S=cv2.imread('source/internet_friends_2x.png',0);V='previews/';o={}
def crop(k,e=4):x,y,w,h=B.RECT[k];return S[y+e:y+h-e,x+e:x+w-e].copy()
g=crop('14.3');z=lambda t:T.trace_mask(np.pad(np.where(g>t,0,255).astype('uint8'),3,constant_values=255),128,-3,-3);o['dark']=dict(w=g.shape[1],h=g.shape[0],grey=z(55),white=z(178))
g=crop('47.1');H,W=g.shape;f=g.astype('float32');row=np.array([np.percentile(f[y] if y<150 else f[y,585:1025],35) for y in range(H)]);row[246:]=row[240:246].mean();sky=cv2.GaussianBlur(np.tile(row[:,None],(1,W)).astype('float32'),(1,31),0)
op=cv2.morphologyEx(g,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))).astype('float32');pl=f.copy();yy=np.mgrid[0:H,0:W][0]
hi=yy<150;pl[hi]=sky[hi]
# below that, lift out only small bright marks
r=f-cv2.GaussianBlur(op,(0,0),2);m=(r>16).astype('uint8');n,l,s,c=cv2.connectedComponentsWithStats(m,connectivity=8);stars=[];flies=[];kill=np.zeros((H,W),'uint8')
MET=[(236,50,850,150),(845,45,985,102),(1150,30,1330,108)]
for i in range(1,n):
    a,b,w,h,ar=s[i];cx,cy=c[i];pk=float(f[b:b+h,a:a+w][l[b:b+h,a:a+w]==i].max())
    if any(q[0]<cx<q[2] and q[1]<cy<q[3] for q in MET) and not(w<8 and h<8 and cy<95 and False):
        if not(max(w,h)<7 and abs(cy-(75+ (cx-240)*.05))>26):continue
    if ar>140 or max(w,h)>20:continue
    if cy<248:
        if cy>160 and pk-op[int(cy),int(cx)]<45:continue
        stars.append([round(float(cx),1),round(float(cy),1),round(pk),round(float(np.sqrt(ar)),1)]);kill[l==i]=1
    elif 255<cy<405 and max(w,h)<=11 and min(w,h)>=3 and pk>120 and max(w,h)<2.2*min(w,h) and ar>9:flies.append([round(float(cx),1),round(float(cy),1),round(pk)]);kill[l==i]=1
low=(kill>0)&~hi;pl=np.where(cv2.dilate(low.astype('uint8'),np.ones((5,5)))>0,cv2.GaussianBlur(op,(0,0),1.5),pl)
# the six of them, cut out and redrawn as line
x0,y0,x1,y1=560,412,800,500;P=g[y0:y1,x0:x1];tr=lambda M:T.trace_mask(np.pad(np.where(M,0,255).astype('uint8'),3,constant_values=255),128,x0-3,y0-3)
br=P>118;md=P>48;md=cv2.morphologyEx(md.astype('uint8'),cv2.MORPH_OPEN,np.ones((3,3)))>0;cols=[(560,612),(612,650),(650,680),(680,720),(720,756),(756,800)];o['people']=[]
for a,b in cols:
    M=np.zeros_like(br);M[:,a-x0:b-x0]=1;o['people'].append(dict(x=(a+b)/2,y=494,grey=tr(md&M),white=tr(br&M)))
xx=np.mgrid[0:H,0:W][1];lim=np.where(xx<345,158,np.where(xx<575,202,np.where(xx<1035,246,np.where(xx<1205,212,np.where(xx<1235,236,214)))));open_=(yy<lim);sm_=cv2.GaussianBlur((open_).astype('float32'),(0,0),2.5);pl=np.where(open_,sky*sm_+pl*(1-sm_),pl)
w0=x1-x0+40;q=pl[y0-14:y1+10,840:840+w0];mk=np.zeros_like(q);mk[8:-8,8:-8]=1;mk=cv2.GaussianBlur(mk,(0,0),5);t_=pl[y0-14:y1+10,x0-20:x0-20+w0];pl[y0-14:y1+10,x0-20:x0-20+w0]=t_*(1-mk)+q*mk
pl[:3]=pl[3];pl[-4:]=pl[-5];pl[:,:3]=pl[:,3:4];pl[:,-4:]=pl[:,-5:-4]
U=2.6;big=cv2.resize(pl,None,fx=U,fy=U,interpolation=cv2.INTER_LANCZOS4);ed=big-cv2.GaussianBlur(big,(0,0),2.2);big=np.clip(big+.55*ed,0,255);sk=cv2.resize(sky,(big.shape[1],big.shape[0]));yb=np.mgrid[0:big.shape[0],0:big.shape[1]][0]/U;big=np.where(yb<146,sk,big);big+=np.random.RandomState(1).normal(0,1.1,big.shape);cv2.imwrite('project/assets/field.png',np.clip(big,0,255).astype('uint8'))
o.update(field=dict(w=W,h=H,u=U),stars=stars,flies=flies);json.dump(o,open('project/assets/extras.json','w'),separators=(',',':'));print(len(stars),'stars',len(flies),'fireflies',big.shape);cv2.imwrite(V+'field.png',cv2.resize(big,None,fx=.38,fy=.38,interpolation=cv2.INTER_AREA))
# ---- chapter 10: the static, the island, the greeting, the starburst, all lifted from panels 38.x and 42.2
from scipy import ndimage as nd
o=json.load(open('project/assets/extras.json'));ff=lambda M:nd.binary_fill_holes(M)
def tr(M,x0=0,y0=0):return T.trace_mask(np.pad(np.where(M,0,255).astype('uint8'),3,constant_values=255),128,x0-3,y0-3)
def big(M):
    l,n=nd.label(M,np.ones((3,3)));s=np.bincount(l.ravel());s[0]=0;return l==s.argmax()
g=crop('38.3',0);b=g<62;R=(100,155,262,290);m=np.zeros_like(b);m[R[1]:R[3],R[0]:R[2]]=1
blk=b&m;ol=nd.binary_closing(blk,np.ones((3,3)));ring=big(ol);fill=ff(ring);dots=blk&~nd.binary_dilation(ring,np.ones((3,3)));lab,n=nd.label(dots,np.ones((3,3)));tick=np.zeros_like(b)
for i in range(1,n+1):
    ys,xs=np.where(lab==i)
    if ys.max()-ys.min()>=5 and 140<xs.mean()<155 and 218<ys.mean()<240:dots&=lab!=i
ys,xs=np.where(ring);c0=[float((xs.min()+xs.max())/2),float((ys.min()+ys.max())/2)];o['isl']=dict(c=c0,p=tr(ring|dots),f=tr(fill));print('island',c0,xs.min(),xs.max(),ys.min(),ys.max(),'filled',fill.sum(),ring.sum())
def balloon(k,seed,grow):
    g=crop(k,0);w=g>150;l,n=nd.label(w);x,y=seed;M=l==l[y,x];M=ff(M);M=nd.binary_dilation(M,np.ones((3,3)),iterations=grow);ys,xs=np.where(M);print(k,l[y,x],xs.min(),xs.max(),ys.min(),ys.max());return dict(b=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())],p=tr((g<70)&M),f=tr(M))
o['hello']=balloon('38.2',(205,150),4);o['burst']=balloon('42.2',(160,350),4)
sp=[]
for k in ('38.1','38.3','37.2'):
    g=crop(k,8);d=(g<175)&(g>40);l,n=nd.label(d,np.ones((3,3)));print(k,'coverage',round(d[-60:,:].mean(),3));ob=nd.find_objects(l)
    for i,s in enumerate(ob):
        h,w=s[0].stop-s[0].start,s[1].stop-s[1].start
        if s[0].start<2 or s[1].start<2 or s[0].stop>g.shape[0]-2 or s[1].stop>g.shape[1]-2 or max(h,w)>15 or max(h,w)<6:continue
        P=(g[s]<62)&(l[s]==i+1)
        if P.sum():continue
        q=l[s]==i+1;sp.append(dict(p=tr(q,-w/2,-h/2),a=int(q.sum())))
sp=sp[:260];o['specks']=sp;print(len(sp),'specks, mean area',np.mean([s['a'] for s in sp]));json.dump(o,open('project/assets/extras.json','w'),separators=(',',':'))
