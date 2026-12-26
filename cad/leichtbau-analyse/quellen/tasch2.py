# Taschen aus der Karte bauen und aus dem Hotend-Mount schneiden
import cadquery as cq,numpy as np,sys,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy import ndimage as ND
from OCP.BRepCheck import BRepCheck_Analyzer
h=.25; tief=np.load('tasch_tief.npy'); o=np.load('tasch_o.npy'); ZT=27.0
xs=o[0]+(np.arange(tief.shape[0])+.5)*h; ys=o[1]+(np.arange(tief.shape[1])+.5)*h; XX,YY=np.meshgrid(xs,ys,indexing='ij')
def dp(P,eps):
    if len(P)<3: return P
    a,b=P[0],P[-1]; e=b-a; d=np.abs(e[0]*(P[:,1]-a[1])-e[1]*(P[:,0]-a[0]))/(np.linalg.norm(b-a)+1e-12); i=d.argmax()
    return np.vstack([dp(P[:i+1],eps)[:-1],dp(P[i:],eps)]) if d[i]>eps else np.array([a,b])
def koerper(mask,D):
    mask=ND.binary_opening(mask,iterations=3); lab,n=ND.label(mask); out=[]
    for i in range(1,n+1):
        m=lab==i
        if m.sum()*h*h<12: continue
        cs=plt.contour(xs,ys,m.T.astype(float),levels=[.5]); segs=cs.allsegs[0]; plt.close()
        segs=sorted(segs,key=len,reverse=True); aussen=segs[0]; P=dp(aussen[:-1],.12); P=P-.0  
        w=cq.Workplane('XY').workplane(offset=ZT-D).polyline([tuple(p) for p in P]).close().extrude(D+.5)
        for inn in segs[1:]:
            if len(inn)<12: continue
            Q=dp(inn[:-1],.12); w=w.cut(cq.Workplane('XY').workplane(offset=ZT-D-1).polyline([tuple(p) for p in Q]).close().extrude(D+3))
        out.append(w.val())
    return out
RIP=np.abs(YY+35)<.9     # Rippe quer durch die Bohrungsaugen
mitte=(XX>-10)&(XX<9.6)
c=koerper((tief>=11.2)&mitte&~RIP,11.)+koerper((tief>=4.8)&~mitte&~RIP&(XX>9.6),4.6)+koerper((tief>=4.8)&(XX<-12)&~RIP,4.6)
s=cq.Shape.importBrep('n_spacerA.brep').Solids(); m=s[0]; v0=m.Volume()
for k in c: m=m.cut(k)
m=m.clean() if hasattr(m,'clean') else m
print('Taschen',len(c),'Volumen vorher %.2f nachher %.2f cm3'%(v0/1000,m.Volume()/1000),'gueltig',BRepCheck_Analyzer(m.wrapped).IsValid(),'Solids',len(m.Solids()))
m.exportBrep('lm_mount.brep'); cq.Compound.makeCompound([m,s[1]]).exportBrep('lm_spacerA.brep')
