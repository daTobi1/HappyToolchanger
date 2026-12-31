import cv2,numpy as np
from v import *
F=lambda n:stl(S+'f/'+n+'.stl')
# n, Netz, Versatz (x,y,z), Farbe BGR
P=[('Cowl v3',F('Cowl_v3_T1'),(0,-75,0),(30,130,245)),('Luefter 3010',stl('t1/Luefter_3010'),(0,-38,0),(90,90,90)),('Hotend',stl('t1/Hotend_X1C'),(0,0,-38),(170,170,175)),
('Hotend-Mount v3',F('Hotend_Mount_v3_T1-T5'),(0,0,0),(40,170,250)),('Orbiter-Mount v3',F('Orbiter_Mount_v3_T1-T5'),(0,0,32),(60,110,225)),
('Spacer 5 mm',stl('t1/Distanzplatte_5_mm'),(0,28,0),(160,160,160)),('Backplate v3',F('Backplate_mag'),(0,62,0),(30,130,245)),('Eddy-Sensor',stl('t1/Eddysensor'),(0,62,-32),(90,140,70))]
def zeichne(d,sc,ex):
    d=np.array(d,float); d/=np.linalg.norm(d); r=np.cross((0,0,1),d); r/=np.linalg.norm(r); w=np.cross(d,r); lt=d*.6+w*.65+r*-.35; lt/=np.linalg.norm(lt)
    V=[(n,T+np.array(o)*ex,c) for n,T,o,c in P]; A=np.concatenate([t.reshape(-1,3) for _,t,_ in V]); x0,x1=(A@r).min()-4,(A@r).max()+4; y0,y1=(A@w).min()-4,(A@w).max()+4
    W,H=int((x1-x0)*sc),int((y1-y0)*sc); Z=np.full((H,W),-1e9); I=np.full((H,W,3),255.); L=[]
    for n,T,c in V:
        q=T.reshape(-1,3); L.append((n,((q@r).mean()-x0)*sc,H-((q@w).max()-y0)*sc,H-((q@w).min()-y0)*sc))
        N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); l=np.linalg.norm(N,axis=1); k=(l>1e-9)&(N@d>0); T,N=T[k],N[k]/l[k,None]
        s=.38+.62*np.clip(N@lt,0,1); X=(T@r-x0)*sc; Y=H-(T@w-y0)*sc; D=T@d
        Q=np.stack([X,Y,D],-1)
        while 1:   # laengste Kante halbieren, bis alles klein ist
            e=np.linalg.norm(np.roll(Q,-1,1)[...,:2]-Q[...,:2],axis=2); k=e.argmax(1); g=e.max(1)>14
            if not g.any(): break
            i=np.where(g)[0]; A,B,C0=Q[i,k[i]],Q[i,(k[i]+1)%3],Q[i,(k[i]+2)%3]; m=(A+B)/2; Q=np.concatenate([Q[~g],np.stack([A,m,C0],1),np.stack([m,B,C0],1)]); s=np.concatenate([s[~g],s[i],s[i]])
        X,Y,D=Q[...,0],Q[...,1],Q[...,2]; w0=np.maximum(np.ptp(X,1),np.ptp(Y,1)); lo=-1
        for g0 in (3,6,16):
            M=np.where((w0>lo)&(w0<=g0-1))[0]; lo=g0-1; step=3000000//(g0*g0); o=np.arange(g0)
            for i in range(0,len(M),step):
                j=M[i:i+step]; a,b,z=X[j][:,:,None,None],Y[j][:,:,None,None],D[j][:,:,None,None]; u=np.floor(X[j].min(1)).astype(int)[:,None,None]+o[None,None]; h=np.floor(Y[j].min(1)).astype(int)[:,None,None]+o[None,:,None]
                de=(b[:,1]-b[:,2])*(a[:,0]-a[:,2])+(a[:,2]-a[:,1])*(b[:,0]-b[:,2]); de=np.where(np.abs(de)<1e-9,np.inf,de)
                p=((b[:,1]-b[:,2])*(u+.5-a[:,2])+(a[:,2]-a[:,1])*(h+.5-b[:,2]))/de; q=((b[:,2]-b[:,0])*(u+.5-a[:,2])+(a[:,0]-a[:,2])*(h+.5-b[:,2]))/de; g=1-p-q
                m=(p>=-1e-3)&(q>=-1e-3)&(g>=-1e-3)&np.isfinite(de)&(u>=0)&(u<W)&(h>=0)&(h<H); zz=(p*z[:,0]+q*z[:,1]+g*z[:,2])[m]; ix=(h*W+u)[m]; f=np.broadcast_to(s[j][:,None,None],m.shape)[m]
                k=zz>Z.ravel()[ix]; ix,zz,f=ix[k],zz[k],f[k]; r0=np.argsort(zz); Z.reshape(-1)[ix[r0]]=zz[r0]; I.reshape(-1,3)[ix[r0]]=np.array(c)*f[r0][:,None]
        print(n,len(X),flush=True)
    e=np.zeros((H,W),bool); g=np.where(Z<-1e8,-400,Z)
    for ax in(0,1): e|=np.abs(np.roll(g,1,ax)-g)>sc*0+1.2
    I[e]*=.35; I=cv2.resize(I.clip(0,255).astype(np.uint8),(W//2,H//2),interpolation=cv2.INTER_AREA); return I,[(n,x/2,a/2,b/2) for n,x,a,b in L]

import sys
def rohr(L,r=1.0,m=16):
    L=np.array(L,float); d=np.gradient(L,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; u=np.cross(d,(.3,.2,1)); u/=np.linalg.norm(u,axis=1)[:,None]; w=np.cross(d,u); a=np.linspace(0,2*np.pi,m,endpoint=False)
    K=L[:,None]+r*(np.cos(a)[None,:,None]*u[:,None]+np.sin(a)[None,:,None]*w[:,None]); A=K[:-1];B=K[1:];A2=np.roll(A,-1,1);B2=np.roll(B,-1,1); T=np.concatenate([np.stack([A,B,B2],2).reshape(-1,3,3),np.stack([A,B2,A2],2).reshape(-1,3,3)])
    n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); c=np.repeat((L[:-1]+L[1:])/2,m,0); c=np.concatenate([c,c]); f=((T.mean(1)-c)*n).sum(1)<0; T[f]=T[f][:,::-1]
    e=[np.stack([np.repeat(K[i].mean(0)[None],m,0),K[i],np.roll(K[i],-1,0)],1) for i in(0,-1)]; e+=[x[:,::-1] for x in e]; return np.concatenate([T]+e)
def kurve(*Q):
    from scipy.interpolate import PchipInterpolator as I
    Q=np.array(Q,float); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; return I(t,Q)(np.linspace(0,t[-1],90))
from scipy.ndimage import gaussian_filter1d as gf
L=np.load('pfad.npy'); ROT=(30,30,225); O=(30,130,245); GR=(150,150,155); o=(0,0,0)
C=F('Cowl_v3_T1'); fan=stl('t1/Luefter_3010')
i=int(np.argmin(np.linalg.norm(L-(-8.9,-27.5,16.4),axis=1)))
anf=[(-12.9,-43.0,7.2)]
if sys.argv[1]=='1':
    K=np.r_[kurve((-13.3,-43.1,7.4),L[0])[::9],L[:i],kurve(L[i],(-9.2,-20,15.8),(-10.5,-8,12),(-12,4,4))[2:]]; P=[('Cowl',C,o,O),('Luefter',fan,o,(80,80,80)),('Kabel',rohr(gf(K,1.5,axis=0,mode='nearest')),o,ROT)]; I,_=zeichne((-.12,.62,.78),22,0)
else:
    K=np.r_[kurve((-13.3,-43.1,7.4),L[0])[::9],L,kurve(L[-1],(-26,-12.9,11.6),(-31,-12.6,10.5),(-33,-11,3))[2:]]
    c=C.mean(1); R=C[(c[:,0]>-16)&(c[:,0]<-6)&(c[:,1]>-44.3)&(c[:,2]>14.1)&(c[:,2]<16.9)]
    P=[('Rinne',R,o,O),('Luefter',fan,o,(80,80,80)),('Hotend',stl('t1/Hotend_X1C'),o,GR),('Mount',F('Hotend_Mount_v3_T1-T5'),o,(40,170,250)),('Orb',F('Orbiter_Mount_v3_T1-T5'),o,(60,110,225)),('Sp',stl('t1/Distanzplatte_5_mm'),o,GR),('Back',F('Backplate_mag'),o,O),('Kabel',rohr(gf(K,1.5,axis=0,mode='nearest')),o,ROT)]; I,_=zeichne((-1,-.42,.12),22,0)
cv2.imwrite('kb%s.png'%sys.argv[1],I); print(I.shape)
