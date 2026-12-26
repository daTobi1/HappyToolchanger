import cadquery as cq,numpy as np,sys,vtk,struct
from OCP.BRepTools import BRepTools
from vtk.util.numpy_support import vtk_to_numpy as N, numpy_to_vtk
import pymeshfix, manifold3d as m3
def lade(s,a,b,w=2e-3):
    BRepTools.Clean_s(s.wrapped); v,t=s.tessellate(a,b); P=np.array([p.toTuple() for p in v]);T=np.array(t); u,i,inv=np.unique(np.round(P/w).astype(int),axis=0,return_index=True,return_inverse=True); F=inv.reshape(-1)[T]; g=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2]); return P[i],F[g]
def pd(P,F):
    d=vtk.vtkPolyData(); q=vtk.vtkPoints(); q.SetData(numpy_to_vtk(P,deep=1)); d.SetPoints(q); c=vtk.vtkCellArray(); [c.InsertNextCell(3,[int(x) for x in t]) for t in F]; d.SetPolys(c); return d
def dist(P,F,Q,G): # groesster Abstand der Dreiecksmitten von P,F zu Q,G
    l=vtk.vtkCellLocator(); l.SetDataSet(pd(Q,G)); l.BuildLocator(); m=np.vstack([P[F].mean(1),P]); r=0;cp=[0,0,0];ci=vtk.reference(0);si=vtk.reference(0);d2=vtk.reference(0.)
    for x in m: l.FindClosestPoint(x,cp,ci,si,d2); r=max(r,float(d2))
    return r**.5
def mach(s,best=((.02,.15),(.03,.3),(.05,.5),(.01,.1),(.015,.25))):
    k=None
    for a,b in best:
        P,F=lade(s,a,b); f=pymeshfix.MeshFix(P,F); f.repair() if not hasattr(f,'x') else 0
        Q=np.asarray(getattr(f,'points',getattr(f,'v',None)));G=np.asarray(getattr(f,'faces',getattr(f,'f',None)))
        if G.ndim==1: G=G.reshape(-1,4)[:,1:]
        me=m3.Mesh64(Q.astype(float),G.astype(np.uint64)); me.merge()
        try: M=m3.Manifold(me); vol=M.volume(); st=str(M.status())
        except Exception as e: vol=0; st=str(e)
        d1,d2=dist(P,F,Q,G),dist(Q,G,P,F); r=(max(d1,d2),abs(vol-s.Volume()),st,(a,b),Q,G,vol)
        if vol and (k is None or r[0]<k[0]): k=r
        if vol and r[0]<.03: break
    return k
def schreib(Q,G,n):
    A=Q[G]; nn=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]); nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-20); d=np.zeros(len(G),dtype=[('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]); d['n']=nn;d['v']=A; open(n,'wb').write(b'\0'*80+struct.pack('<I',len(G))+d.tobytes())
from collections import defaultdict
def stopf(P,F): # ebene Loecher im Netz mit der fehlenden Flaeche schliessen
    H=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); S={(int(a),int(b)) for a,b in H}; fr=[(b,a) for a,b in S if (b,a) not in S]; nx={a:b for a,b in fr}; N_=[];fl=0
    while nx:
        a,b=nx.popitem(); l=[a]
        while b!=a: l.append(b); b=nx.pop(b)
        X=P[l]; n=np.linalg.svd(X-X.mean(0))[2][2]; assert abs((X-X.mean(0))@n).max()<.01,'Loch nicht eben'
        m=len(l); C=np.zeros((m,m)); K=np.zeros((m,m),int)   # Triangulierung mit kleinster Flaechensumme
        for g in range(2,m):
            for a_ in range(m-g):
                b_=a_+g; k=np.arange(a_+1,b_); c_=C[a_,k]+C[k,b_]+np.linalg.norm(np.cross(X[k]-X[a_],X[b_]-X[a_]),axis=1)/2+1e-9*((X[k]-X[a_])**2).sum(1); q=int(c_.argmin()); C[a_,b_]=c_[q]; K[a_,b_]=k[q]
        T=[];st=[(0,m-1)]
        while st:
            a_,b_=st.pop()
            if b_-a_<2: continue
            k=K[a_,b_]; T.append((a_,k,b_)); st+=[(a_,k),(k,b_)]
        fl+=C[0,m-1]
        N_+=[[l[k] for k in t] for t in T]
    return np.vstack([F,np.array(N_)]),fl
def teil(s,a=.01,b=.35):
    BRepTools.Clean_s(s.wrapped); s.mesh(a,b); T=[];V0=0;dm=0;ni=0
    for sh in s.Shells():
        P,F=lade_(sh,a,b); E=np.sort(np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),axis=1); c=np.unique(E,axis=0,return_counts=True)[1]; Q,G=P,F
        if (c!=2).any(): G,fl=stopf(P,F); dm+=fl
        v=np.einsum('ij,ij->i',Q[G[:,0]],np.cross(Q[G[:,1]],Q[G[:,2]])).sum()/6; T.append((Q,G,v))
    T.sort(key=lambda q:-abs(q[2])); A=[];off=0;X=[]
    for i,(Q,G,v) in enumerate(T):
        if (v<0)==(i==0): G=G[:,::-1]
        X.append(Q);A.append(G+off);off+=len(Q)
    Q=np.vstack(X);G=np.vstack(A); M=m3.Manifold(m3.Mesh64(Q.astype(float),G.astype(np.uint64))); return Q,G,dm,str(M.status()),M.volume(),len(T)
def lade_(s,a,b,w=1e-4):
    v,t=s.tessellate(a,b); P=np.array([p.toTuple() for p in v]);T=np.array(t); u,i,inv=np.unique(np.round(P/w).astype(int),axis=0,return_index=True,return_inverse=True); F=inv.reshape(-1)[T]; g=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2]); return P[i],F[g]
if __name__=='__main__':
    for f in sys.argv[1:]:
        s=cq.Shape.importBrep(f); Q,G,d,st,v,n=teil(s); print(f,'gestopfte Flaeche mm2',round(d,3),st,'Netz',round(v,1),'CAD',round(s.Volume(),1),'Huellen',n,'Dreiecke',len(G))
