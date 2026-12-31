"""Find every framed panel in the comic -> project/assets/panels.json  [[x,y,w,h],...] in 2x pixels, reading order."""
import cv2,numpy as np,json
S=cv2.imread('source/internet_friends_2x.png',0);D=(S<110).astype('uint8');H,W=S.shape
hz=cv2.morphologyEx(D,cv2.MORPH_OPEN,np.ones((1,120),'uint8'));vt=cv2.morphologyEx(D,cv2.MORPH_OPEN,np.ones((110,1),'uint8'))
def runs(m,ax):
    n,l,s,_=cv2.connectedComponentsWithStats(m,connectivity=8);return [tuple(int(v) for v in r[:4]) for r in s[1:]]
hs=[(x,y,w,h) for x,y,w,h in runs(hz,0) if h<14];vs=[(x,y,w,h) for x,y,w,h in runs(vt,1) if w<14];out=[]
for x,y,w,h in vs:                       # left edge
    for x2,y2,w2,h2 in vs:               # right edge
        if not(120<x2-x<=1480 and abs(y-y2)<8 and abs(h-h2)<14):continue
        top=[1 for a,b,c,d in hs if abs(b-y)<9 and a<=x+8 and a+c>=x2-4];bot=[1 for a,b,c,d in hs if abs(b+d-(y+h))<9 and a<=x+8 and a+c>=x2-4]
        if top and bot and not any(x+20<v[0]<x2-20 and abs(v[1]-y)<8 and abs(v[3]-h)<14 for v in vs):out.append((x,y,x2+w2-x,h))
P=sorted(set(out),key=lambda r:(r[1]//60,r[0]));json.dump(P,open('project/assets/panels.json','w'));print(len(P))
for r in P:print(r,end=' ')
