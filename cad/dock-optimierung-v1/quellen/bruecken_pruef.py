# Brueckenbahnen, deren Ende nicht auf der Schicht darunter liegt
import sys,numpy as np; from bild import lies; from scipy.spatial import cKDTree
for n in sys.argv[1:]:
    L=lies('o_%s/plate_1.gcode'%n); Z={}
    for a in L: Z.setdefault(round(a[0],2),[]).append(a)
    h=sorted(Z); r={}
    for u,o in zip(h,h[1:]):
        B=[a for a in Z[o] if a[5]=='Bridge' and np.hypot(a[3]-a[1],a[4]-a[2])>2]
        if not B: continue
        Q=np.array([(a[1]+(a[3]-a[1])*t,a[2]+(a[4]-a[2])*t) for a in Z[u] for t in np.linspace(0,1,max(2,int(np.hypot(a[3]-a[1],a[4]-a[2])/.3)+1))]); T=cKDTree(Q)
        E=np.array([p for a in B for p in((a[1],a[2]),(a[3],a[4]))]); d=T.query(E)[0]; k=d>.75
        if k.sum()>2: r[o]=(int(k.sum()),len(E),'x %.0f..%.0f y %.0f..%.0f'%(E[k,0].min(),E[k,0].max(),E[k,1].min(),E[k,1].max()),'max %.1f'%d.max())
    print(n,r or 'alle Enden aufliegend',flush=True)
