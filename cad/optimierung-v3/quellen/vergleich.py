"""Alte gegen neue Cowl-STL: Unterschiede und frei haengende Flaechen je 0,2-mm-Schicht.  python vgl.py <alt> <neu> <Nummer>"""
import sys,numpy as np
from v import *
from scipy import ndimage as nd
h=.2;NX,NY,NZ=280,342,200
def vox(f):
    T=stl(f); return np.stack([fillmask(seg(T,2,(k+.5)*h)[:,:,:2],-28,-34.2,1/h*1.0,NX,NY) if len(seg(T,2,(k+.5)*h)) else np.zeros((NY,NX),bool) for k in range(NZ)])
t=sys.argv[3]; A,B=vox(f'{sys.argv[1]}/Cowl_v3_T{t}.stl'),vox(f'{sys.argv[2]}/Cowl_v3_T{t}.stl')
def box(M): z,y,x=np.nonzero(M); return [round(float(v),1) for v in(x.min()*h-28,x.max()*h-27.8,y.min()*h-34.2,y.max()*h-34,z.min()*h,z.max()*h+.2)]
L,n=nd.label(A&~B,np.ones((3,3,3))); G=[(round((L==i).sum()*h**3,1),box(L==i)) for i in range(1,n+1) if (L==i).sum()*h**3>.3]
L,n=nd.label(B&~A,np.ones((3,3,3))); D=[(round((L==i).sum()*h**3,1),box(L==i)) for i in range(1,n+1) if (L==i).sum()*h**3>.3]
st=nd.generate_binary_structure(2,2)
def frei(G): return np.array([0]+[(G[j]&~nd.binary_dilation(G[j-1],st)).sum()*h*h for j in range(1,NZ)])
a,b=frei(A),frei(B); teile=nd.label(B,np.ones((3,3,3)))[1]
ins=0
for j in range(1,NZ):
    l,n=nd.label(B[j],st); ins+=sum(1 for i in range(1,n+1) if not (B[j-1]&(l==i)).any())
print('T'+t,'weg',G,'\n   dazu',D,'\n   frei haengend alt %.0f neu %.0f mm2'%(a.sum(),b.sum()),'mehr als vorher in Hoehe',[(round(j*h,1),round(float(b[j]-a[j]),1)) for j in range(NZ) if b[j]-a[j]>.4],'Teile',teile,'frei beginnende Inseln',ins)
