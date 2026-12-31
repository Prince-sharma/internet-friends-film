"""Auto-rigger. Splits each comic panel into lettering blocks, speech tails, figures (with a skeleton), dashes, bubbles and props,
and traces every piece to vector outlines whose points know which limb they belong to.  -> project/assets/rig/<panel>.json
   python tools/rig.py [--debug out.png] panel panel ...      (no panels = all)"""
import sys,os,json,time,numpy as np,cv2;from skimage.morphology import skeletonize;from scipy import ndimage as ndi
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.chdir(ROOT);sys.path.insert(0,'project/story');sys.path.insert(0,'tools');import storyboard as B
from heapq import heappush,heappop
R=B.RECT;SRC=None;PLACES=[tuple(R[k]) for k in('5a','5b','5c','8a','12a','19a') if k in R]
def src():
    global SRC
    if SRC is None:SRC=cv2.imread('source/internet_friends_2x.png',0)
    return SRC
NOTEXT={'2.1','2.2','2.3','2.4','14.3','27.5','1.1','1.2'}
FLOORTEXT={'15.1','15a','32.1','32.2','32.3','7.1'}          # small marks low in these panels are pictures, not words
def crop(k):
    x,y,w,h=R[k];g=src()[y:y+h,x:x+w].copy()
    for q in PLACES:
        if q!=(x,y,w,h):
            a,b,c,d=q[0]-x-3,q[1]-y-3,q[0]+q[2]-x+3,q[1]+q[3]-y+3
            if c>0 and d>0 and a<w and b<h:g[max(0,b):max(0,d),max(0,a):max(0,c)]=255
    e=7;g[:e]=g[-e:]=255;g[:,:e]=g[:,-e:]=255;return g
def segment(k):
    g=crop(k);m=(g<128).astype('uint8');h,w=g.shape;n,l,s,_=cv2.connectedComponentsWithStats(m,connectivity=8);BL=[]
    gl=[i for i in range(1,n) if 9<=s[i][3]<=40 and s[i][2]<=130 and (s[i][4]<s[i][2]*s[i][3]*.75 or s[i][2]<=11)] if k not in NOTEXT else []
    if gl:
        gm=np.isin(l,gl).astype('uint8');n2,l2,s2,_=cv2.connectedComponentsWithStats(cv2.dilate(gm,np.ones((1,19),'uint8')),connectivity=8);L=[]
        for j in range(1,n2):
            a,b,c,d=s2[j][:4];cnt=len(np.unique(l[b:b+d,a:a+c][gm[b:b+d,a:a+c]>0]))
            if cnt>=2 and c>=50 and d<=52 and not(k in FLOORTEXT and b>h*.7):L.append([a+9,b,c-18,d])
        L.sort(key=lambda r:r[0]);M=[]
        for r in L:
            q=next((q for q in M if abs(q[1]-r[1])<9 and abs(q[1]+q[3]-r[1]-r[3])<12 and -4<r[0]-q[0]-q[2]<46),None)
            if q:y1=max(q[1]+q[3],r[1]+r[3]);q[1]=min(q[1],r[1]);q[3]=y1-q[1];q[2]=r[0]+r[2]-q[0]
            else:M.append(r)
        for r in sorted(M,key=lambda r:r[1]):
            for q in BL:
                z=q[-1];gap=r[1]-(z[1]+z[3])
                if -14<gap<13 and min(r[0]+r[2],z[0]+z[2])-max(r[0],z[0])>.25*min(r[2],z[2]):q.append(r);break
            else:BL.append([r])
        BL.sort(key=lambda q:q[0][1]+.12*q[0][0])
    kind=['']*n;owner=[-1]*n;line=[-1]*n
    for i in range(1,n):
        a,b,c,d,ar=s[i]
        if d>46 or c>130 or ar<3:continue
        for bi,q in enumerate(BL):
            for li,r in enumerate(q):
                if r[0]-9<a+c/2<r[0]+r[2]+9 and r[1]-7<b+d/2<r[1]+r[3]+7 and a>r[0]-14 and a+c<r[0]+r[2]+14:kind[i]='g';owner[i]=bi;line[i]=li
    return g,m,l,s,n,BL,kind,owner,line
def heads(m,l,s,kind):
    """round enclosed white regions, i.e. faces"""
    inv=(m==0).astype('uint8');n,q,t,c=cv2.connectedComponentsWithStats(inv,connectivity=4);o=[]
    for i in range(1,n):
        a,b,w,h,ar=t[i]
        if not 130<ar<60000 or a==0 or b==0:continue
        r=(q[b:b+h,a:a+w]==i).astype('uint8');cn,_=cv2.findContours(r,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);cn=max(cn,key=len);A=cv2.contourArea(cn);P=cv2.arcLength(cn,True);hull=cv2.contourArea(cv2.convexHull(cn))
        ci=4*np.pi*A/P/P if P else 0;asp=max(w,h)/min(w,h)
        ring=cv2.dilate(r,np.ones((3,3)))  # which component encloses it
        yy,xx=np.nonzero(cv2.dilate(np.pad(r,3),np.ones((5,5),'uint8'))-np.pad(r,3));yy=np.clip(yy+b-3,0,m.shape[0]-1);xx=np.clip(xx+a-3,0,m.shape[1]-1);v=l[yy,xx];v=v[v>0]
        if len(v)==0:continue
        e=np.bincount(v).argmax()
        if kind[e]=='g':continue
        o.append(dict(i=int(e),x=a+w/2,y=b+h/2,w=w,h=h,ar=int(ar),ci=ci,sol=A/hull if hull else 0,asp=asp))
    return o

# ---- corrections, in panel pixels.  add: extra words the detector missed (index to insert at, or 'n+' to join block n);  only: keep these blocks;  order
FIX={'16a':dict(add=[(0,(36,14,56,46))]),'3.4':dict(add=[(0,(84,34,42,38)),('1+',(144,34,42,38))]),'4.3':dict(add=[(1,(42,156,40,38)),('2+',(278,212,34,34))]),'4.4':dict(only=[0]),'5.3':dict(only=[]),'6.1':dict(add=[(0,(18,14,40,38))]),
 '6.3':dict(add=[(2,(200,164,40,24))]),'9.3':dict(only=[0,1]),'10.3':dict(only=[]),'12.1':dict(only=[0,1,3]),'13.4':dict(only=[0,1,2,3]),'14.1':dict(only=[0,1]),'16.3':dict(order=[1,0,2]),'27.1':dict(only=[]),'27.3':dict(add=[('0+',(18,66,44,40))]),
 '39.1':dict(only=[0,1]),'40.3':dict(only=[1]),'40.4':dict(only=[]),'41.1':dict(add=[('0+',(44,70,96,38))]),'42.2':dict(only=[0]),'42.3':dict(only=[0]),'42.4':dict(only=[0]),'44.2':dict(only=[3]),'45.3':dict(only=[]),'45.4':dict(only=[]),'46.1':dict(only=[]),'46.4':dict(only=[]),'12a':dict(),
 '18.1':dict(only=[]),'20.1':dict(only=[]),'22.1':dict(only=[]),'23.1':dict(only=[]),'37.2':dict(only=[]),'43.1':dict(),'38.1':dict(only=[]),'38.2':dict(),'38.3':dict(only=[]),'38.4':dict(only=[]),'44.1':dict(only=[]),'47.1':dict(only=[]),'16.2':dict(only=[]),'46.2':dict(only=[]),'46.3':dict(only=[]),'17.1':dict(only=[])}
HEADS={'5.2':[(115,298)],'13.4':[(242,384)],'14.1':[(98,323)],'14.5':[(166,305)],'46.1':[(94,276)]};HEADR={}
NOFIG={'10.3':[(0,0,110,130),(200,165,340,440),(60,170,190,300),(120,310,260,440)],'40.4':[(70,100,320,275)],'45.4':[(0,0,360,260)],'46.1':[(0,0,360,235),(120,300,165,360)],'45.3':[(0,0,300,250)],'46.2':[(0,0,360,440)],'46.3':[(0,0,360,440)],'28.1':[(100,275,140,440),(185,300,300,440)],'15f':[(110,430,185,500)],'46.4':[(0,0,360,440)],'5.3':[(0,0,360,260)],'16.3':[(0,0,190,420),(330,0,570,420),(0,0,570,120)],'3.1':[],'4.4':[(230,190,330,280)]}
DROP={'39.1':[(0,0,358,42),(300,0,358,90),(0,385,358,440)]}
CLOSE={'21.3','28.4','29.2','30.1','34.3','35.4','41.3'}
DESK={'5a','9a','9.3','9.4','12a','14.4','14.5','15b','15f','28.1','36.4','37.1','45.4'}
EXT={'4.1','5.4','6.3','6.4','8.3','9.1','9.2','9.5','10.1','10.3','12.1','39.1','40.3','40.4'}
HEAVY={'15 net (upper)','43.1','22.1','18.1','20.1','37.2','38.4','38.2','38.1','38.3','42.2','42.3','42.4','7.1','11.1','24.1','33.1','44.1','44.2','23.1','36.1','36.2','36.3','17.1','35.5'}
def fixed(k):
    g,m,l,s,n,BL,kind,owner,line=segment(k);f=FIX.get(k,{})
    # stray marks (an isolated I, an ellipsis, a dash) belong to the line they sit on
    for i in range(1,n):
        a,b,c,d,ar=s[i]
        if kind[i]=='g' or c>40 or d>38 or ar<4:continue
        for bi,q in enumerate(BL):
            for li,r in enumerate(q):
                x0=min([r[0]]+[s[j][0] for j in range(1,n) if owner[j]==bi and line[j]==li]);x1=max([r[0]+r[2]]+[s[j][0]+s[j][2] for j in range(1,n) if owner[j]==bi and line[j]==li])
                if b>r[1]-6 and b+d<r[1]+r[3]+7 and((-3<a-x1<22 and(c<14 or d<8)) or(-3<x0-a-c<14 and c<10)) and kind[i]!='g':kind[i]='g';owner[i]=bi;line[i]=li
    blocks=[[i for i in range(1,n) if owner[i]==b] for b in range(len(BL))]
    blocks=[[i for i in b if not any(q[0]<=s[i][0]+s[i][2]/2<=q[2] and q[1]<=s[i][1]+s[i][3]/2<=q[3] for q in DROP.get(k,[]))] for b in blocks]
    if 'only' in f:blocks=[blocks[i] for i in f['only'] if i<len(blocks)]
    if 'order' in f:blocks=[blocks[i] for i in f['order']]
    for w,(a,b,c,d) in f.get('add',[]):
        ids=[i for i in range(1,n) if a<=s[i][0]+s[i][2]/2<=a+c and b<=s[i][1]+s[i][3]/2<=b+d and s[i][3]<44]
        if isinstance(w,str):blocks[int(w[:-1])]+=ids
        else:blocks.insert(w,ids)
    blocks=[b for b in blocks if b];kind=['']*n
    for b in blocks:
        for i in b:kind[i]='g'
    return g,m,l,s,n,blocks,kind
def lines_of(ids,s):
    """glyph components of one block, in writing order"""
    L=[]
    for i in sorted(ids,key=lambda i:-s[i][3]*s[i][2]):
        c=s[i][1]+s[i][3]/2;q=next((q for q in L if q[0]-5<c<q[1]+5),None)
        if q:q[2].append(i)
        else:L.append([s[i][1],s[i][1]+s[i][3],[i]])
    L.sort(key=lambda q:q[0]);return [sorted(q[2],key=lambda i:s[i][0]) for q in L]
def geo(mask,seeds):
    """geodesic distance and parents over 8-connected mask pixels"""
    h,w=mask.shape;D=np.full((h,w),1e9);P=np.full((h,w),-1);H=[]
    for y,x in seeds:D[y,x]=0;heappush(H,(0.,y,x))
    while H:
        d,y,x=heappop(H)
        if d>D[y,x]:continue
        for dy in(-1,0,1):
            for dx in(-1,0,1):
                v,u=y+dy,x+dx
                if (dy or dx) and 0<=v<h and 0<=u<w and mask[v,u]:
                    e=d+(1.414 if dy and dx else 1)
                    if e<D[v,u]-1e-9:D[v,u]=e;P[v,u]=y*w+x;heappush(H,(e,v,u))
    return D,P
def skeleton(M,hd,desk):
    """M: bool mask of one figure (local), hd: (x,y,r) head.  -> neck, hip, limbs, and per-pixel (limb, s, u)"""
    h,w=M.shape;yy,xx=np.mgrid[0:h,0:w];hx,hy,hr=hd;disc=(xx-hx)**2+(yy-hy)**2<=(hr+2.5)**2;body=M&~disc
    n,l,s,_=cv2.connectedComponentsWithStats(body.astype('uint8'),connectivity=8);near=(xx-hx)**2+(yy-hy)**2<=(hr+6)**2;best=None
    for i in range(1,n):
        t=(l==i)&near
        if not t.any():continue
        reach=np.hypot(xx[l==i]-hx,yy[l==i]-hy).max()
        if best is None or reach>best[1]:best=(i,reach,t)
    out=dict(neck=[hx,hy+hr],hip=None,limbs=[]);lab=np.full((h,w),-2,int);S=np.zeros((h,w));U=np.ones((h,w))
    if best is None or best[1]<hr*2.0:return out,lab,S,U
    i,_,t=best;B_=l==i;ny,nx=yy[t].mean(),xx[t].mean();out['neck']=[float(nx+(hx-nx)*.12),float(ny+(hy-ny)*.12)]
    sk=skeletonize(B_)|(t&B_);D,P=geo(sk,[tuple(q) for q in np.argwhere(t)])
    K=cv2.filter2D(sk.astype('uint8'),-1,np.ones((3,3)),borderType=cv2.BORDER_CONSTANT);ends=[(y,x) for y,x in np.argwhere(sk&(K==2)) if D[y,x]<1e8]
    ends.sort(key=lambda q:-D[q]);used={};paths=[]
    for e in ends:
        p=[];q=e[0]*w+e[1]
        while q>=0 and q not in used:p.append(q);q=P[q//w,q%w]
        if len(p)<max(9,hr*.55) and paths:continue
        idx=len(paths);[used.setdefault(v,idx) for v in p];paths.append(dict(e=e,p=p[::-1],root=q))
    lab[:]=-1
    if not paths:return out,np.where(disc,-2,-1),S,U
    main=paths[0];DM=D[main['e']]
    for q in paths[1:]:
        if q['root']<0:q['root']=q['p'][0];q['free']=1
    br=[(D[q['root']//w,q['root']%w],q) for q in paths[1:]]
    onmain=[(d,q) for d,q in br if q['root'] in set(main['p']) and not q.get('free')]
    hips=[d for d,q in onmain if .22*DM<d<.72*DM];hd_=max(hips) if hips else DM*.45
    hp=min(main['p'],key=lambda v:abs(D[v//w,v%w]-hd_));hip=(hp%w,hp//w);out['hip']=[int(hip[0]),int(hip[1])]
    L=[];tag={}
    def add(p,root,kind):
        if len(p)<6:return
        idx=len(L);mid=p[len(p)//2];L.append(dict(k=kind,r=[int(root%w),int(root//w)],m=[int(mid%w),int(mid//w)],e=[int(p[-1]%w),int(p[-1]//w)],l=float(D[p[-1]//w,p[-1]%w]-D[root//w,root%w])))
        for v in p:tag[v]=(idx,D[v//w,v%w]-D[root//w,root%w])
    mp=main['p'];cut=mp.index(hp);add(mp[cut:],hp,'leg')
    for d,q in br:
        k='arm' if d<hd_*.72 else 'leg'
        if q['root'] in tag:                                        # a twig on a limb follows that limb
            j,s0=tag[q['root']]
            for v in q['p']:tag[v]=(j,s0+D[v//w,v%w]-d)
        elif q.get('free') or q['root'] in set(mp[:cut+1]):add(q['p'],q['root'],'arm' if q.get('free') else k)
    out['limbs']=L if not desk else []
    pts=[];val=[]
    for v in used:
        d=D[v//w,v%w];pts.append((v//w,v%w))
        if v in tag:
            j,s_=tag[v];rd=D[L[j]['r'][1],L[j]['r'][0]];val.append((j if not desk else -1,s_,np.clip(1-rd/max(hd_,1),0,1)))
        else:val.append((-1,0,np.clip(1-d/max(hd_,1),0,1)))
    ix=np.full((h,w),1,'uint8')
    pa=np.array(pts);ix[pa[:,0],pa[:,1]]=0;_,(iy,ixx)=ndi.distance_transform_edt(ix,return_indices=True);LV=np.full((h,w),-1);SV=np.zeros((h,w));UV=np.zeros((h,w))
    for (y,x),(a,b,c) in zip(pts,val):LV[y,x]=a;SV[y,x]=b;UV[y,x]=c
    lab=LV[iy,ixx];S=SV[iy,ixx];U=UV[iy,ixx]
    # head and everything that hangs from it
    hh=M&~disc&(l!=i);hz=disc|(ndi.binary_dilation(hh,iterations=3)&((xx-hx)**2+(yy-hy)**2<=(hr*2.6)**2));lab=np.where(hz,-2,lab);U=np.where(hz,1,U);S=np.where(hz,0,S);return out,lab,S,U
def headof(M,H,ids):
    """the face: best enclosed round region, or the largest disc that fits in the filled silhouette"""
    F=ndi.binary_fill_holes(M);d=cv2.distanceTransform(np.pad(F,1).astype('uint8'),cv2.DIST_L2,5)[1:-1,1:-1];y,x=np.unravel_index(d.argmax(),d.shape);return float(x),float(y),float(d[y,x]),F
import trace as T_
def build(k):
    T0_=time.time()
    g,m,l,s,n,blocks,kind=fixed(k);H,W=g.shape;desk=k in DESK;ink=[0]*n
    for i in range(1,n):v=g[s[i][1]:s[i][1]+s[i][3],s[i][0]:s[i][0]+s[i][2]][l[s[i][1]:s[i][1]+s[i][3],s[i][0]:s[i][0]+s[i][2]]==i];ink[i]=int(np.percentile(v,20)) if len(v) else 0;ink[i]=0 if ink[i]<45 else ink[i]
    HD=[h for h in heads(m,l,s,kind) if h['ci']>.58 and h['asp']<1.75 and h['ar']>110];cls=['']*n
    for i in range(1,n):
        if kind[i]=='g':cls[i]='g'
        elif s[i][4]<3:cls[i]='x'
    out=dict(k=k,w=W,h=H,x=int(R[k][0]),y=int(R[k][1]),blocks=[],figs=[],props=[])
    def tr(ids,thr=128,pad=4):
        a=min(s[i][0] for i in ids)-pad;b=min(s[i][1] for i in ids)-pad;c=max(s[i][0]+s[i][2] for i in ids)+pad;d=max(s[i][1]+s[i][3] for i in ids)+pad;a,b,c,d=max(0,a),max(0,b),min(W,c),min(H,d)
        q=np.isin(l[b:d,a:c],ids).astype('uint8');q=cv2.dilate(q,np.ones((5,5),'uint8'));z=np.where(q>0,g[b:d,a:c],255).astype('uint8');z=np.pad(z,3,constant_values=255);return T_.trace_mask(z,thr,a-3,b-3)
    # figures ---------------------------------------------------------------
    cand=[i for i in range(1,n) if not cls[i] and max(s[i][2],s[i][3])>=24 and s[i][4]>=70];figs=[]
    for i in cand:
        a,b,c,d,ar=s[i];M=np.pad(l[b:b+d,a:a+c]==i,8);ox,oy=a-8,b-8;F=ndi.binary_fill_holes(M)
        hs=[h for h in HD if h['i']==i and 12<=min(h['w'],h['h']) and max(h['w'],h['h'])<(150 if max(c,d)<260 else 40)]
        big=[h for h in HD if h['i']==i and h['ar']>.66*F.sum() and max(c,d)>55 and h['w']>45 and h['w']<=c and h['h']<=d and not(desk or k in('30.1','21.3'))]            # bubble outline
        if big:cls[i]='bubble';continue
        if c>W*.8 or d>H*.8:continue
        if any(q[0]<=a+c/2<=q[2] and q[1]<=b+d/2<=q[3] for q in NOFIG.get(k,[])):continue
        x,y,r,_=headof(M,None,None)
        if r<6 or r>85:continue
        t=cv2.distanceTransform((~M).astype('uint8'),cv2.DIST_L2,3)
        if F.sum()>.86*cv2.contourArea(cv2.convexHull(max(cv2.findContours(F.astype('uint8'),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=len))) and k not in CLOSE:continue      # a sheet of paper
        # faces: prefer a detected face near that disc
        hh=[h for h in hs if h['w']>.8*r or desk]
        if hh:
            q=max(hh,key=lambda h:h['ar']*h['ci']**2) if not desk else min([h for h in hh if h['ci']>.8 and h['asp']<1.3] or hh,key=lambda h:h['y']);rr=(q['w']+q['h'])/4;X,Y=q['x']-ox,q['y']-oy
            if np.hypot(X-x,Y-y)>r*1.2 and(rr>.62*r or desk):x,y,r=X,Y,rr+2
        for hx,hy in HEADS.get(k,[]):
            if a<hx<a+c and b<hy<b+d:x,y,r=hx-ox,hy-oy,HEADR.get(k,17)
        reach=np.hypot(*np.array(np.nonzero(M))[::-1]-np.array([[x],[y]])).max()
        if reach<r*2.05:continue
        figs.append(dict(ids=[i],m=i,head=(x+ox,y+oy,r),multi=len([h for h in hh if abs((h['w']+h['h'])/4-r)<.4*r])));cls[i]='fig'
    # small pieces join the figure they touch or the face they sit in
    for f in figs:
        a,b,c,d=s[f['m']][:4];M=np.zeros((H,W),'uint8');M[b:b+d,a:a+c]=(l[b:b+d,a:a+c]==f['m']);f['near']=cv2.dilate(M,np.ones((11,11),'uint8'))
    for i in range(1,n):
        if cls[i] or max(s[i][2],s[i][3])>70:continue
        cx,cy=s[i][0]+s[i][2]/2,s[i][1]+s[i][3]/2;best=None
        for f in figs:
            x,y,r=f['head'];ins=np.hypot(cx-x,cy-y)<r*1.05;sub=l[s[i][1]:s[i][1]+s[i][3],s[i][0]:s[i][0]+s[i][2]]==i;ov=(f['near'][s[i][1]:s[i][1]+s[i][3],s[i][0]:s[i][0]+s[i][2]]>0)[sub].mean()
            if ins or ov>.55:best=f
        if best:best['ids'].append(i);cls[i]='fig'
    # speech tails ------------------------------------------------------------
    BB=[(min(s[i][0] for i in b),min(s[i][1] for i in b),max(s[i][0]+s[i][2] for i in b),max(s[i][1]+s[i][3] for i in b)) for b in blocks];LB=[]
    for b in blocks:LB.append([(min(s[i][0] for i in q),min(s[i][1] for i in q),max(s[i][0]+s[i][2] for i in q),max(s[i][1]+s[i][3] for i in q)) for q in lines_of(b,s)])
    tails={}
    for i in range(1,n):
        if cls[i] not in('','bubble') or cls[i]=='bubble':continue
        a,b,c,d,ar=s[i];dg=np.hypot(c,d)
        if dg<8 or dg>340 or ar>dg*7.5 or(dg<26 and min(c,d)>.72*max(c,d) and ar>dg*4):continue
        ys,xs=np.nonzero(l[b:b+d,a:a+c]==i);E=[(xs[ys.argmin()]+a,ys.min()+b),(xs[ys.argmax()]+a,ys.max()+b),(xs.min()+a,ys[xs.argmin()]+b),(xs.max()+a,ys[xs.argmax()]+b)];t=[]
        for bi,q in enumerate(LB):
            for r in q:
                for e in E:t.append((max(r[0]-e[0],e[0]-r[2],0)+max(r[1]-e[1],e[1]-r[3],0),bi,e))
        t=sorted(t,key=lambda q:q[0])
        if not t or t[0][0]>19:continue
        if ar/4.2>dg*1.42 and dg>40 and k not in('15f','9.3','9.4'):continue
        if dg<12 and not any(v<19 and bi!=t[0][1] for v,bi,e in t):continue
        far=max(E,key=lambda e:np.hypot(e[0]-t[0][2][0],e[1]-t[0][2][1]));sp=None
        for fi,f in enumerate(figs):
            x,y,r=f['head'];v=np.hypot(far[0]-x,far[1]-y)-r
            if v<max(74,r*2) and(sp is None or v<sp[0]):sp=(v,fi)
        j=[bi for v,bi,e in t if v<19 and bi!=t[0][1]]
        tails[i]=dict(b=t[0][1],to=j[0] if j else None,sp=sp[1] if sp else None,e0=t[0][2],e1=far);cls[i]='tail'
    sp=[None]*len(blocks)
    for t in tails.values():
        if t['sp'] is not None and sp[t['b']] is None:sp[t['b']]=t['sp']
    for _ in range(4):                                               # a chain of remarks shares its speaker
        for t in tails.values():
            if t['to'] is not None:
                a,b=t['b'],t['to']
                if sp[a] is None and sp[b] is not None:sp[a]=sp[b]
                if sp[b] is None and sp[a] is not None:sp[b]=sp[a]
    for bi in range(len(sp)-2,-1,-1):
        if sp[bi] is None:sp[bi]=sp[bi+1]
    for bi,b in enumerate(blocks):
        gl=[]
        for li,q in enumerate(lines_of(b,s)):
            for i in q:gl.append(dict(b=[int(v) for v in s[i][:4]],l=li,p=tr([i])))
        gl=[q for q in gl if q['p']];out['blocks'].append(dict(b=[int(v) for v in BB[bi]],g=gl,sp=sp[bi],t=[dict(p=tr([i]),b=[int(v) for v in s[i][:4]],e0=[int(v) for v in t['e0']],e1=[int(v) for v in t['e1']]) for i,t in tails.items() if t['b']==bi]))
    # trace and weight figures ---------------------------------------------------
    for f in figs:
        a=min(s[i][0] for i in f['ids'])-10;b=min(s[i][1] for i in f['ids'])-10;c=max(s[i][0]+s[i][2] for i in f['ids'])+10;d=max(s[i][1]+s[i][3] for i in f['ids'])+10
        M=np.zeros((d-b,c-a),bool);x0,y0,x1,y1=max(0,a),max(0,b),min(W,c),min(H,d);M[y0-b:y1-b,x0-a:x1-a]=np.isin(l[y0:y1,x0:x1],f['ids']);x,y,r=f['head'];sk,lab,S,U=skeleton(M,(x-a,y-b,r),desk or f['multi']>1)
        def wt(P):
            o=[]
            for q in P:
                e=[]
                for j in range(0,len(q),2):
                    u,v=int(np.clip(round(q[j]-a),0,c-a-1)),int(np.clip(round(q[j+1]-b),0,d-b-1));e+=[int(lab[v,u]),round(float(S[v,u]),1),round(float(U[v,u]),2)]
                o.append(e)
            return o
        P=tr(f['ids']);fill=ndi.binary_fill_holes(M);z=np.pad(np.where(ndi.binary_erosion(fill,iterations=1),0,255).astype('uint8'),3,constant_values=255);Fp=T_.trace_mask(z,128,a-3,b-3)
        of=lambda q:[round(float(q[0]+a),1),round(float(q[1]+b),1)] if q else None
        out['figs'].append(dict(head=[round(float(v),1) for v in f['head']],neck=of(sk['neck']),hip=of(sk['hip']),limbs=[dict(k=q['k'],r=of(q['r']),m=of(q['m']),e=of(q['e']),l=round(q['l'],1)) for q in sk['limbs']],b=[int(a+10),int(b+10),int(c-a-20),int(d-b-20)],ink=ink[f['m']],multi=f['multi'],p=P,w=wt(P),f=Fp,fw=wt(Fp)))
    # everything else ---------------------------------------------------------------
    rest=[i for i in range(1,n) if cls[i] in('','bubble')]
    for i in rest:
        a,b,c,d,ar=[int(v) for v in s[i][:5]];dg=np.hypot(c,d);P=tr([i])
        if not P:continue
        t='bubble' if cls[i]=='bubble' else 'dash' if 6<=dg<=30 and 12<ar<130 and ar<dg*6 and ar>dg*1.6 else 'prop';q=dict(t=t,b=[a,b,c,d],ink=ink[i],p=P)
        if t=='bubble' and dg<400:
            M=np.pad(l[b:b+d,a:a+c]==i,4);F=ndi.binary_fill_holes(M);q['f']=T_.trace_mask(np.where(F,0,255).astype('uint8'),128,a-4,b-4)
        elif t=='prop' and 16<dg<420:
            M=np.pad(l[b:b+d,a:a+c]==i,4);F=ndi.binary_fill_holes(M)
            if F.sum()>1.4*M.sum():q['f']=T_.trace_mask(np.where(F,0,255).astype('uint8'),128,a-4,b-4)
        out['props'].append(q)
    out['ext']=[]
    if k in EXT:                                                          # carry walls on past the panel edge
        for i in rest:
            a,b,c,d,ar=[int(v) for v in s[i][:5]]
            if np.hypot(c,d)<60 or ar>np.hypot(c,d)*9 or(k=='5.4' and a>20 and c<150):continue
            M=np.pad(l[b:b+d,a:a+c]==i,2);sk=skeletonize(M);K=cv2.filter2D(sk.astype('uint8'),-1,np.ones((3,3)),borderType=cv2.BORDER_CONSTANT)
            for y,x in np.argwhere(sk&(K==2)):
                X,Y=x+a-2,y+b-2
                if not(X<14 or Y<14 or X>W-15 or Y>H-15):continue
                D,_=geo(sk,[(y,x)]);q=np.argwhere(D<280);q=q[np.argsort(D[q[:,0],q[:,1]])]
                if len(q)<30:continue
                t=np.array([D[v[0],v[1]] for v in q]);px=np.polyfit(t,q[:,1]+a-2.,2);py=np.polyfit(t,q[:,0]+b-2.,2);vx,vy=-px[1],-py[1];cu=float(np.clip((vx*2*py[0]-vy*2*px[0])/np.hypot(vx,vy)**3,-.0032,.0032));th=np.arctan2(vy,vx);u,v=float(X),float(Y);P=[(u,v)]
                for n_ in range(110):th+=cu*8;u+=np.cos(th)*8;v+=np.sin(th)*8;P.append((round(float(u),1),round(float(v),1)))
                N=[];z=q[:,::-1]+[a-2,b-2]                                   # is there a dashed twin beside it?
                for j in range(1,n):
                    if s[j][4]<90 and max(s[j][2],s[j][3])<30 and kind[j]!='g':
                        cx,cy=s[j][0]+s[j][2]/2,s[j][1]+s[j][3]/2;e=np.hypot(z[:,0]-cx,z[:,1]-cy);g_=e.argmin()
                        if e[g_]<13 and 4<g_<len(z)-4:tx,ty=z[g_-4]-z[g_+4];N.append(float(((cx-z[g_][0])*-ty+(cy-z[g_][1])*tx)/np.hypot(tx,ty)))
                out['ext'].append(dict(p=P,w=4.4,tw=float(np.median(N)) if len(N)>=2 else None))
    os.makedirs('project/assets/rig',exist_ok=True);json.dump(out,open(f"project/assets/rig/{k.replace(' ','_')}.json",'w'),separators=(',',':'))
    return round(time.time()-T0_,1),k,len(out['blocks']),len(out['figs']),len(out['props']),[b['sp'] for b in out['blocks']]

if __name__=='__main__' and '--seg' in sys.argv:
    ks=sys.argv[3:];ims=[]
    for k in ks:
        g,m,l,s,n,BL,kind,owner,line=segment(k);o=cv2.cvtColor(g,cv2.COLOR_GRAY2BGR);rng=np.random.RandomState(2)
        for i in range(1,n):
            if kind[i]=='g':o[l==i]=[(200,80,0),(0,140,220),(160,0,160),(0,150,0),(0,0,220)][owner[i]%5]
        for h in heads(m,l,s,kind):
            if h['ci']>.6 and h['asp']<1.7 and h['w']<150:cv2.rectangle(o,(int(h['x']-h['w']/2),int(h['y']-h['h']/2)),(int(h['x']+h['w']/2),int(h['y']+h['h']/2)),(0,0,255),2)
        for bi,q in enumerate(BL):cv2.putText(o,str(bi+1),(q[0][0]-14,q[0][1]+16),0,.6,(0,0,255),2)
        cv2.putText(o,k,(8,o.shape[0]-10),0,.7,(0,120,0),2);ims.append(o)
    H=max(i.shape[0] for i in ims);rows=[];cur=[];cw=0
    for i in ims:
        i=cv2.copyMakeBorder(i,0,H-i.shape[0],0,6,cv2.BORDER_CONSTANT,value=(180,180,180))
        if cw+i.shape[1]>2200 and cur:rows.append(np.hstack(cur));cur=[];cw=0
        cur.append(i);cw+=i.shape[1]
    rows.append(np.hstack(cur));W=max(r.shape[1] for r in rows);cv2.imwrite(sys.argv[2],np.vstack([cv2.copyMakeBorder(r,0,6,0,W-r.shape[1],cv2.BORDER_CONSTANT,value=(180,180,180)) for r in rows]))

elif __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    ks=sys.argv[1:] or [k for k in R if k not in HEAVY and k not in('47.1','15 net (lower)') and k.split('.')[0] not in('1','2')]
    with ProcessPoolExecutor(8) as ex:
        for r in ex.map(build,ks):print(*r)
