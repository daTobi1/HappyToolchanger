# Gleichgewichtstemperatur der Kunststoffteile: Strahlung vom Heizblock (Sichtfaktor per Strahlen), Luft aus der Stroemungsrechnung, Leitung im Blech
import cadquery as cq,vtk,numpy as np,sys
from vtk.util.numpy_support import vtk_to_numpy as N,numpy_to_vtk
from scipy.spatial import cKDTree
import scipy.sparse as sp,scipy.sparse.linalg as sl
from flp import lade,patches
L=lambda n:cq.Shape.importBrep(n); V=cq.Vector; SIG=5.67e-8; EPS=.9; KABS=.17
def pd(s,t=.05):
    q=s.toVtkPolyData(t,.3,False); f=vtk.vtkTriangleFilter(); f.SetInputData(q); f.PassLinesOff(); f.PassVertsOff(); f.Update(); return f.GetOutput()
H=L('o_hotA.brep').Solids(); kern=min(H,key=lambda s:s.BoundingBox().xlen); heiss=kern.intersect(cq.Solid.makeBox(60,60,60,V(-30,-60,-71.5)))  # alles unter z=-11,5
S={'Blech':L('blechA.brep'),'Hotend-Mount':L('p_mountA.brep'),'Cowl':L('mg_1.brep')}
rest=[pd(S[k]) for k in S]+[pd(max(H,key=lambda s:s.BoundingBox().xlen)),pd(L('n_luefterA.brep').intersect(cq.Solid.makeBox(60,60,60,V(-30,-60,-30))))]
def baum(ps):
    a=vtk.vtkAppendPolyData(); [a.AddInputData(p) for p in ps]; a.Update(); t=vtk.vtkStaticCellLocator(); t.SetDataSet(a.GetOutput()); t.BuildLocator(); t._d=a.GetOutput(); return t
TH,TR=baum([pd(heiss)]),baum(rest)
rng=np.random.default_rng(1); u=(np.arange(12)+.5)/12; ph=np.arange(24)/24*2*np.pi; R=np.array([[np.sqrt(a)*np.cos(p+i*.13),np.sqrt(a)*np.sin(p+i*.13),np.sqrt(1-a)] for i,a in enumerate(u) for p in ph])
def hit(t,p,q):
    s=vtk.mutable(0.); x=[0,0,0]; c=[0,0,0]; k=vtk.mutable(0); cid=vtk.mutable(0); return float(s) if t.IntersectWithLine(p,q,1e-6,s,x,c,k,cid) else 9
def sicht(P,Nn):
    F=np.zeros(len(P))
    for i,(p,n) in enumerate(zip(P,Nn)):
        a=np.cross(n,[1,0,0] if abs(n[0])<.8 else [0,1,0]); a/=np.linalg.norm(a); b=np.cross(n,a); D=R[:,:1]*a+R[:,1:2]*b+R[:,2:]*n; o=p+n*.01
        if (D@(np.array([0,-36,-24])-p)>-25).any():
            F[i]=np.mean([(h:=hit(TH,o,o+d*60))<9 and hit(TR,o,o+d*60)>h for d in D])
    return F
def luft(zeit):
    o,_=lade('fneu2',zeit); P=[];W=[]
    for nm in('ex0','mount','cowl'):
        for p in patches(o,nm):
            c=vtk.vtkCellCenters(); c.SetInputData(p); c.Update(); P.append(N(c.GetOutput().GetPoints().GetData())*1e3); W.append(N(p.GetCellData().GetArray('T')))
    return cKDTree(np.concatenate(P)),np.concatenate(W)
def flaechen(s,l):
    q=vtk.vtkLinearSubdivisionFilter() if 0 else vtk.vtkAdaptiveSubdivisionFilter(); q.SetInputData(pd(s)); q.SetMaximumEdgeLength(l); q.Update(); o=q.GetOutput(); P=N(o.GetPoints().GetData()); T=N(o.GetPolys().GetConnectivityArray()).reshape(-1,3); A=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); l=np.linalg.norm(A,axis=1); g=l>1e-9; return P[T[g]].mean(1),A[g]/l[g][:,None],l[g]/2
if __name__=='__main__':
    kd,W=luft(3020)
    for nm,s in S.items():
        P,Nn,A=flaechen(s,1.5); g=(P[:,2]<8)&(P[:,2]>-34)&(abs(P[:,0])<16); P,Nn,A=P[g],Nn[g],A[g]
        if len(P)>6000: k=rng.choice(len(P),6000,replace=False); P,Nn,A=P[k],Nn[k],A[k]
        F=sicht(P,Nn); w=W[kd.query(P,k=3)[1]].mean(1); np.savez('st_%s.npz'%nm,P=P,N=Nn,A=A,F=F,w=w); print(nm,len(P),'Sichtfaktor max %.2f, Luftanteil max %.2f, 99%%: %.2f'%(F.max(),w.max(),np.quantile(w,.99)))
