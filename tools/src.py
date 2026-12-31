"""src.py out.png panel ...  : original panels side by side"""
import sys;sys.path[:0]=['project/story'];import storyboard as B,cv2,numpy as np
S=cv2.imread('project/source/internet_friends_2x.png',0)
if S is None:S=cv2.imread('source/internet_friends_2x.png',0)
P=[]
for k in sys.argv[2:]:
    x,y,w,h=B.RECT[k];i=S[y:y+h,x:x+w].copy();cv2.putText(i,k,(8,h-10),0,.7,90,2);P.append(i)
rows=[];row=[];W=0
for i in P:
    if W+i.shape[1]>1900 and row:rows.append(row);row=[];W=0
    row.append(i);W+=i.shape[1]+8
rows.append(row);out=[]
for r in rows:
    H=max(i.shape[0] for i in r);out.append(np.hstack([np.pad(i,((0,H-i.shape[0]),(0,8)),constant_values=128) for i in r]))
M=max(o.shape[1] for o in out);cv2.imwrite(sys.argv[1],np.vstack([np.pad(o,((0,8),(0,M-o.shape[1])),constant_values=128) for o in out]))
