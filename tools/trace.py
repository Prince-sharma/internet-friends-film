"""Trace regions of the original 2x comic into vector sprites (cubic outlines).
Usage: python tools/trace.py tools/sprites_poc.json project/assets/sprites.json"""
import cv2,json,sys,numpy as np,potrace
from concurrent.futures import ProcessPoolExecutor
SRC=cv2.imread('source/internet_friends_2x.png',0)
UP=4
def comps_in(rect,thr,pad=0):
    x,y,w,h=rect
    m=(SRC[y-pad:y+h+pad,x-pad:x+w+pad]<thr).astype('uint8')
    n,l,s,_=cv2.connectedComponentsWithStats(m,connectivity=8)
    return m,n,l,s
def trace_mask(g,thr,ox,oy):
    """g: gray crop; returns list of subpaths [x0,y0,(6 numbers)*]"""
    big=cv2.resize(g,None,fx=UP,fy=UP,interpolation=cv2.INTER_CUBIC)
    big=cv2.GaussianBlur(big,(0,0),1.6)
    bm=potrace.Bitmap(big>=thr); pl=bm.trace(turdsize=6,alphamax=1.1,opttolerance=.4)
    out=[]
    f=lambda p:(round(p.x/UP+ox,2),round(p.y/UP+oy,2))
    for c in pl:
        s=f(c.start_point);a=[*s];cur=s
        for seg in c.segments:
            e=f(seg.end_point)
            if seg.is_corner:
                k=f(seg.c);a+=[*cur,*k,*k,*k,*e,*e]
            else: a+=[*f(seg.c1),*f(seg.c2),*e]
            cur=e
        out.append(a)
    return out
def job(it):
    name,d=it
    x,y,w,h=d['r'];thr=d.get('t',128);p=6
    y0,x0=max(0,y-p),max(0,x-p)
    crop=SRC[y0:y+h+p,x0:x+w+p].copy()
    keep=np.zeros_like(crop,bool)
    m=(crop<min(250,thr+90)).astype('uint8')
    n,l,s,_=cv2.connectedComponentsWithStats((crop<thr).astype('uint8'),connectivity=8)
    comps=[]
    for i in range(1,n):
        bx,by,bw,bh,ar=s[i]
        if ar<3: continue
        inside=bx+x0>=x-1 and by+y0>=y-1 and bx+bw+x0<=x+w+1 and by+bh+y0<=y+h+1
        if d.get('big') and max(bw,bh)<d['big']: continue
        if inside or d.get('cut'): comps.append(i)
    if d.get('dark') is not None: # keep only comps darker / lighter than level
        comps=[i for i in comps if (crop[l==i].min()<d['dark'])==(not d.get('inv',False))]
    ox,oy=d.get('o',[x,y])
    def paths(ids):
        k=np.isin(l,ids).astype('uint8');k=cv2.dilate(k,np.ones((5,5),'uint8'))
        c=np.where(k>0,crop,255).astype('uint8')
        if 'poly' in d:
            pm=np.zeros_like(c);cv2.fillPoly(pm,[np.array(d['poly'],'int32')-[x0,y0]],1)
            c=np.where(pm>0,c,255).astype('uint8')
        if d.get('cut'):
            pm=np.zeros_like(c);pm[y-y0:y-y0+h,x-x0:x-x0+w]=1;c=np.where(pm>0,c,255).astype('uint8')
        return trace_mask(c,thr,x0-ox,y0-oy)
    out={'w':w,'h':h,'g':d.get('g',0)}
    if d.get('text'):
        L=[]
        for i in comps: bx,by,bw,bh,ar=s[i];L.append([i,bx+x0-ox,by+y0-oy,int(bw),int(bh)])
        # group into lines by vertical centre
        L.sort(key=lambda q:q[2]+q[4]/2);lines=[]
        for q in L:
            c=q[2]+q[4]/2
            if lines and abs(c-lines[-1]['c'])<d.get('lh',20) : lines[-1]['q'].append(q);qs=[z for z in lines[-1]['q'] if z[4]>12] or lines[-1]['q'];lines[-1]['c']=float(np.mean([z[2]+z[4]/2 for z in qs]))
            else: lines.append({'c':c,'q':[q]})
        G=[]
        for li,ln in enumerate(lines):
            for q in sorted(ln['q'],key=lambda q:q[1]): G.append({'l':li,'b':[float(v) for v in q[1:]],'p':paths([q[0]])})
        out['glyphs']=G
    else:
        out['p']=paths(comps)
        k=np.isin(l,comps).astype('uint8')
        if d.get('sil'):
            if 'poly' in d:
                pm=np.zeros_like(k);cv2.fillPoly(pm,[np.array(d['poly'],'int32')-[x0,y0]],1);k=k*pm
            c=np.where(k>0,0,255).astype('uint8');ff=c.copy();mask=np.zeros((ff.shape[0]+2,ff.shape[1]+2),'uint8')
            big=cv2.copyMakeBorder(ff,1,1,1,1,cv2.BORDER_CONSTANT,value=255);mask=np.zeros((big.shape[0]+2,big.shape[1]+2),'uint8')
            cv2.floodFill(big,mask,(0,0),77);sil=np.where(big[1:-1,1:-1]==77,255,0).astype('uint8')
            out['s']=trace_mask(sil,128,x0-ox,y0-oy)
    return name,out
if __name__=='__main__':
    spec=json.load(open(sys.argv[1]))
    with ProcessPoolExecutor(8) as ex: res=dict(ex.map(job,spec.items()))
    json.dump(res,open(sys.argv[2],'w'),separators=(',',':'))
    for k,v in res.items(): print(k,len(v.get('p',[])) if 'p' in v else [ (g['l']) for g in v['glyphs']].__len__(), len(json.dumps(v))//1024,'KB')
