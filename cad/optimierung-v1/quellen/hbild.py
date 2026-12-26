import cadquery as cq,vtk,numpy as np
from vtk.util.numpy_support import vtk_to_numpy as N,numpy_to_vtk
from scipy.spatial import cKDTree
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
S=5.67e-8;E=.9
def temp(F,w,Th=225,Ta=60,h=35):
    T=np.full(len(F),Ta+20.)
    for _ in range(60): T=T-(h*(T-Ta-w*(Th-Ta))+E*S*((T+273.15)**4-F*(Th+273.15)**4-(1-F)*(Ta+273.15)**4))/(h+4*E*S*(T+273.15)**3)
    return T
lut=vtk.vtkLookupTable(); lut.SetNumberOfTableValues(256); cm=plt.get_cmap('turbo')
for i in range(256): lut.SetTableValue(i,*cm(i/255))
lut.SetRange(60,175); lut.SetNanColor(.72,.73,.76,1)
F=[]; CF=np.load('vg_cm350_1.npz'); KC=cKDTree(np.c_[CF['P'],CF['N']*3])
for brep,npz,t in(('kf_1','hp_kn_z5','Cowl, neue Luftkanäle (heute gleich warm)'),('k1_1','hp_k1_1','Cowl, lange Luftlippen (verworfen)'),('xo_13.0','hp_xo_13.0','Cowl, kurze Luftlippen (verworfen)'),('p_mountA','vg_p_mountA','Hotend-Mount mit Keil (neu)')):
    z=np.load(npz+'.npz'); P0,M0,ww=z['P'],z['N'],z['w'].copy()
    if npz[:2]=='hp': u=np.clip((P0[:,2]+20)/2,0,1); ww=(1-u)*ww+u*CF['w'][KC.query(np.c_[P0,M0*3])[1]]
    T=temp(z['F'],ww); print(t,'max %.0f'%T.max(),z['P'][T.argmax()].round(1))
    s=cq.Shape.importBrep(brep+'.brep').moved(cq.Location(cq.Vector(0,0,0)))
    if 'Cowl' in t: s=s.intersect(cq.Solid.makeBox(60,34,26,cq.Vector(5,-52,-38)))
    a=vtk.vtkAdaptiveSubdivisionFilter(); f=vtk.vtkTriangleFilter(); f.SetInputData(s.toVtkPolyData(.05,.3,False)); f.PassLinesOff(); f.PassVertsOff(); a.SetInputConnection(f.GetOutputPort()); a.SetMaximumEdgeLength(.8); n=vtk.vtkPolyDataNormals(); n.SetInputConnection(a.GetOutputPort()); n.ComputeCellNormalsOn(); n.SetFeatureAngle(25); n.ConsistencyOff(); n.Update(); o=n.GetOutput()
    c=vtk.vtkCellCenters(); c.SetInputData(o); c.Update(); C=N(c.GetOutput().GetPoints().GetData()); M=N(o.GetCellData().GetArray('Normals'))
    d,j=cKDTree(np.c_[z['P'],z['N']*3]).query(np.c_[C,M*3],k=4); W=1/(d+.2)**2; v=(W*T[j]).sum(1)/W.sum(1); v[d[:,0]>2.2]=np.nan
    x=numpy_to_vtk(v.copy(),1); x.SetName('T'); o.GetCellData().SetScalars(x); F.append((o,t+'\nheißeste Stelle etwa %d °C'%round(np.quantile(T,.998 if npz[:2]=='hp' else 1)),'Cowl' in t))
w=vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetSize(3200,1150); w.SetMultiSamples(8)
for i,(o,t,cow) in enumerate(F):
    r=vtk.vtkRenderer(); r.SetBackground(1,1,1); r.SetViewport(i*.235,0,(i+1)*.235,1); m=vtk.vtkPolyDataMapper(); m.SetInputData(o); m.SetLookupTable(lut); m.UseLookupTableScalarRangeOn(); m.SetScalarModeToUseCellData(); ac=vtk.vtkActor(); ac.SetMapper(m); ac.GetProperty().SetAmbient(.45); ac.GetProperty().SetDiffuse(.6); r.AddActor(ac)
    x=vtk.vtkTextActor(); x.SetInput(t); q=x.GetTextProperty(); q.SetColor(.1,.1,.1); q.SetFontSize(30); q.SetFontFamily(4); q.SetFontFile(__import__('matplotlib').font_manager.findfont('DejaVu Sans')); x.SetPosition(24,30); r.AddActor(x)
    k=r.GetActiveCamera(); k.ParallelProjectionOn(); k.SetFocalPoint(0,0,0); k.SetPosition(*((-1,.35,.3) if cow else (.7,-1,-.55))); k.SetViewUp(0,0,1); r.ResetCamera(); k.Zoom(1.2 if cow else 1.05); r.ResetCameraClippingRange(); w.AddRenderer(r)
r=vtk.vtkRenderer(); r.SetBackground(1,1,1); r.SetViewport(.94,0,1,1); b=vtk.vtkScalarBarActor(); b.SetLookupTable(lut); b.SetTitle('°C'); b.SetNumberOfLabels(6); b.SetLabelFormat('%.0f'); b.SetPosition(.1,.15); b.SetPosition2(.8,.7); b.GetLabelTextProperty().SetColor(0,0,0); b.GetTitleTextProperty().SetColor(0,0,0); r.AddActor2D(b); w.AddRenderer(r)
w.Render(); g=vtk.vtkWindowToImageFilter(); g.SetInput(w); g.ReadFrontBufferOff(); p=vtk.vtkPNGWriter(); p.SetFileName('Simulation_Hitze.png'); p.SetInputConnection(g.GetOutputPort()); p.Write()
