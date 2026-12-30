# alt gegen neu je 0,2-mm-Schicht: wo aendert sich etwas, kommt freier Ueberhang dazu?   (braucht v.py aus ../../optimierung-v3/quellen)
import sys,numpy as np; from v import *; from scipy import ndimage as nd
K=cv2.getStructuringElement(cv2.MORPH_CROSS,(3,3)); auf=lambda m:cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,K)>0; dick=lambda m:cv2.dilate(m.astype(np.uint8),K,iterations=2)>0; cv2.setNumThreads(1)

def fillmask(sg,x0,y0,sc,W,H): # wie in v.py, ohne Python-Schleife
    A=(sg-[x0,y0])*sc; p,q=A[:,0],A[:,1]; f=p[:,1]>q[:,1]; p,q=np.where(f[:,None],q,p),np.where(f[:,None],p,q)
    r0=np.clip(np.ceil(p[:,1]-.5).astype(int),0,H); r1=np.clip(np.ceil(q[:,1]-.5).astype(int),0,H); c=np.maximum(r1-r0,0); i=np.repeat(np.arange(len(p)),c); r=np.arange(c.sum())-np.repeat(np.cumsum(c)-c,c)+r0[i]
    x=p[i,0]+(r+.5-p[i,1])*(q[i,0]-p[i,0])/(q[i,1]-p[i,1]); k=np.clip(np.ceil(x-.5).astype(int),0,W-1); return (np.cumsum(np.bincount(r*W+k,minlength=W*H).reshape(H,W),1)%2)>0
n=sys.argv[1]; h=.1; X0,Y0=-36.,-41.; W,H=720,820; n=n.replace('.stl',''); A=stl(n); B=stl('neu/'+n); mi=lambda T:(T.reshape(-1,3).min(0)+T.reshape(-1,3).max(0))/2; print('Versatz',(mi(A)-mi(B)).round(3)); B=B+(mi(A)-mi(B)); X0+=mi(A)[0]; u=dict(alt=0,neu=0); al=nl=None; ch=np.zeros((H,W)); mx=[]
import time; t0=time.time()
zA,zB=[(q[...,2].min(1),q[...,2].max(1)) for q in(A,B)]
for j,z in enumerate(np.arange(.1,A[...,2].max(),.2)):
    if j%50==0: print(j,round(time.time()-t0,1),flush=True)
    m=[]
    for T,(lo,hi) in((A,zA),(B,zB)): s=seg(T[(lo<z+.001)&(hi>z-.001)],2,z)[:,:,[0,1]]; m.append(fillmask(s,X0,Y0,1/h,W,H) if len(s) else np.zeros((H,W),bool))
    d=auf(m[0]^m[1]); ch+=d
    if al is not None:
        a=m[0]&~dick(al); b=m[1]&~dick(nl); u['alt']+=a.sum()*h*h; u['neu']+=b.sum()*h*h
        x=auf(b&~dick(a)); 
        if x.sum()*h*h>.3: mx.append((round(z,1),round(x.sum()*h*h,2)))
    al,nl=m
l,k=nd.label(nd.binary_dilation(ch>0,iterations=3)); print(n,'Ueberhang mm2',{q:round(v,1) for q,v in u.items()},'neue freie Stellen',mx)
for i,s in enumerate(nd.find_objects(l)): print('  geaendert x %.1f..%.1f Bild-y %.1f..%.1f mm3 %.2f'%(X0+s[1].start*h,X0+s[1].stop*h,Y0+s[0].start*h,Y0+s[0].stop*h,(ch[s]).sum()*h*h*.2))
