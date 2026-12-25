import vtk,sys,numpy as np,glob,os
from vtk.util.numpy_support import vtk_to_numpy as N
YN=-36.07;PZ=-35.4;P0,QM=float(os.environ.get('P0',120)),float(os.environ.get('QM',1.71))
def lade(n):
    r=vtk.vtkOpenFOAMReader(); f='/tmp/cfd/%s/c.foam'%n; open(f,'w').close(); r.SetFileName(f); r.UpdateInformation(); r.CreateCellToPointOn(); r.EnableAllPatchArrays(); r.UpdateInformation(); t=r.GetTimeValues(); T=t.GetValue(t.GetNumberOfTuples()-1); r.UpdateTimeStep(T); r.Update(); o=r.GetOutput(); m=o.GetBlock(0); inl=None
    for i in range(1,o.GetNumberOfBlocks()):
        b=o.GetBlock(i)
        for j in range(b.GetNumberOfBlocks()):
            if o.GetBlock(i).GetMetaData(j).Get(vtk.vtkCompositeDataSet.NAME())=='geblaese_einlass': inl=b.GetBlock(j)
    return m,inl,T
def probe(m,P):
    p=vtk.vtkPoints(); [p.InsertNextPoint(*(q*1e-3)) for q in P]; d=vtk.vtkPolyData(); d.SetPoints(p); f=vtk.vtkProbeFilter(); f.SetInputData(d); f.SetSourceData(m); f.Update(); o=f.GetOutput().GetPointData(); v=N(o.GetArray('vtkValidPointMask')).astype(bool); return N(o.GetArray('U')),v
def gr(x,y,z): return np.array(np.meshgrid(x,y,z,indexing='ij')).reshape(3,-1).T
a=np.arange
Z={'Ueberhang vorn, 0-3 mm unter Oberkante':gr(a(.25,8,.5),a(YN-1.5,YN-.1,.25),a(PZ-3,PZ,.25)),'Oberflaeche hinter der Duese':gr(a(.25,8,.5),a(YN+.5,YN+8,.5),a(PZ+.15,PZ+.8,.15)),'direkt um die Duesenspitze (r 1-4 mm)':np.array([[r*np.cos(w),YN+r*np.sin(w),z] for r in a(1,4.1,.5) for w in a(-1.5,1.51,.1) for z in a(PZ+.1,PZ+1.2,.2)]),'Wand vorn 0,3 mm davor, 0-2 mm tief, Mitte 8 mm':gr(a(.25,4,.25),[YN-.3],a(PZ-2,PZ,.2)),'Heizblock seitlich 0,4 mm davor':gr([7.9],a(YN-4,YN+4,.5),a(-29,-20,.5)),'rundum r 1,5-8 mm, 0,4 mm ueber Oberkante':(RI:=np.array([[r*np.cos(w),YN+r*np.sin(w),PZ+.4] for r in a(1.5,8.1,.5) for w in a(-1.55,1.56,.07)])),'  davon vorn':RI[RI[:,1]<YN],'  davon hinten':RI[RI[:,1]>YN],'Eddy-Gehaeuse 0,5 mm davor':gr(a(.25,5,.5),[-26.3],a(-34,-31,.5)),'Seitenflaeche rechts, 0-3 mm':gr(a(10.15,11.5,.25),a(YN+1,YN+12,.5),a(PZ-3,PZ,.25))}
if __name__=='__main__':
    for n in sys.argv[1:]:
        m,i,T=lade(n); cd=i.GetCellData(); q=vtk.vtkCellSizeFilter(); q.SetInputData(i); q.Update(); A=N(q.GetOutput().GetCellData().GetArray('Area')); p=N(cd.GetArray('p')); dp=1.2*(p*A).sum()/A.sum(); U=N(cd.GetArray('U'))[:,2]; Q=-(U*A).sum()*1e3
        k=dp/Q**2; Qb=(-P0/QM+np.sqrt((P0/QM)**2+4*k*P0))/(2*k); s=Qb/Q
        print('%s it %d  Q %.2f l/s dp %.0f Pa -> Betriebspunkt %.2f l/s'%(n,T,Q,dp,Qb))
        for z,P in Z.items(): u,v=probe(m,P); g=np.linalg.norm(u[v],axis=1)*s; print('   %-42s mittel %.2f  max %.1f m/s, schwaechstes Zehntel %.1f (%d%% gueltig)'%(z,g.mean(),g.max(),np.quantile(g,.1),100*v.mean()))
