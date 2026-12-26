import sys
from strahl import *
kd2=None
def platte(Th,Ta,h,lu,eps=EPS,dx=.3,fa=1.):
    """Voxelmodell des Blechs; lu: Luftanteil je Oberflaechenpunkt (kd,w) oder None"""
    b=S['Blech']; B=b.BoundingBox(); n=[int(np.ceil((q)/dx))+1 for q in(B.xlen,B.ylen,B.zlen)]; ax=[np.arange(n[i])*dx+[B.xmin,B.ymin,B.zmin][i]+dx/2 for i in range(3)]; X=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3)
    e=vtk.vtkSelectEnclosedPoints(); p=vtk.vtkPolyData(); vp=vtk.vtkPoints(); vp.SetData(numpy_to_vtk(X.copy(),1)); p.SetPoints(vp); e.SetInputData(p); cl=vtk.vtkCleanPolyData(); cl.SetInputData(pd(b)); cl.Update(); e.SetSurfaceData(cl.GetOutput()); e.Update(); I=N(e.GetOutput().GetPointData().GetArray('SelectedPoints')).astype(bool).reshape(n)
    id_=-np.ones(n,int); id_[I]=np.arange(I.sum()); X=X.reshape(*n,3); z=np.load('st_Blech.npz'); kn=cKDTree(np.c_[z['P'],z['N']*2]); r=[];c=[];v=[]; nn=I.sum(); G=np.zeros(nn); Q=np.zeros(nn); FA=[]
    for a in range(3):
        for sg in(-1,1):
            J=np.roll(I,-sg,a); k=np.arange(n[a])==(n[a]-1 if sg>0 else 0); sh=[1,1,1]; sh[a]=-1; J=J&~k.reshape(sh); m=I&J; i1=id_[m]; i2=np.roll(id_,-sg,a)[m]; g=KABS*dx*1e-3; r+=[i1,i1]; c+=[i1,i2]; v+=[np.full(len(i1),g),np.full(len(i1),-g)]
            m=I&~J; i1=id_[m]; nrm=np.zeros(3); nrm[a]=sg; P=X[m]+nrm*dx/2; j=kn.query(np.c_[P,np.tile(nrm*2,(len(P),1))])[1]; FA.append((i1,z['F'][j]*fa,z['w'][j]))
    A0=dx*dx*1e-6; T=np.full(nn,Ta+20.)
    K=sp.csr_matrix((np.concatenate(v),(np.concatenate(r),np.concatenate(c))),(nn,nn))
    for it in range(25):
        D=np.zeros(nn); q=np.zeros(nn)
        for i1,F,w in FA:
            t=T[i1]+273.15; hr=4*eps*SIG*t**3; tl=Ta+(lu if lu is not None else w)*(Th-Ta) if not callable(lu) else lu(w); np.add.at(D,i1,(h+hr)*A0); np.add.at(q,i1,(h*tl+hr*T[i1]+eps*SIG*(F*((Th+273.15)**4)+(1-F)*(Ta+273.15)**4-t**4))*A0)
        Tn=sl.spsolve((K+sp.diags(D)).tocsc(),q); d=abs(Tn-T).max(); T=Tn
        if d<.05: break
    o=X[I][T.argmax()]; return T.max(),T.mean(),o,X[I],T
def punkt(nm,Th,Ta,h): # Fremdteile ohne Leitung
    z=np.load('st_%s.npz'%nm); F,w=z['F'],z['w']; T=np.full(len(F),Ta+20.)
    for _ in range(60): T=T-(h*(T-Ta-w*(Th-Ta))+EPS*SIG*((T+273.15)**4-F*(Th+273.15)**4-(1-F)*(Ta+273.15)**4))/(h+4*EPS*SIG*(T+273.15)**3)
    i=T.argmax(); return T.max(),np.quantile(T,.995),z['P'][i],T
if __name__=='__main__':
    # Waermeuebergang am Blech aus der Rechnung mit Blech=1
    o,_=lade('fneu2',4020); from flp import netz
    q=[]; 
    for p in patches(o,'ex0'):
        nr=vtk.vtkPolyDataNormals(); nr.SetInputData(p); nr.ComputeCellNormalsOn(); nr.ComputePointNormalsOff(); nr.SplittingOff(); nr.ConsistencyOff(); c=vtk.vtkCellCenters(); c.SetInputConnection(nr.GetOutputPort()); c.Update(); P=N(c.GetOutput().GetPoints().GetData()); M=N(c.GetOutput().GetPointData().GetArray('Normals'))
        for d in(.12e-3,):
            vp=vtk.vtkPoints(); vp.SetData(numpy_to_vtk((P-M*d).astype(float).copy(),1)); pp=vtk.vtkPolyData(); pp.SetPoints(vp); f=vtk.vtkProbeFilter(); f.SetInputData(pp); f.SetSourceData(netz(o)[0]); f.Update(); g=f.GetOutput().GetPointData(); ok=N(g.GetArray('vtkValidPointMask')).astype(bool); q.append(.028*(1-N(g.GetArray('T'))[ok])/d)
    q=np.concatenate(q); q=q[q>0]; h=np.median(q); print('h am Blech: Median %.0f, unteres Zehntel %.0f W/m2K'%(h,np.quantile(q,.1))); hk=min(np.quantile(q,.1) if np.quantile(q,.1)>8 else 8,h)
    for Th,Ta,hh in((270,60,h),(270,60,hk),(270,25,hk),(300,70,hk)):
        m,mi,o_,X,T=platte(Th,Ta,hh,None); print('Blech  Duese %d Bauraum %d h %.0f: max %.0f C bei %s, Mittel %.0f, Anteil >85 C %.1f%%'%(Th,Ta,hh,m,np.round(o_,1),mi,100*(T>85).mean()))
        for nm in('Hotend-Mount','Cowl'): a_,b_,p_,t_=punkt(nm,Th,Ta,hh); print('     %-13s max %.0f (99,5%%: %.0f) bei %s'%(nm,a_,b_,np.round(p_,1)))
