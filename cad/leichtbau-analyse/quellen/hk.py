import cadquery as cq,numpy as np
from gew import vox
from scipy import ndimage as ND
h=.2; s=cq.Shape.importBrep('n_tlA_2.brep'); b=s.BoundingBox(); M=vox(s,h); o=np.array([b.xmin,b.ymin,b.zmin])-2*h
S=M[:,int((3-o[1])/h),:]; F=ND.binary_fill_holes(S); xs=o[0]+(np.arange(S.shape[0])+.5)*h; zs=o[2]+(np.arange(S.shape[1])+.5)*h; X,Z=np.meshgrid(xs,zs,indexing='ij')
a=np.array([-28.7,37.1]); e=np.array([.923,.384]); n=np.array([-.384,.923]); dn=(X-a[0])*n[0]+(Z-a[1])*n[1]
def kreis(B):
    x,z=X[B],Z[B]; A=np.c_[2*x,2*z,np.ones(len(x))]; c=np.linalg.lstsq(A,x*x+z*z,rcond=None)[0]; R=np.sqrt(c[2]+c[0]**2+c[1]**2); r=np.hypot(x-c[0],z-c[1]); return c[:2],R,np.abs(r-R).max()
rand=F&~ND.binary_erosion(F); print('Aussenbogen',kreis(rand&(dn>12)&(Z<78)))
L,nl=ND.label(F&~S); 
for i in range(1,nl+1):
    H=L==i; 
    if H.sum()*h*h>100: r=H&~ND.binary_erosion(H); print('Loch Flaeche %.0f'%(H.sum()*h*h),'Innenbogen',kreis(r&(dn>12)),'dn min/max am Loch %.1f %.1f'%(dn[H].min(),dn[H].max()))
print('Sehne dn Bereich im Material: ',dn[S].min())
