import sys
import numpy as np
from PIL import Image
from sek import seg
from netz import *   # stl, fillmask aus v
def m(T,ax,c,b,sc=12):
    u,v=[i for i in range(3) if i!=ax]; return fillmask(seg(T,ax,c)[:,:,[u,v]],b[0],b[2],sc,int((b[1]-b[0])*sc),int((b[3]-b[2])*sc))
A=stl(sys.argv[1]);B=stl(sys.argv[2]); L=[]
for ax,c,b in((2,-31,(-28,28,-56,-14)),(2,-29,(-28,28,-56,-14)),(2,-26,(-28,28,-56,-14))):
    a,n=m(A,ax,c,b),m(B,ax,c,b); I=np.full(a.shape+(3,),255,np.uint8); I[n]=(70,110,160); I[a&~n]=(255,120,120); I[n&~a]=(60,190,60); L.append(I)
for c in(2.,6.):
    b=(-56,0,-35,-7); a,n=m(A,0,c,b),m(B,0,c,b); I=np.full(a.shape+(3,),255,np.uint8); I[n]=(70,110,160); I[a&~n]=(255,120,120); I[n&~a]=(60,190,60); L.append(I[::-1])
H=max(i.shape[0] for i in L); Image.fromarray(np.vstack([np.hstack(L[:3]),np.hstack([np.pad(i,((0,H-i.shape[0]),(0,0),(0,0)),constant_values=200) for i in L[3:]]+[np.full((H,672,3),200,np.uint8)])])).save(sys.argv[3])
