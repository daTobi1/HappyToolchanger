import numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.interpolate import griddata
YN=-36.07; PZ=-35.4; plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11})
sp=[('Heute',('basis','basisfh')),('Neues Cowl',('z5f','z5fh')),('Mit Ringkanal',('r3f','r3fh'))]; zl=['Überhang nach vorne','Überhang nach hinten']
fig,ax=plt.subplots(2,3,figsize=(13,7.0),constrained_layout=True)
for j,(t,ns) in enumerate(sp):
    for i,n in enumerate(ns):
        d=np.load('q_%s.npz'%n); X,A,q=d['X'],d['A'],d['q']/1e3; s=1 if i else -1; a=ax[i,j]
        o=abs(X[:,2]-PZ)<.1; w=(abs(X[:,1]-YN)<.1)&(X[:,2]<PZ-.02)&(X[:,2]>PZ-3)
        gx,gy=np.meshgrid(np.linspace(0,10,201),np.linspace(0,10,201)); T=griddata((X[o,0],-s*(X[o,1]-YN)),q[o],(gx,gy),'linear'); gz=np.linspace(0,3,61); gx2,gz2=np.meshgrid(np.linspace(0,10,201),gz); W=griddata((X[w,0],PZ-X[w,2]),q[w],(gx2,gz2),'nearest')
        k=dict(cmap='viridis',vmin=0,vmax=25,shading='auto',rasterized=True)
        for m in(1,-1): im=a.pcolormesh(m*gx,gy,T,**k); a.pcolormesh(m*gx2,-gz2-.6,W,**k)
        a.plot(0,0,'o',ms=11,mfc='none',mec='white',mew=2); a.set_aspect('equal'); a.set_xlim(-10,10); a.set_ylim(-3.6,10); a.set_xticks([]); a.set_yticks([])
        for z in a.spines.values(): z.set_visible(False)
        if i==0: a.set_title(t,fontsize=15,fontweight='bold')
        if j==0: a.set_ylabel(zl[i],fontsize=13)
c=fig.colorbar(im,ax=ax,shrink=.7,extend='max'); c.set_label('Abgeführte Wärme in kW/m²')
fig.suptitle('So viel Wärme nimmt die Luft dem Bauteil ab (heller = kühlt stärker)\nOben jeweils die Bauteiloberfläche neben der Düse, der Streifen darunter ist die überhängende Kante, Kreis = Düse',fontsize=13)
fig.savefig('/mnt/project-files/cad-optimiert/Simulation_Kuehlwirkung.png',dpi=130)
