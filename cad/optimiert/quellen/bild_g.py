import sys,vtk,numpy as np
from post import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
ns=sys.argv[1:-1]; tt={'basis':'heutige Düsen (bleiben)','neu10':'getestete Variante (verworfen)','neu1':'neu 1','neu2':'neu 2','neu3':'neu 3'}
fig,ax=plt.subplots(len(ns),3,figsize=(21,7*len(ns)),squeeze=False)
for r,n in enumerate(ns):
    m,i,T=lade(n); q=vtk.vtkCellSizeFilter(); q.SetInputData(i); q.Update(); A=N(q.GetOutput().GetCellData().GetArray('Area')); p=N(i.GetCellData().GetArray('p')); Q=-(N(i.GetCellData().GetArray('U'))[:,2]*A).sum()*1e3; k=1.2*(p*A).sum()/A.sum()/Q**2; s=(-P0/QM+np.sqrt((P0/QM)**2+4*k*P0))/(2*k)/Q
    for c,(ti,a_,b_,f,ij) in enumerate((('Schnitt quer durch die Düse',a(.05,27,.15),a(-40,-20,.15),lambda u,v:(u,YN+.02,v),(0,2)),('Aufsicht, 1 mm über der Düsenspitze',a(.05,27,.15),a(-50,-15,.15),lambda u,v:(u,v,-33.4+.2),(0,1)),('Längsschnitt, Düse an der Bauteilkante',a(-50,-20,.15),a(-42,-26,.15),lambda u,v:(.3,u,v),(1,2)))):
        P=np.array([f(u,v) for v in b_ for u in a_]); U,v=probe(m,P); g=np.where(v,np.linalg.norm(U,axis=1)*s,np.nan).reshape(len(b_),len(a_)); im=ax[r,c].pcolormesh(a_,b_,g,cmap='turbo',vmin=0,vmax=14); ax[r,c].set_aspect('equal'); ax[r,c].set_title(tt.get(n,n)+'\n'+ti,fontsize=15)
        w=U[:,ij]; S=5; X=P[:,ij[0]].reshape(g.shape)[::S,::S];Y=P[:,ij[1]].reshape(g.shape)[::S,::S]; ax[r,c].quiver(X,Y,(w[:,0]*s).reshape(g.shape)[::S,::S],(w[:,1]*s).reshape(g.shape)[::S,::S],color='w',scale=260,width=.0016)
    fig.colorbar(im,ax=ax[r,:],label='Luftgeschwindigkeit m/s',shrink=.8)
plt.savefig(sys.argv[-1],dpi=110,bbox_inches='tight')
