import vtk,sys,numpy as np,os
from vtk.util.numpy_support import vtk_to_numpy as N
def lade(n,zeit=None):
    r=vtk.vtkPOpenFOAMReader() if hasattr(vtk,'vtkPOpenFOAMReader') else vtk.vtkOpenFOAMReader(); f='/tmp/cfd/%s/c.foam'%n; open(f,'w').close(); r.SetFileName(f); r.SetCaseType(0)
    r.UpdateInformation(); r.CreateCellToPointOn(); r.EnableAllPatchArrays(); r.UpdateInformation(); t=r.GetTimeValues(); T=zeit or max(t.GetValue(i) for i in range(t.GetNumberOfTuples()) if t.GetValue(i)<1000); r.UpdateTimeStep(T); r.Update(); o=r.GetOutput(); return o,T
def patches(o,name):
    R=[]
    def g(b):
        for j in range(b.GetNumberOfBlocks()):
            c=b.GetBlock(j)
            if c is None: continue
            m=b.GetMetaData(j); nm=m.Get(vtk.vtkCompositeDataSet.NAME()) if m else ''
            if c.IsA('vtkMultiBlockDataSet'): g(c)
            elif nm==name: R.append(c)
    g(o); return R
def netz(o):
    R=[]
    def g(b):
        for j in range(b.GetNumberOfBlocks()):
            c=b.GetBlock(j)
            if c is None: continue
            if c.IsA('vtkMultiBlockDataSet'): g(c)
            elif c.IsA('vtkUnstructuredGrid'): R.append(c)
    g(o); return R
def probe(o,P):
    p=vtk.vtkPoints(); [p.InsertNextPoint(*(q*1e-3)) for q in P]; d=vtk.vtkPolyData(); d.SetPoints(p); U=np.zeros((len(P),3)); v=np.zeros(len(P),bool)
    for m in netz(o):
        f=vtk.vtkProbeFilter(); f.SetInputData(d); f.SetSourceData(m); f.Update(); q=f.GetOutput().GetPointData(); w=N(q.GetArray('vtkValidPointMask')).astype(bool); U[w]=N(q.GetArray('U'))[w]; v|=w
    return U,v
a=np.arange; gr=lambda x,y,z:np.array(np.meshgrid(x,y,z,indexing='ij')).reshape(3,-1).T
def waerme(n,zeit): # Waermestrom ueber den Aussenrand: W/K
    o,_=lade(n,zeit); H=0
    for p in patches(o,'aussen'):
        q=vtk.vtkPolyDataNormals(); q.SetInputData(p); q.ComputeCellNormalsOn(); q.ComputePointNormalsOff(); q.SplittingOff(); q.ConsistencyOff(); q.AutoOrientNormalsOff(); z=vtk.vtkCellSizeFilter(); z.SetInputConnection(q.GetOutputPort()); z.Update(); c=z.GetOutput(); d=c.GetCellData(); H+=(np.einsum('ij,ij->i',N(d.GetArray('U')),N(d.GetArray('Normals')))*N(d.GetArray('T'))*N(d.GetArray('Area'))).sum()
    return H*1.15*1007
import re as _r
if __name__=='__main__':
    for n in sys.argv[1:]:
        o,T=lade(n); ZF={'ga':-.5,'fbasis':-.5,'gf':-.84}.get(n,-2.72); P=gr(a(-14,14.1,.4),[-49.],a(ZF-14,ZF+14.1,.4)); r=np.hypot(P[:,0],P[:,2]-ZF); P=P[(r>8.4)&(r<14)]; U,v=probe(o,P); Q=U[:,1].mean()*np.pi*(.014**2-.0084**2)*1e3
        def fl(P,dA,ax): U,v=probe(o,P); return (U[:,ax]*v).sum()*dA*1e-3
        d=.2; fin=fl(gr(a(-14.3,10.3,d),[-36.07],a(-8.7,5.7,d)),d*d,1); L_=fl(gr(a(-15.4,-14.5,d),[-36.07],a(-12.4,5.2,d)),d*d,1); R_=fl(gr(a(10.5,15.4,d),[-36.07],a(-12.4,5.2,d)),d*d,1); u=fl(gr(a(-15.4,15.4,d),[-36.07],a(-24,-12.5,d)),d*d,1); hbf=fl(gr(a(-14.3,10.3,d),[-36.07],a(-12.4,-8.8,d)),d*d,1)
        nz=-fl(gr(a(-15.4,15.4,d),a(-54,-21,d),[-18.]),d*d,2); vn=-fl(gr(a(-15.4,15.4,d),a(-54,-36,d),[-18.]),d*d,2)
        print('    nach unten zum Heizblock %.3f l/s (vordere Haelfte %.3f)'%(nz,vn))
        w=np.array([[r*np.cos(t),-36.07+r*np.sin(t),z] for r in a(2.,5.1,.5) for t in a(0,6.28,.2) for z in a(-13,-8.9,.3)]); U,v=probe(o,w); g=np.linalg.norm(U[v],axis=1)
        print('%s it %d  Luefter %.2f l/s | Rippen %.3f, Heatbreak-Ebene %.3f, links vorbei %.3f, rechts vorbei %.3f, unten vorbei %.3f l/s | um Heatbreak %.2f m/s (%d%%)'%(n,T,Q,fin,hbf,L_,R_,u,g.mean(),100*v.mean()))
        if os.path.isdir('/tmp/cfd/%s/processor0/2020'%n): print('    Waermeabgabe Kuehlkoerper %.3f W/K, Heatbreak %.4f W/K'%(waerme(n,1020),waerme(n,2020)))
