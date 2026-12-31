"""Build project/assets/*.json: traced sprites, head/bubble rings, crowd sprites, lettering alphabet."""
import json,cv2,numpy as np,sys
sys.path.insert(0,'tools')
import trace as T
from concurrent.futures import ProcessPoolExecutor
S=T.SRC
def poly_sil(name,o): return o
spec={
 'desk':dict(r=[20,176,150,174],poly=[[79,170],[170,170],[170,352],[79,352],[79,288],[60,276],[60,246],[90,246],[90,170]],sil=1,o=[0,0]),
 'mom':dict(r=[85,54,180,68],text=1,o=[0,0]),'mom_t':dict(r=[180,126,30,80],o=[0,0]),
 'okay':dict(r=[276,162,168,102],text=1,o=[0,0]),'okay_l':dict(r=[384,264,14,18],o=[0,0]),
 'need':dict(r=[274,282,182,68],text=1,o=[0,0]),'okay_t':dict(r=[408,111,48,45],o=[0,0]),'okay_b':dict(r=[442,92,22,40],o=[0,0]),
 'modem':dict(r=[1188,22,250,90],text=1,o=[1227,6]),'modem_l':dict(r=[1300,110,14,22],o=[1227,6]),
 'welcome':dict(r=[1238,132,156,32],text=1,o=[1227,6]),'bolt':dict(r=[1306,164,20,44],o=[1227,6]),'spark':dict(r=[1306,194,26,32],o=[1227,6]),
 'whee':dict(r=[560,898,108,36],text=1,o=[0,0]),'whee_t':dict(r=[610,928,16,18],o=[0,0]),
 'blob':dict(r=[906,881,180,164],o=[0,0],big=150),
 'f1':dict(r=[952,895,50,38],sil=1),'f2':dict(r=[1004,916,48,36],sil=1),'f3':dict(r=[942,970,38,52],sil=1),'f4':dict(r=[976,982,32,50],sil=1),'f5':dict(r=[1016,961,46,50],sil=1),
 'other':dict(r=[946,1096,56,28],sil=1),
 'sheHeadS':dict(r=[134,19594,45,34],sil=1,cut=1,o=[154,19625],poly=[[134,19594],[180,19594],[180,19622],[166,19627],[158,19626],[150,19624],[134,19616]]),'she':dict(r=[128,19594,72,76],sil=1,o=[0,19413]),'he':dict(r=[202,19594,42,82],sil=1,o=[0,19413]),
 'notf':dict(r=[108,19480,190,72],text=1,o=[0,19413]),'notf_t':dict(r=[206,19556,18,38],o=[0,19413]),
 'sheHead':dict(r=[888,19140,160,160],cut=1,sil=1,o=[964,19288],poly=[[880,19140],[1060,19140],[1060,19292],[1000,19298],[978,19297],[968,19291],[955,19289],[935,19284],[880,19250]]),
 'recipe':dict(r=[1050,19280,80,90],cut=1,sil=1,o=[1064,19327],poly=[[1078,19283],[1123,19296],[1124,19304],[1101,19364],[1054,19351]]),
 'missB':dict(r=[822,19490,200,125],t=60,o=[934,19613],big=150,sil=1),'miss':dict(r=[842,19512,162,66],t=60,text=1,o=[934,19613]),
}
def ring(cx,cy,rmin,rmax,n=48,thr=128,outer=False):
    out=[]
    for i in range(n):
        a=2*np.pi*i/n;rs=np.arange(rmin,rmax,.25)
        xs=cx+rs*np.cos(a);ys=cy+rs*np.sin(a)
        v=cv2.remap(S[int(cy-rmax-4):int(cy+rmax+5),int(cx-rmax-4):int(cx+rmax+5)],(xs-int(cx-rmax-4)).astype('float32')[None],(ys-int(cy-rmax-4)).astype('float32')[None],cv2.INTER_LINEAR)[0]
        d=np.where(v<thr)[0]
        if len(d)==0: out.append(None);continue
        if outer:
            e=d[-1];k=e
            while k>0 and v[k-1]<thr and rs[e]-rs[k]<5: k-=1
            out.append(float((rs[k]+rs[e])/2));continue
        k=d[0];e=k
        while e+1<len(v) and v[e+1]<thr and rs[e]-rs[k]<6: e+=1
        out.append(float((rs[k]+min(rs[e],rs[k]+5))/2))
    # fill/median smooth outliers
    v=np.array([np.nan if o is None else o for o in out]);i=np.arange(n);ok=~np.isnan(v);v=np.interp(i,i[ok],v[ok],period=n)
    med=np.array([np.median(v[np.arange(j-2,j+3)%n]) for j in i]);v=np.where(abs(v-med)>1.2,med,v)
    return [round(float(q),2) for q in v]
rings={'kid':ring(206,236,12,30),'kidSit':ring(584,217,12,32),'kidLean':ring(1265,218,12,30),
 'face':ring(1322,19206,50,95),'man':ring(225,19610,7,20),
 'bub0':ring(176,956,30,42,outer=True),'bub1':ring(445,932,26,36,outer=True),'bub2':ring(513,1058,27,39,outer=True),'bub3':ring(637,980,28,41,outer=True),'bub4':ring(838,860,27,37,outer=True),'bubO':ring(970,1110,20,39,outer=True),
 'bubKid':ring(188,937,5,15)}
AG=[(6,19418,346,366),(6,17116,884,428),(1128,17572,346,366),(6,17966,1468,575),(6,22819,719,562),(754,22819,720,562)]
def agents():
    c=[]
    for x,y,w,h in AG:
        g=S[y:y+h,x:x+w];m=((g<170)).astype('uint8');n,l,s,_=cv2.connectedComponentsWithStats(m,connectivity=8)
        for i in range(1,n):
            bx,by,bw,bh,ar=s[i]
            if not(38<max(bw,bh)<95 and min(bw,bh)>22 and 380<ar<1500): continue
            if bx<3 or by<3 or bx+bw>w-3 or by+bh>h-3: continue
            px=g[l==i]
            if px.min()<55: continue # black = human
            k=(l==i).astype('uint8');cn,_h=cv2.findContours(k,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);f=np.zeros_like(k);cv2.drawContours(f,cn,-1,1,-1)
            inner=[j for j in np.unique(l[f>0]) if j>0 and s[j][4]<ar]
            small=[j for j in inner if j!=i]
            if len(small)<2: continue # need a face
            c.append((x,y,w,h,i,small,[int(v) for v in s[i]]))
    return c
def ag_trace(q):
    x,y,w,h,i,small,(bx,by,bw,bh,ar)=q
    g=S[y:y+h,x:x+w];m=((g<170)).astype('uint8');n,l,s,_=cv2.connectedComponentsWithStats(m,connectivity=8)
    k=cv2.dilate(np.isin(l,[i,*small]).astype('uint8'),np.ones((5,5),'uint8'))
    p=6;y0,x0=max(0,by-p),max(0,bx-p);sl=np.s_[y0:by+bh+p,x0:bx+bw+p]
    crop=np.where(k>0,g,255).astype('uint8')[sl];ox,oy=bx+bw/2-x0,by+bh/2-y0
    P=T.trace_mask(crop,170,-ox,-oy)
    b=np.where((l==i),0,255).astype('uint8')[sl];big=cv2.copyMakeBorder(b,1,1,1,1,cv2.BORDER_CONSTANT,value=255);mk=np.zeros((big.shape[0]+2,big.shape[1]+2),'uint8');cv2.floodFill(big,mk,(0,0),77)
    sil=T.trace_mask(np.where(big[1:-1,1:-1]==77,255,0).astype('uint8'),128,-ox,-oy)
    return dict(w=bw,h=bh,p=P,s=sil)
def glyph(q):
    x,y,w,h=q;c=S[y-4:y+h+4,x-4:x+w+4];return dict(w=w,h=h,p=T.trace_mask(c,175,-4-w/2,-4-h/2))
CR=[(1153,1038,216,38),(778,5400,240,120),(622,8170,230,110),None,None,(1014,17855,440,40),(276,162,168,102)]
ABC={'W':(0,6),'H':(0,7),'A':(0,11),'/':(0,1),'B':(6,5),'U':(6,6),'T':(6,3),'O':(6,1),'N':(6,8),'L':(6,12),'Y':(6,9),'F':(6,10),'E':(6,19),'.':(6,23),'0':(2,24),'2':(2,5),'3':(2,23),'5':(2,20),'6':(2,21),'8':(2,17),'P':(1,26),'C':(2,30),'D':(2,16)}
def letter(q):
    ch,(ci,j)=q;x,y,w,h=CR[ci];g=S[y:y+h,x:x+w];n,l,s,_=cv2.connectedComponentsWithStats((g<128).astype('uint8'),connectivity=8)
    bx,by,bw,bh,_a=s[j];k=cv2.dilate((l==j).astype('uint8'),np.ones((5,5),'uint8'))*(1-cv2.dilate(((l>0)&(l!=j)).astype('uint8'),np.ones((3,3),'uint8')));m=np.pad(np.where(k>0,g,255).astype('uint8'),6,constant_values=255)[by:by+bh+12,bx:bx+bw+12]
    return ch,dict(w=int(bw),h=int(bh),p=T.trace_mask(m,128,-6,-6-int(bh)))
if __name__=='__main__':
    with ProcessPoolExecutor(9) as ex:
        res=dict(ex.map(T.job,spec.items()))
        ag=agents();print('agents',len(ag))
        rs=np.random.RandomState(4);ag=[ag[i] for i in rs.permutation(len(ag))[:26]];A=list(ex.map(ag_trace,ag))
        x,y,w,h=380,19419,345,366;g=S[y:y+h,x:x+w];n,l,s,_=cv2.connectedComponentsWithStats((g<175).astype('uint8'),connectivity=8)
        gl=[(int(x+a),int(y+b),int(c),int(d)) for a,b,c,d,e in s[1:] if 10<max(c,d)<26 and min(c,d)>7 and a>2 and b>2 and a+c<w-3 and b+d<h-3 and g[b:b+d,a:a+c].min()>50]
        gl=gl[::max(1,len(gl)//20)][:20];G=list(ex.map(glyph,gl))
    abc=dict(map(letter,ABC.items()))
    def at(ch,sp,i):
        r=spec[sp];ox,oy=r['o'];g=res[sp]['glyphs'][i]['b'];CR[4]=(r['r'][0],r['r'][1],r['r'][2],r['r'][3]);x,y,w,h=CR[4]
        n,l,s,_=cv2.connectedComponentsWithStats((S[y:y+h,x:x+w]<128).astype('uint8'),connectivity=8);cx,cy=g[0]+ox-x,g[1]+oy-y
        j=min(range(1,n),key=lambda j:abs(s[j][0]-cx)+abs(s[j][1]-cy)+abs(s[j][2]-g[2])+abs(s[j][3]-g[3]));abc[ch]=letter((ch,(4,j)))[1]
    at('M','notf',12);at('R','notf',7);at('I','notf',15);at('S','miss',3)
    for ch,r,o,w in(('X',[794,5418,14,26],[794,5443],14),('K',[816,5453,17,28],[818,5479],15)):abc[ch]=dict(w=w,h=25,p=[q for q in T.job((ch,dict(r=r,cut=1,o=o)))[1]['p'] if min(max(q[::2])-min(q[::2]),max(q[1::2])-min(q[1::2]))>5])
    json.dump(dict(sprites=res,rings=rings,abc=abc),open('project/assets/art.json','w'),separators=(',',':'))
    json.dump(dict(agents=A,glyphs=G),open('project/assets/crowd.json','w'),separators=(',',':'))
    for k,v in res.items(): print(k,len(v['p']) if 'p' in v else ('text',len(v['glyphs'])),end=' | ')
    print({k:(min(v),max(v)) for k,v in rings.items()})
