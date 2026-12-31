"""contact sheet of rigs: blocks numbered, figures' points coloured by limb, neck/hip/limb joints marked"""
import json,sys,numpy as np,cv2
C=[(0,150,0),(200,120,0),(200,0,200),(0,160,220),(120,60,0),(90,90,220),(0,0,120)]
def one(k,S=1.5):
    j=json.load(open(f"project/assets/rig/{k}.json"));o=np.full((int(j['h']*S),int(j['w']*S),3),255,'uint8')
    def poly(P,c):
        cs=[]
        for q in P:cs.append((np.array([q[0:2]]+[q[i+4:i+6] for i in range(2,len(q),6)])*S*8).astype('int32'))
        if cs:cv2.fillPoly(o,cs,c,cv2.LINE_AA,3)
    for p in j['props']:
        if p.get('f'):poly(p['f'],(232,240,255) if p['t']=='bubble' else (240,232,232))
        poly(p['p'],{'bubble':(200,60,0),'dash':(0,120,255)}.get(p['t'],(120,120,120)))
    for i,b in enumerate(j['blocks']):
        for g in b['g']:poly(g['p'],(170,170,170))
        for t in b['t']:poly(t['p'],(0,0,255))
        cv2.putText(o,f"{i+1}>{'-' if b['sp'] is None else b['sp']}",(int(b['b'][0]*S),int(b['b'][1]*S+12)),0,.5,(0,0,255),1,cv2.LINE_AA)
    for i,f in enumerate(j['figs']):
        poly(f['f'],(245,245,220));poly(f['p'],(90,90,90))
        for q,w in zip(f['p'],f['w']):
            for a in range(0,len(q),2):
                L=w[a//2*3];cv2.circle(o,(int(q[a]*S),int(q[a+1]*S)),2,(0,0,255) if L==-2 else (0,0,0) if L==-1 else C[L%7],-1)
        for n,c in(('neck',(0,0,255)),('hip',(255,0,0))):
            if f[n]:cv2.circle(o,(int(f[n][0]*S),int(f[n][1]*S)),5,c,2)
        for L in f['limbs']:cv2.putText(o,L['k'][0]+str(int(L['l'])),(int(L['e'][0]*S),int(L['e'][1]*S)),0,.4,(0,0,0),1,cv2.LINE_AA)
        cv2.putText(o,str(i),(int(f['head'][0]*S)-5,int(f['head'][1]*S)+5),0,.6,(0,140,0),2)
    for e in j.get('ext',[]):cv2.polylines(o,[(np.array(e['p'])*S).astype('int32')],False,(0,0,200) if e['tw'] else (200,0,0),3)
    cv2.putText(o,k,(8,o.shape[0]-8),0,.7,(0,120,0),2);return o
ims=[one(k.replace(' ','_')) for k in sys.argv[2:]];rows=[];cur=[];cw=0
for i in ims:
    if cw+i.shape[1]>2600 and cur:rows.append(cur);cur=[];cw=0
    cur.append(i);cw+=i.shape[1]+6
rows.append(cur);out=[]
for r in rows:
    H=max(i.shape[0] for i in r);z=np.hstack([cv2.copyMakeBorder(i,0,H-i.shape[0]+6,0,6,cv2.BORDER_CONSTANT,value=(180,)*3) for i in r]);out.append(z)
W=max(z.shape[1] for z in out);cv2.imwrite(sys.argv[1],np.vstack([cv2.copyMakeBorder(z,0,0,0,W-z.shape[1],cv2.BORDER_CONSTANT,value=(180,)*3) for z in out]))
