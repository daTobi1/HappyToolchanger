import cadquery as cq,vtk,matplotlib.font_manager as fm
L=lambda f:cq.Shape.importBrep(f+'.brep'); V=cq.Vector; bx=lambda *b:cq.Solid.makeBox(b[1]-b[0],b[3]-b[2],b[5]-b[4],V(b[0],b[2],b[4])); BL=(.35,.6,.8); OR=(.95,.55,.1)
A,Bn=L('ms_1'),L('kf_1'); K=(-40,40,-52,-20,-40,-29.0); neu=Bn.cut(A)
neu=cq.Compound.makeCompound([s for s in neu.Solids() if 5<s.Volume()<1000])
w=vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetSize(2600,1250); w.SetMultiSamples(8)
def act(r,s,col):
    n=vtk.vtkPolyDataNormals(); n.SetInputData(s.toVtkPolyData(.02,.2,False)); n.SetFeatureAngle(25); q=vtk.vtkPolyDataMapper(); q.SetInputConnection(n.GetOutputPort()); q.ScalarVisibilityOff(); a=vtk.vtkActor(); a.SetMapper(q); a.GetProperty().SetColor(*col); a.GetProperty().SetAmbient(.2); r.AddActor(a)
H=L('o_hotA').intersect(bx(-20,20,-60,-20,-40,-29)); ed=L('eddy2').intersect(bx(-20,20,-60,-20,-40,-29))
for i,(S,t,pos,f,sc) in enumerate((([(A.intersect(bx(*K)),BL),(H,(.86,.66,.28)),(ed,(.3,.36,.75))],'heute: Schnitt durch die Luftkanäle, von oben',(0,0,1),(0,-36,0),19),([(Bn.intersect(bx(*K)),BL),(H,(.86,.66,.28)),(ed,(.3,.36,.75))],'neu: Stege weiter vorne, hinten geschlossen (orange)',(0,0,1),(0,-36,0),19))):
    r=vtk.vtkRenderer(); r.SetBackground(.94,.95,.97); r.SetViewport(i/2,0,(i+1)/2,1); [act(r,*q) for q in S]
    if i:
        act(r,neu.intersect(bx(-40,40,-52,-20,-40,-28.98)),OR)
    x=vtk.vtkTextActor(); x.SetInput(t); p=x.GetTextProperty(); p.SetColor(.1,.1,.1); p.SetFontSize(34); p.SetFontFamily(4); p.SetFontFile(fm.findfont('DejaVu Sans')); x.SetPosition(25,20); r.AddActor(x); w.AddRenderer(r)
    q=r.GetActiveCamera(); q.ParallelProjectionOn(); q.SetFocalPoint(*f); q.SetPosition(*[f[k]+pos[k]*300 for k in range(3)]); q.SetViewUp(0,1,0); q.SetParallelScale(29); r.ResetCameraClippingRange()
w.Render(); G=vtk.vtkWindowToImageFilter(); G.SetInput(w); G.ReadFrontBufferOff(); p=vtk.vtkPNGWriter(); p.SetFileName('Luftkanal_vorher_nachher.png'); p.SetInputConnection(G.GetOutputPort()); p.Write()
