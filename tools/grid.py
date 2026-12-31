import cv2,sys
a=cv2.imread('source/internet_friends_2x.png',0)
def grid(out,x,y,w,h,s,step=20):
    c=cv2.resize(a[y:y+h,x:x+w],None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC);c=cv2.cvtColor(c,cv2.COLOR_GRAY2BGR)
    for gx in range((x//step+1)*step,x+w,step):
        cv2.line(c,((gx-x)*s,0),((gx-x)*s,h*s),(255,200,120) if gx%100 else (60,60,255),1); 
        if gx%(step*2)==0: cv2.putText(c,str(gx),((gx-x)*s+2,10),0,.36,(0,0,220),1)
    for gy in range((y//step+1)*step,y+h,step):
        cv2.line(c,(0,(gy-y)*s),(w*s,(gy-y)*s),(255,200,120) if gy%100 else (60,60,255),1)
        cv2.putText(c,str(gy),(0,(gy-y)*s-2),0,.36,(0,0,220),1)
    cv2.imwrite(out,c)
V='previews/'
if __name__=='__main__':
    o,*r=sys.argv[1:];grid(V+o,*map(int,r))
