"""Builds the site's typeface from the comic's own lettering: every letter is a traced glyph from the page, up to three versions each, rotated as you type.
   .venv/bin/python tools/build_font.py   ->  site/assets/internet-friends.woff2"""
import json,numpy as np,cv2
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
T="""10.4/0/0|HI. I'M NEW.
10.4/1/0|I TRIED SO HARD
12.1/0/0|OH, YOU AGAIN.
12.3/0/1|THE NARNIA BOOKS,
12.3/0/3|WERE CHRISTIAN.
12.4/0/0|THOSE LATER BOOKS
12.4/0/1|DID GET WEIRD.
12.4/1/1|GET KICKED OUT OF
12.4/1/3|MAKEUP AND BOYS?
12.4/2/0|BASICALLY!
13.1/2/1|I WAS SO DISAPPOINTED.
13.3/0/0|MY FANTASY RECIPE
13.3/0/3|MAKE IT PROPERLY.
13.4/2/1|IS REALLY WELL
14.1/0/1|LOOKS AMAZING.
14.1/0/3|NOT TOO HARD!
15f/0/0|WAIT, HOW IS
15f/0/1|IT 2:30 AM?!
19.1/1/1|GOING TO ERUPT
19.1/1/2|ANY TIME SOON.
19.1/2/0|IT'S JUST COOL.
19.2/0/0|THERE'S ACTUALLY EVIDENCE
21.1/1/2|WEIRD CORNERS OF
21.1/1/3|THE INTERNET.
21.3/0/2|BY A FEW CLOSED-
21.3/0/3|SOURCE PLATFORMS.
21.3/1/0|SOON IT WON'T HAVE
21.3/1/3|BIG WALLED GARDENS.
25.3/0/0|MAN, WHAT WEIRD
25.3/0/1|COMMUNITIES ARE YOU
25.3/0/2|HANGING OUT IN NOW?
25.3/1/0|I'M NOT HANGING OUT
25.3/1/2|ALL ANYONE ON MY
26.2/0/3|HATHAWAY FOR
26.2/0/4|SOME REASON.
26.3/0/5|TESTIMONY.
26.4/0/1|CORPORATE PLATFORMS.
26.4/1/1|OPEN-SOURCE FEDERATED
26.4/1/2|SYSTEM I'M DEVELOPING.
28.3/0/0|A BIG WALL OF TEXT USED
28.3/1/0|SOMETIMES THEY WERE ALL
28.4/0/3|FAUCET RUNNING.
29.1/2/2|OF WRITING!
29.4/0/2|OF ONE YES/NO
30.1/0/2|AND SIGN YOUR NAME
30.2/0/3|THEY'RE NOT THERE.
30.2/1/0|IT'S JUST WORK YOU
30.3/0/0|WHEN YOU GET AN AI EMAIL,
30.3/0/1|HOW OFTEN WOULD YOU RATHER
30.3/0/3|WROTE TO GENERATE IT?
30.3/1/0|I MEAN, ALWAYS...
30.4/0/1|AI READ THEIR EMAIL,
34.1/0/0|HOW ARE YOU TODAY?
34.3/0/1|WHATEVER YOU WANT. NO
34.3/0/2|PRESSURE, NO JUDGEMENT.
39.3/1/1|COOL PERSON ONLINE
39.4/0/4|KNOW THEM IRL.
4.1/1/1|DO YOU LIVE?
4.2/2/1|DOES VIRGINIA
4.2/2/2|HAVE FIREFLIES?
4.2/4/0|OOH, JEALOUS!
40.2/0/0|YEAH, SOME KIND OF,
42.1/1/1|THE CLIENTS. NOW WE SIGN
42.2/0/2|SECURE LINKS...
42.4/0/1|OF THE PEOPLE
45.2/2/0|GREAT STARGAZING
45.2/2/1|OUTSIDE THE CITIES.
45.2/3/0|OOH, JEALOUS!
5.2/0/1|THIS PICTURE!
5.4/0/1|THIS GAME!
6.1/1/1|SAILOR SCOUT?
6.1/2/1|WHAT THAT IS.
6.2/1/2|IN TROUBLE.
8.1/0/1|TO WIN A FREE iPOD?
9.1/0/0|HEY! READ THE CHAT
9.4/1/0|INSTALLING...
15.1/0/0|I QUESTION THE GEOLOGY OF
15.1/1/0|MAYBE THERE'S A MANTLE
15.1/1/2|YELLOWSTONE SUPERVOLCANO.
7.13|"""
RIG={}
import glob
for f in glob.glob('project/assets/rig/*.json'):r=json.load(open(f));RIG[r['k']]=r
pool={}
def merge(G):                                                        # a dot belongs to the stroke above it
    G=sorted(G,key=lambda g:g['b'][0]);o=[]
    for g in G:
        x,y,w,h=g['b'];q=next((q for q in o if min(q[2],x+w)-max(q[0],x)>.6*min(w,q[2]-q[0]) and (h<9 or q[3]-q[1]<9 or min(q[3],y+h)-max(q[1],y)<0) and min(w,q[2]-q[0])<9),None)
        if q:q[0]=min(q[0],x);q[1]=min(q[1],y);q[2]=max(q[2],x+w);q[3]=max(q[3],y+h);q[4]+=g['p']
        else:o.append([x,y,x+w,y+h,list(g['p'])])
    return sorted(o,key=lambda q:q[0]+q[2])
W0=dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZi.,!?'-/:0235",[.78,.68,.72,.72,.66,.62,.76,.70,.36,.62,.70,.58,.92,.78,.80,.66,.82,.70,.64,.76,.72,.70,1.02,.72,.72,.70,.2,.14,.16,.16,.56,.12,.40,.45,.14,.6,.6,.6,.6]))
def align(M,s,cap):                                                  # which strokes are which letters, when neighbours touch
    n,m=len(s),len(M);D=np.full((m+1,n+1),1e9);D[0,0]=0;B={};gap=.13
    for i in range(1,m+1):
        w=(M[i-1][2]-M[i-1][0])/cap
        for j in range(1,n+1):
            for k in range(1,min(j,6)+1):
                if ' ' in s[j-k:j].strip():continue
                t=s[j-k:j]
                if t.strip()=='':continue
                e=sum(W0[c] for c in t if c!=' ')-.04*(len(t.strip())-1);sp=t[0]==' ' ;g=(M[i-1][0]-M[i-2][2])/cap if i>1 else None
                if t[-1]==' ':continue
                q=((w-e)/.10)**2+(k>1)*1.0
                if g is not None:q+=((g-(.42 if sp else .10))/.12)**2 if (sp or g>.05) else 0
                if D[i-1,j-k]+q<D[i,j]:D[i,j]=D[i-1,j-k]+q;B[i,j]=k
    o=[];i,j=m,n
    if D[m,n]>1e8:return None
    while i:
        k=B[i,j];o.append((i-1,s[j-k:j].strip()));i-=1;j-=k
    return o[::-1],D[m,n]/m
ok=bad=0
for row in T.splitlines():
    a,_,s=row.partition('|')
    if not s:continue
    k,i,l=a.rsplit('/',2)
    if int(i)>=len(RIG[k]['blocks']):continue
    M=merge([g for g in RIG[k]['blocks'][int(i)]['g'] if g['l']==int(l)]);cap=np.median([m[3]-m[1] for m in M]);r=align(M,s,cap)
    if not r or r[1]>2.2:bad+=1;print('skip',s,len(M),r and round(r[1],1));continue
    ok+=1;big=[M[i] for i,t in r[0] if t.isalpha() and t not in'JQiY'];base=np.median([m[3] for m in big]);cap=np.median([m[3]-m[1] for m in big])
    for i,t in r[0]:
        if len(t)==1:m=M[i];pool.setdefault(t,[]).append((cap,m,base,(m[2]-m[0])/cap,(m[3]-m[1])/cap,k))
pool.pop('i',None);print('lines used',ok,'skipped',bad,{k:len(v) for k,v in sorted(pool.items())})
CAP=700;NAME={'.':'period',',':'comma','!':'exclam','?':'question',"'":'quotesingle','-':'hyphen','/':'slash',':':'colon'}
GL={}                                                                # name -> (contours in font units, width)
def add(n,C):
    x0=min(c[:,0].min() for c in C);x1=max(c[:,0].max() for c in C);GL[n]=[c-[x0,0] for c in C],x1-x0
for ch,v in pool.items():
    if ch in"0235689":continue
    md=np.median([[q[3],q[4]] for q in v],axis=0);v=sorted(v,key=lambda q:abs(q[3]-md[0])*1.4+abs(q[4]-md[1])*2+abs(q[1][3]-q[2])/q[0]*(ch.isalpha() and ch not in'JQ'))
    def nick(q):                                                     # thin leftovers of a neighbour show up when the shape is opened with a pen-sized disc
        im=np.zeros((180,220),'uint8');f=110/q[0];P=[np.round(np.stack([(np.array(p).reshape(-1,2)[:,0]-q[1][0])*f+30,(np.array(p).reshape(-1,2)[:,1]-q[1][1])*f+30],1)).astype(int) for p in q[1][4]];cv2.fillPoly(im,P,1)
        o=cv2.dilate(cv2.morphologyEx(im,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(9,9))),np.ones((5,5),'uint8'));n,l,s_,_=cv2.connectedComponentsWithStats(((im>0)&(o==0)).astype('uint8'));return max([0]+[s_[i][4] for i in range(1,n)])
    if ch.isalpha():v=[q for q in v if nick(q)<9] or sorted(v,key=nick)[:1]
    v=[q for i,q in enumerate(v) if i not in {'O':[1],'D':[2],'W':[1]}.get(ch,[])]            # three rejects, by eye
    if ch in'.,':v=v[:1]
    for n,(cap,m,base,*_) in enumerate(v[:3]):
        f=CAP/cap;C=[]
        for p in m[4]:q=np.array(p,float).reshape(-1,2);C.append(np.stack([q[:,0]*f,(base-q[:,1])*f],1))
        if ch in",'":ar=[abs(cv2.contourArea(c[::3].astype('float32'))) for c in C];C=[C[int(np.argmax(ar))]]
        if ch.isalpha() or ch in'/-':                                 # keep the letter and its holes, not slivers of its neighbours
            ar=[abs(cv2.contourArea(c[::3].astype('float32'))) for c in C];M0=C[int(np.argmax(ar))];pg=M0[::3].astype('float32');C=[c for c in C if c is M0 or cv2.pointPolygonTest(pg,(float(c[0,0]),float(c[0,1])),False)>0]
        add((NAME.get(ch,ch))+('' if n==0 else f'.a{n}'),C)
abc=json.load(open('project/assets/art.json'))['abc']
for ch in'023568':
    g=abc[ch];f=CAP/g['h'];add({'0':'zero','2':'two','3':'three','5':'five','6':'six','8':'eight'}[ch],[np.stack([np.array(p,float).reshape(-1,2)[:,0]*f,-np.array(p,float).reshape(-1,2)[:,1]*f],1) for p in g['p']])
g=GL['six'];h=700;add('nine',[np.stack([g[1]-c[:,0],h-c[:,1]],1) for c in g[0]])
# the few characters the comic never needed: one pen, the same weight, a slightly unsteady hand
rng=np.random.RandomState(7);PEN=92
def pen(n,strokes,w=PEN):
    S=4;im=np.zeros((1400//S*2,1400//S*2),'uint8')
    for s in strokes:
        s=np.array(s,float);t=np.linspace(0,len(s)-1,60);x=np.interp(t,range(len(s)),s[:,0]);y=np.interp(t,range(len(s)),s[:,1]);k=np.ones(9)/9
        if len(s)>3:x=np.convolve(np.pad(x,4,'edge'),k,'valid');y=np.convolve(np.pad(y,4,'edge'),k,'valid')
        x=x+7*np.sin(t*2.1+rng.rand()*6);y=y+6*np.sin(t*1.7+rng.rand()*6);P=np.round(np.stack([(x+300)/S*2*8,(1000-y)/S*2*8],1)).astype(int)
        cv2.polylines(im,[P],False,255,int(w/S*2),cv2.LINE_AA,3)
    im=cv2.GaussianBlur(im,(0,0),2.2);cs,_=cv2.findContours((im>127).astype('uint8'),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);C=[]
    for c in cs:
        c=c[:,0,:].astype(float);N=max(8,len(c)//9);c=c[np.linspace(0,len(c),N,endpoint=False).astype(int)];c=np.stack([c[:,0]*S/2-300,1000-c[:,1]*S/2],1);nx=np.roll(c,-1,0);pv=np.roll(c,1,0);nn=np.roll(c,-2,0);o=[c[0]]
        for i in range(N):o+=[c[i]+(nx[i]-pv[i])/6,nx[i]-(nn[i]-c[i])/6,nx[i]]
        C.append(np.array(o))
    add(n,C)
pen('one',[[(60,560),(190,690),(185,20)]]);pen('four',[[(250,690),(40,260),(420,270)],[(330,450),(315,10)]]);pen('seven',[[(30,670),(390,680),(150,10)]])
pen('ampersand',[[(460,40),(150,480),(170,640),(290,670),(330,560),(90,260),(60,120),(180,20),(330,80),(450,300)]]);pen('parenleft',[[(180,760),(60,560),(40,300),(80,60),(190,-90)]]);pen('parenright',[[(40,760),(160,560),(180,300),(140,60),(30,-90)]])
pen('quotedbl',[[(40,720),(30,520)],[(190,720),(180,520)]]);pen('plus',[[(220,520),(215,140)],[(40,330),(400,335)]]);pen('percent',[[(420,690),(60,10)],[(110,660),(40,580),(110,500),(180,580),(110,660)],[(380,200),(310,110),(380,30),(450,110),(380,200)]]);pen('numbersign',[[(180,680),(110,20)],[(370,680),(300,20)],[(40,460),(460,470)],[(20,240),(440,250)]])
pen('endash',[[(20,310),(380,320)]]);pen('multiply',[[(50,500),(330,170)],[(330,500),(50,170)]]);pen('arrowright',[[(20,320),(520,330)],[(370,500),(530,330),(370,160)]]);pen('at',[[(400,430),(300,480),(220,340),(300,220),(410,330),(420,460),(430,260),(530,230),(600,400),(500,630),(280,660),(80,500),(60,250),(200,40),(450,40)]]);pen('semicolon',[[(80,430),(82,432)],[(90,90),(50,-90)]]);pen('underscore',[[(0,-60),(420,-60)]])
for a,b in(('quoteright','quotesingle'),('emdash','endash')):GL[a]=GL[b]
order=['.notdef','space']+sorted(GL);SB=52;adv={'.notdef':500,'space':290};UP=json.loads(json.dumps({}))
cs={}
for n in order:
    C,w=GL.get(n,([],0));W=adv.get(n,int(w+2*SB));adv[n]=W;pen_=T2CharStringPen(W,None)
    for c in C:
        c=np.round(c+[SB,0]).astype(int)
        pen_.moveTo(tuple(map(int,c[0])))
        for i in range(1,len(c)-2,3):pen_.curveTo(*[tuple(map(int,q)) for q in c[i:i+3]])
        pen_.closePath()
    cs[n]=pen_.getCharString()
fb=FontBuilder(1000,isTTF=False);fb.setupGlyphOrder(order);cm={32:'space',160:'space'}
U={v:k for k,v in NAME.items()}|dict(zero='0',one='1',two='2',three='3',four='4',five='5',six='6',seven='7',eight='8',nine='9',ampersand='&',parenleft='(',parenright=')',quotedbl='"',plus='+',percent='%',numbersign='#',endash='–',emdash='—',multiply='×',arrowright='→',at='@',semicolon=';',underscore='_',quoteright='’')
for n in order:
    if '.' in n or n=='space':continue
    ch=U.get(n,n);cm[ord(ch)]=n
    if len(n)==1 and n.isalpha():cm[ord(n.lower())]=n
cm[ord('‘')]='quotesingle';cm[ord('“')]=cm[ord('”')]='quotedbl'
fb.setupCharacterMap(cm);fb.setupCFF('InternetFriends',{'FullName':'Internet Friends'},cs,{});fb.setupHorizontalMetrics({n:(adv[n],SB) for n in order});fb.setupHorizontalHeader(ascent=900,descent=-250)
fb.setupNameTable(dict(familyName='Internet Friends',styleName='Regular',copyright='Letterforms traced from xkcd 3338 by Randall Munroe, CC BY-NC 2.5'));fb.setupOS2(sTypoAscender=900,sTypoDescender=-250,usWinAscent=950,usWinDescent=300,sCapHeight=700,sxHeight=700);fb.setupPost()
# optical kerning from the real outlines
def prof(n):
    C,w=GL[n];im=np.zeros((110,140),'uint8')
    for c in C:cv2.fillPoly(im,[np.round(np.stack([c[:,0]/10+5,85-c[:,1]/10],1)).astype(int)],1)
    L=np.array([np.argmax(r) if r.any() else 99 for r in im])-5.;Rr=np.array([w/10+5-(139-np.argmax(r[::-1])) if r.any() else 99 for r in im]);return L,Rr
pr={n:prof(n) for n in GL};lt=[n for n in GL if len(n)==1];ex=['period','comma','quotesingle','exclam','question'];fam=lambda n:'[%s]'%' '.join(m for m in GL if m==n or m.startswith(n+'.'));k=[]
for a in lt+ex:
    for b in lt+ex:
        d=np.minimum(pr[a][1],35)+np.minimum(pr[b][0],35);d=np.minimum(d,np.minimum(np.roll(d,4),np.roll(d,-4)));g=d.min()*.6+np.sort(d)[:55].mean()*.4;v=-int(np.clip((g-3.2)*8,-10,115))
        if abs(v)>9:k.append(f'pos {fam(a)} {fam(b)} {v};')
s1=[n for n in GL if len(n)==1 and n+'.a1' in GL and n+'.a2' in GL];c=lambda e:'[%s]'%' '.join(n+e for n in s1)
addOpenTypeFeaturesFromString(fb.font,f"feature calt {{ sub {c('')} {c('')}' by {c('.a1')}; sub {c('.a1')} {c('')}' by {c('.a2')}; }} calt;\nfeature kern {{ {' '.join(k)} }} kern;")
fb.font.flavor='woff2';fb.save('site/assets/internet-friends.woff2');import os;print(len(order),'glyphs',len(k),'kerns',os.path.getsize('site/assets/internet-friends.woff2')//1024,'KB','missing',[c for c in'ABCDEFGHIJKLMNOPQRSTUVWXYZ' if c not in GL])
