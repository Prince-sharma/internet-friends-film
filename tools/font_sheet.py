import json,glob,os,sys,cv2,numpy as np
S=cv2.imread('source/internet_friends_2x.png',0);out=[]
for f in sorted(glob.glob('project/assets/rig/*.json')):
    r=json.load(open(f))
    for i,b in enumerate(r['blocks']):out.append((len(b['g']),r['k'],i,r['x'],r['y'],b['b']))
want=[tuple(a.split('/')) for a in sys.argv[2:]]
ims=[]
for n,k,i,x,y,b in out:
    if (k,str(i)) in want or not want:
        c=S[int((y+b[1]-4)*2):int((y+b[3]+4)*2),int((x+b[0]-4)*2):int((x+b[2]+4)*2)] if b[3]>0 else None
        ims.append((n,k,i,b,c))
if sys.argv[1]=='list':
    for n,k,i,b,c in ims:print(k,i,n,b,end=' ; ')
