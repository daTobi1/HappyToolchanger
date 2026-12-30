src=open('kab.py').read(); a=src[:src.index("print('T'+t")]; import sys; sys.argv=['x','1']; exec(a.replace('h=.15;','h=.25;').replace('int(23/h)','int(21/h)').replace('stl(f)','stl(f)',1))
print('netz',flush=True)
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.ndimage import gaussian_filter1d
V=np.zeros((NY,NZ,NX),bool)
for q in G.values(): V|=q
E=nd.distance_transform_edt(~V)*h; V[int((-34-Y0)/h),:int((14.4-Z0)/h)]=True; E=np.minimum(E,nd.distance_transform_edt(~V)*h); R=1.0
fr=E>=R+.05; ID=-np.ones(V.shape,int); ID[fr]=np.arange(fr.sum()); I,J,W=[],[],[]
import itertools
for d in itertools.product((-1,0,1),repeat=3):
    if d<=(0,0,0): continue
    s=tuple(slice(max(0,-k),n-max(0,k)) for k,n in zip(d,V.shape)); u=tuple(slice(max(0,k),n+min(0,k)) for k,n in zip(d,V.shape)); m=fr[s]&fr[u]; I.append(ID[s][m]);J.append(ID[u][m]); W.append(np.linalg.norm(d)*(1+.6*np.exp(-(E[s][m]-R)*3)))
I,J,W=map(np.concatenate,(I,J,W)); n=int(fr.sum()); A=coo_matrix((W,(I,J)),(n,n)).tocsr(); C=np.argwhere(fr); K=C*h+[Y0+h/2,Z0+h/2,X0+h/2]; K=K[:,[2,0,1]]
near=lambda p:int(np.linalg.norm(K-p,axis=1).argmin()); pts=[near(p) for p in((-13.4,-43.,8.9),(-8.8,-35.5,16.1),(-8.8,-28,16.1),(-9,-20.8,13.6),(-22,-12.8,11.8))]; L=[]
for p,q in zip(pts,pts[1:]):
    D,pr=dijkstra(A,directed=False,indices=p,return_predecessors=True); assert np.isfinite(D[q]); z=[q]
    while z[-1]!=p: z.append(pr[z[-1]])
    L+=[K[i] for i in z[::-1]]
L=np.array(L); S_=gaussian_filter1d(L,3,axis=0,mode='nearest'); np.save('pfad.npy',S_); print(S_[::12].round(1)); ix=((S_[:,[1,2,0]]-[Y0,Z0,X0])/h).astype(int); print('kleinster Abstand Mitte bis Teil',E[tuple(ix.T)].min().round(2),'Laenge',np.linalg.norm(np.diff(S_,axis=0),axis=1).sum().round(1))
