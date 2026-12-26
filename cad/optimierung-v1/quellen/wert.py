# Vergleichstabelle: Geschwindigkeiten am Betriebspunkt des Geblaeses
import sys; from post import *; from ana0 import bp
HZ={'tief2':-2,'hoch1':1,'o2t':-2,'tief2h':-2,'o2th':-2}
def z(n):
    PZ=globals()['PZ']+HZ.get(n,0)
    h=n.endswith('h'); s=1 if h else -1; e=YN
    return {'Ueberhang':gr(a(.25,8,.5),np.sort(e+s*a(.1,1.5,.25)),a(PZ-3,PZ,.25)),'Ueb.Mitte':gr(a(.25,3,.5),np.sort(e+s*a(.1,1.5,.25)),a(PZ-2,PZ,.25)),'Ueb.aussen':gr(a(4.25,9.5,.5),np.sort(e+s*a(.1,1.5,.25)),a(PZ-2,PZ,.25)),'Duese r1-4':np.array([[r*np.cos(w),YN+r*np.sin(w),q] for r in a(1,4.1,.5) for w in a(-1.5,1.51,.1) for q in a(PZ+.1,PZ+1.2,.2)]),'Flaeche':gr(a(.25,8,.5),np.sort(e-s*a(.5,8,.5)),a(PZ+.15,PZ+.8,.15)),'Seite':gr(a(10.15,11.5,.25),np.sort(e-s*a(1,12,.5)),a(PZ-3,PZ,.25)),'Heizblock':gr([7.9],a(YN-4,YN+4,.5),a(-29+HZ.get(n,0),-20+HZ.get(n,0),.5)),'Eddy':gr(a(.25,5,.5),[-26.3],a(-34,-31,.5))}
if __name__=='__main__':
    for i,n in enumerate(sys.argv[1:]):
        try: m,inl,T=lade(n)
        except Exception as e: print(n,'fehlt',e); continue
        s=bp(inl); q=vtk.vtkCellSizeFilter(); q.SetInputData(inl); q.Update(); A=N(q.GetOutput().GetCellData().GetArray('Area')); Q=-(N(inl.GetCellData().GetArray('U'))[:,2]*A).sum()*1e3*s
        Z=z(n)
        if i==0: print('%-9s %5s '%('','Q l/s')+' '.join('%11s'%k for k in Z))
        r=[]
        for P in Z.values(): u,v=probe(m,P); g=np.minimum(np.linalg.norm(u[v],axis=1)*s,16); r.append('%5.1f (%3.1f)'%(g.mean(),np.quantile(g,.1)))
        print('%-9s %5.2f '%(n,Q)+' '.join('%11s'%k for k in r),T,flush=True)
