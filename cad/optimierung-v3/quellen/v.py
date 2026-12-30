import numpy as np,cv2,os
S=os.path.dirname(os.path.abspath(__file__))+'/'
_c={}
def stl(f):
    if f not in _c:
        b=open(f if ':' in f else S+f+'.stl','rb').read(); n=int(np.frombuffer(b,'<u4',1,80)[0]); a=np.frombuffer(b,np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]),n,84); _c[f]=a['v'].astype(float)
    return _c[f]
def seg(T,ax,c):
    d=T[:,:,ax]-c-1.7e-5; s=d>0; k=s.sum(1); m=(k==1)|(k==2); T=T[m];d=d[m];s=s[m];k=k[m]
    lone=np.where(k==1,s.argmax(1),(~s).argmax(1)); i=np.arange(len(T)); P=[]
    for o in(1,2):
        j=(lone+o)%3; t=d[i,lone]/(d[i,lone]-d[i,j]); P.append(T[i,lone]+t[:,None]*(T[i,j]-T[i,lone]))
    return np.stack(P,1)
COL=[(200,120,40),(60,110,230),(70,170,70),(180,60,170),(40,170,200),(120,120,120),(60,60,200),(160,160,40)]
def fillmask(sg,x0,y0,sc,W,H):
    # even-odd per Pixelzeile
    M=np.zeros((H,W),np.int32); A=(sg-[x0,y0])*sc
    a,b=A[:,0],A[:,1]; 
    for p,q in zip(a,b):
        if p[1]>q[1]: p,q=q,p
        r0=int(np.ceil(p[1]-.5)); r1=int(np.ceil(q[1]-.5))
        r0=max(r0,0); r1=min(r1,H)
        if r1<=r0: continue
        r=np.arange(r0,r1); x=p[0]+(r+.5-p[1])*(q[0]-p[0])/(q[1]-p[1]); c=np.clip(np.ceil(x-.5).astype(int),0,W-1); np.add.at(M,(r,c),1)
    return (np.cumsum(M,1)%2)>0
def sec(parts,ax,c,box,sc=14,grid=5):
    """parts: Namen; box=(u0,u1,v0,v1); u,v = uebrige Achsen"""
    u,v=[i for i in range(3) if i!=ax]; W=int((box[1]-box[0])*sc); H=int((box[3]-box[2])*sc); I=np.full((H,W,3),255,np.uint8)
    for i,p in enumerate(parts):
        T=stl(p) if isinstance(p,str) else p; sg=seg(T,ax,c)[:,:,[u,v]]
        if not len(sg): continue
        m=fillmask(sg,box[0],box[2],sc,W,H); col=np.array(COL[i%8]); o=m&(I.sum(2)<700); I[m]=(I[m]*.35+col*.65).astype(np.uint8); I[o]=(0,0,255)
    I=I[::-1].copy()
    for g in np.arange(np.ceil(box[0]/grid)*grid,box[1],grid): x=int((g-box[0])*sc); cv2.line(I,(x,0),(x,H),(205,205,205),1); cv2.putText(I,'%g'%g,(x+2,H-4),0,.38,(0,0,0),1,16)
    for g in np.arange(np.ceil(box[2]/grid)*grid,box[3],grid): y=H-int((g-box[2])*sc); cv2.line(I,(0,y),(W,y),(205,205,205),1); cv2.putText(I,'%g'%g,(2,y-2),0,.38,(0,0,0),1,16)
    cv2.putText(I,'%s=%g'%('xyz'[ax],c),(6,16),0,.55,(0,0,200),2,16); return I
def ren(parts,d,up=(0,0,1),sc=10,clip=None,cols=None):
    d=np.array(d,float); d/=np.linalg.norm(d); r=np.cross(up,d); r/=np.linalg.norm(r); w=np.cross(d,r); Q=[];C=[]
    for i,p in enumerate(parts):
        T=stl(p) if isinstance(p,str) else p
        if clip is not None: ce=T.mean(1); T=T[np.all((ce>=np.array(clip)[::2])&(ce<=np.array(clip)[1::2]),1)]
        n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); l=np.linalg.norm(n,axis=1); l[l==0]=1; n/=l[:,None]; f=n@d; k=f>0 if clip is None else np.abs(f)>1e-6
        L=np.clip(.35+.55*np.abs(n[k]@(d*.75+w*.5+r*.35)/1.0),0,1); col=np.array((cols or COL)[i%8]); Q.append(T[k]); C.append(np.clip(col*.3+190,0,255)*L[:,None]*.9 if len(parts)==1 else np.clip(col*1.15+30,0,255)*L[:,None])
    Q=np.concatenate(Q);C=np.concatenate(C)
    e=np.linalg.norm(Q-np.roll(Q,1,1),axis=2).max(1)
    for _ in range(6): # grosse Dreiecke teilen, sonst sortiert der Maler falsch
        b=e>3.
        if not b.any(): break
        T=Q[b]; m=(T+np.roll(T,-1,1))/2; N=np.concatenate([np.stack([T[:,0],m[:,0],m[:,2]],1),np.stack([T[:,1],m[:,1],m[:,0]],1),np.stack([T[:,2],m[:,2],m[:,1]],1),m]); C=np.concatenate([C[~b],np.tile(C[b],(4,1))]); Q=np.concatenate([Q[~b],N]); e=np.linalg.norm(Q-np.roll(Q,1,1),axis=2).max(1)
    z=(Q@d).mean(1); o=np.argsort(z); X=Q@r;Y=Q@w; x0,y0=X.min()-1,Y.min()-1; W=int((X.max()+1-x0)*sc);H=int((Y.max()+1-y0)*sc); I=np.full((H,W,3),255,np.uint8); P=np.stack([(X-x0)*sc,H-(Y-y0)*sc],2); P=(P*16).astype(np.int32)
    for i in o: cv2.fillConvexPoly(I,P[i],tuple(map(float,C[i])),8,4)
    return I
def row(L,f,pad=8):
    H=max(i.shape[0] for i in L); I=np.concatenate([np.pad(i,((0,H-i.shape[0]),(0,pad),(0,0)),constant_values=255) for i in L],1); cv2.imwrite(S+f,I); print(f,I.shape)
def bb(f): T=stl(f).reshape(-1,3); return [round(float(x),2) for x in np.c_[T.min(0),T.max(0)].ravel()]
