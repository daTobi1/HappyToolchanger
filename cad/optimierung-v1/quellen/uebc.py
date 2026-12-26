import cadquery as cq,numpy as np
R={}
for n in('cm350_1','kh_1','kj_1'):
    m=cq.Shape.importBrep(n+'.brep'); vs,ts=m.tessellate(.03,.2); P=np.array([v.toTuple() for v in vs]); T=P[np.array(ts)]; N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); A=np.linalg.norm(N,axis=1)/2; N/=2*A[:,None]+1e-12; C=T.mean(1); h=C[:,1]-P[:,1].min(); u=(N[:,1]<-.75)&(h>.05); print(n,'Ueberhang mm2',round(A[u].sum()))
    B={}
    for c,a in zip(C[u],A[u]): k=(round(c[1]),round(abs(c[0])/3)*3,round(c[2]/3)*3); B[k]=B.get(k,0)+a
    R[n]=B
for k,a in sorted(R['kj_1'].items(),key=lambda q:-q[1])[:40]:
    if a>3 and R['cm350_1'].get(k,0)<.5*a: print('neu ggue. heute y%d |x|%d z%d: %.1f mm2 (vorher-Version %.1f)'%(k+(a,R['kh_1'].get(k,0))))
