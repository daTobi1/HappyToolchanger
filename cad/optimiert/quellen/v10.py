import cadquery as cq,vtk
L=lambda n:cq.Shape.importBrep(n+'.brep'); OR=(.9,.42,.14);PU=(.55,.38,.72);BL=(.3,.55,.75);AU=(.86,.66,.28);TE=(.45,.68,.66);GR=(.28,.28,.3);ED=(.3,.36,.75);WH=(.85,.84,.8)
mA,mB,ob,c1,c0=[L(x) for x in('p_mountA','p_mountB','o_orb','kh_1','kf_0')]
kopf=lambda v,m,c:[(m,OR),(ob,PU),(c,BL),(L('o_hot'+v),AU),(L('backeddy2'),TE),(L('eddy2'),ED),(L('n_luefter'+v),GR),(L('o_tl%s_0'%v),GR),(L('o_tl%s_1'%v),(.6,.6,.63)),(L('o_tl%s_2'%v),WH),(L('o_tl%s_3'%v),WH),(L('o_tl%s_4'%v),WH)]
def bild(aus,F,cols,size):
    w=vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetSize(*size); w.SetMultiSamples(8); rows=-(-len(F)//cols)
    for i,(ps,pos,t) in enumerate(F):
        r=vtk.vtkRenderer(); r.SetBackground(.95,.955,.97); a,b=i%cols,i//cols; r.SetViewport(a/cols,1-(b+1)/rows,(a+1)/cols,1-b/rows); r.RemoveAllLights(); r.AutomaticLightCreationOff()
        for p,k in(((-.5,.6,1),.8),((.9,.2,.6),.35),((0,-.8,.5),.2)): l=vtk.vtkLight(); l.SetLightTypeToCameraLight(); l.SetPosition(*p); l.SetFocalPoint(0,0,0); l.SetIntensity(k); r.AddLight(l)
        for s,col in ps:
            n=vtk.vtkPolyDataNormals(); n.SetInputData(s.toVtkPolyData(.03,.2,False)); n.SetFeatureAngle(25); q=vtk.vtkPolyDataMapper(); q.SetInputConnection(n.GetOutputPort()); q.ScalarVisibilityOff(); o=vtk.vtkActor(); o.SetMapper(q); g=o.GetProperty(); g.SetColor(*col); g.SetAmbient(.22); g.SetSpecular(.12); r.AddActor(o)
        x=vtk.vtkTextActor(); x.SetInput(t); x.GetTextProperty().SetColor(.1,.1,.1); x.GetTextProperty().SetFontSize(34); x.SetPosition(24,18); r.AddActor(x)
        k=r.GetActiveCamera(); k.ParallelProjectionOn(); k.SetFocalPoint(0,0,0); k.SetPosition(*pos); k.SetViewUp(0,0,1); r.ResetCamera(); k.Zoom(1.12 if cols==2 and len(F)>2 else (1.0 if 'Cowl' in aus else 1.08)); r.ResetCameraClippingRange(); w.AddRenderer(r)
    w.Render(); G=vtk.vtkWindowToImageFilter(); G.SetInput(w); G.ReadFrontBufferOff(); p=vtk.vtkPNGWriter(); p.SetFileName(aus); p.SetInputConnection(G.GetOutputPort()); p.Write()
from fest import sp as _sp
EX=[(L('blende'),BL)]+[(_sp(L('stopfen'),s),BL) for s in(1,-1)]
bild('Bild_Mounts.png',[([(mB,OR)],(.7,-1,-.55),'Hotend-Mount T0, von vorn unten'),([(mA,OR)],(.7,-1,-.55),'Hotend-Mount T1 bis T5, von vorn unten'),([(ob,PU)],(.6,-1,.7),'Orbiter-Mount, von vorn oben'),([(mA,OR)],(-.7,1,.55),'Hotend-Mount T1 bis T5, von hinten oben')],2,(2400,1600))
bild('Bild_Cowl.png',[([(c1,BL)],(.6,-1,.35),'Cowl T1, von vorn'),([(c1,BL)],(-.5,1,.4),'Cowl T1, von hinten')],2,(2400,1400))
bild('Bild_Druckkopf.png',[(kopf('A',mA,c1)+EX,(.7,-1,.3),'Druckkopf T1 zusammengebaut'),([q for q in kopf('A',mA,c1) if q[1]!=BL],(.9,-1,.15),'ohne Cowl')],2,(2400,1700))
