import sys; from post import *; from ana0 import bp
import post
for n in sys.argv[1:]:
    m,i,T=lade(n); q=vtk.vtkCellSizeFilter(); q.SetInputData(i); q.Update(); A=N(q.GetOutput().GetCellData().GetArray('Area')); p=N(i.GetCellData().GetArray('p')); Q=-(N(i.GetCellData().GetArray('U'))[:,2]*A).sum()*1e3/2; k=1.2*(p*A).sum()/A.sum()/Q**2; s=(-P0/QM+np.sqrt((P0/QM)**2+4*k*P0))/(2*k)/Q
    Z={'Ueb. Seite':gr(a(.1,1.5,.25),a(YN-8,YN+8,.5),a(PZ-3,PZ,.25)),'nahe Duese':gr(a(.1,1.5,.25),a(YN-3,YN+3,.5),a(PZ-2,PZ,.25)),'Flaeche':gr(a(-8,-.5,.5),a(YN-8,YN+8,.5),a(PZ+.15,PZ+.8,.15)),'Heizblock +x':gr([7.9],a(YN-4,YN+4,.5),a(-29,-20,.5))}
    print(n,'Q je Seite %.2f'%(Q*s),end=' ')
    for t,P in Z.items(): u,v=probe(m,P); g=np.minimum(np.linalg.norm(u[v],axis=1)*s,16); print(t,'%.1f (%.1f)'%(g.mean(),np.quantile(g,.1)),end='  ')
    print()
