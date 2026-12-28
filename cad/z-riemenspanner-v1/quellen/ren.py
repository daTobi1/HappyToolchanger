import vtk,cadquery as cq
def actor(s,c,op=1,tol=.08):
    s=cq.Shape.cast(s) if not isinstance(s,cq.Shape) else s
    V,T=s.tessellate(tol,.25); P=vtk.vtkPoints(); [P.InsertNextPoint(*v.toTuple()) for v in V]; C=vtk.vtkCellArray()
    for t in T:
        C.InsertNextCell(3); [C.InsertCellPoint(i) for i in t]
    d=vtk.vtkPolyData(); d.SetPoints(P); d.SetPolys(C); n=vtk.vtkPolyDataNormals(); n.SetInputData(d); n.SetFeatureAngle(25)
    m=vtk.vtkPolyDataMapper(); m.SetInputConnection(n.GetOutputPort()); a=vtk.vtkActor(); a.SetMapper(m); a.GetProperty().SetColor(*c); a.GetProperty().SetOpacity(op)
    fe=vtk.vtkFeatureEdges(); fe.SetInputConnection(n.GetOutputPort()); fe.BoundaryEdgesOn(); fe.FeatureEdgesOn(); fe.SetFeatureAngle(30); fe.ManifoldEdgesOff(); fe.NonManifoldEdgesOff()
    fm=vtk.vtkPolyDataMapper(); fm.SetInputConnection(fe.GetOutputPort()); fm.ScalarVisibilityOff(); b=vtk.vtkActor(); b.SetMapper(fm); b.GetProperty().SetColor(.1,.1,.1); b.GetProperty().SetLineWidth(1.2)
    return [a,b]
def shot(out,views,size=(1600,900)):
    """views: [(actors,dir,focal,scale,titel)]"""
    w=vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetSize(*size); w.SetMultiSamples(4); N=len(views)
    for i,(ac,d,f,sc,ti) in enumerate(views):
        r=vtk.vtkRenderer(); r.SetBackground(1,1,1); r.SetViewport(i/N,0,(i+1)/N,1); [r.AddActor(a) for a in ac]; w.AddRenderer(r)
        k=r.GetActiveCamera(); k.SetFocalPoint(*f); k.SetPosition(*[f[j]+d[j]*500 for j in range(3)]); k.SetViewUp(0,0,1) if abs(d[2])<.99 else k.SetViewUp(0,1,0)
        k.ParallelProjectionOn(); k.SetParallelScale(sc); r.ResetCameraClippingRange()
        t=vtk.vtkTextActor(); t.SetInput(ti); t.GetTextProperty().SetFontSize(24); t.GetTextProperty().SetColor(0,0,0); t.SetPosition(15,size[1]-40); r.AddActor2D(t)
    w.Render(); g=vtk.vtkWindowToImageFilter(); g.SetInput(w); p=vtk.vtkPNGWriter(); p.SetFileName(out); p.SetInputConnection(g.GetOutputPort()); p.Write()
