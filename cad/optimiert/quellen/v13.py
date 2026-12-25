import cadquery as cq,vtk,matplotlib.font_manager as fm
from sicher import lage,magnete
L=lambda f:cq.Shape.importBrep(f+'.brep'); V=cq.Vector; bx=lambda *b:cq.Solid.makeBox(b[1]-b[0],b[3]-b[2],b[5]-b[4],V(b[0],b[2],b[4])); BL=(.35,.6,.8); OR=(.95,.55,.1); RO=(.8,.1,.1); GN=(.25,.65,.35)
B=L('kf_1'); neu=cq.Compound.makeCompound([s for s in B.cut(L('ms_1')).Solids() if 5<s.Volume()<1000]); print(len(neu.Solids()))
P=[(p,GN) for s in(1,-1) for p in lage(s).values()]+[(p,RO) for s in(1,-1) for p in magnete(s).values()]
w=vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetSize(2600,2300); w.SetMultiSamples(8)
def act(r,s,col,off=0):
    n=vtk.vtkPolyDataNormals(); n.SetInputData(s.toVtkPolyData(.02,.2,False)); n.SetFeatureAngle(25); q=vtk.vtkPolyDataMapper(); q.SetInputConnection(n.GetOutputPort()); q.ScalarVisibilityOff()
    if off: q.SetResolveCoincidentTopologyToPolygonOffset(); q.SetRelativeCoincidentTopologyPolygonOffsetParameters(-2,-2)
    a=vtk.vtkActor(); a.SetMapper(q); a.GetProperty().SetColor(*col); a.GetProperty().SetAmbient(.2); r.AddActor(a)
K=bx(-40,40,-60,-10,-40,-31); cut=lambda s:s.intersect(K)
F=[([(B,BL)]+P,(.6,-1,.35),'von vorn',1.1),([(B,BL)]+P,(-.5,1,.45),'von hinten mit Magneten (rot) und Sicherungen (grün)',1.1),
 ([(B,BL)]+P,(.55,.75,-1.),'von schräg unten: Luftöffnungen',1.1),
 ([(cut(B),BL)]+[(cut(p),c) for p,c in P if p.BoundingBox().zmin<-31.05]+[(L('o_hotA').intersect(K),(.86,.66,.28)),(L('eddy2').intersect(bx(-40,40,-60,-16,-40,-31)),(.3,.36,.75))],(0,0,1),'Schnitt von oben: Düse (gelb), Eddy (blau)',1.1)]
for i,(S,pos,t,z) in enumerate(F):
    r=vtk.vtkRenderer(); r.SetBackground(.94,.95,.97); r.SetViewport(i%2/2,(1-i//2)/2,(i%2+1)/2,(2-i//2)/2); [act(r,*q) for q in S]; act(r,neu if i<3 else cut(neu),OR,1)
    x=vtk.vtkTextActor(); x.SetInput(t); p=x.GetTextProperty(); p.SetColor(.1,.1,.1); p.SetFontSize(34); p.SetFontFamily(4); p.SetFontFile(fm.findfont('DejaVu Sans')); x.SetPosition(25,20); r.AddActor(x); w.AddRenderer(r)
    k=r.GetActiveCamera(); k.ParallelProjectionOn(); k.SetFocalPoint(0,0,0); k.SetPosition(*pos); k.SetViewUp(*((0,1,0) if i==3 else (0,0,1))); r.ResetCamera(); k.Zoom(z); r.ResetCameraClippingRange()
w.Render(); G=vtk.vtkWindowToImageFilter(); G.SetInput(w); G.ReadFrontBufferOff(); p=vtk.vtkPNGWriter(); p.SetFileName('Bild_Cowl.png'); p.SetInputConnection(G.GetOutputPort()); p.Write()
