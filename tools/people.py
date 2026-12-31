"""The six friends in the last panel (47.1), lifted with every tone the comic gave them, as light on transparency.  -> project/assets/people.png"""
import sys,cv2,numpy as np;sys.path.insert(0,'project/story');import storyboard as B
S=cv2.imread('source/internet_friends_2x.png',0);x,y,w,h=B.RECT['47.1'];g=S[y+4:y+h-4,x+4:x+w-4];U=6
P=g[412:500,560:800].astype('float32');b=cv2.resize(P,None,fx=U,fy=U,interpolation=cv2.INTER_CUBIC);s=cv2.GaussianBlur(b,(0,0),1.7);s=s+1.1*(s-cv2.GaussianBlur(s,(0,0),6))
floor=34;a=np.clip((s-floor)/(255-floor),0,1);near=cv2.dilate((b>62).astype('uint8'),cv2.getStructuringElement(2,(25,25))).astype('float32');a*=cv2.GaussianBlur(near,(0,0),5)
o=np.full((*a.shape,4),255,'uint8');o[...,3]=np.round(np.clip(a*1.06,0,1)*255);cv2.imwrite('project/assets/people.png',o);print(o.shape)
