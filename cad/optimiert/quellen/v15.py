import cadquery as cq,vtk,matplotlib.font_manager as fm
from fest import sp
from sicher import lage,magnete
L=lambda f:cq.Shape.importBrep(f+'.brep'); V=cq.Vector; BL=(.35,.6,.8); OR=(.95,.55,.1); RO=(.8,.1,.1); GN=(.25,.65,.35); GR=(.25,.26,.29); AU=(.86,.66,.28)
bx=lambda *b:cq.Solid.makeBox(b[1]-b[0],b[3]-b[2],b[5]-b[4],V(b[0],b[2],b[4]))
B=L('kh_1'); O=B.cut(L('kf_1')); O=cq.Compound.makeCompound([s for s in O.Solids() if s.Volume()>3]); R=O.intersect(bx(-15.1,15.1,-60,-38,-34,-27.6)); BD=L('blende'); YE=(.93,.75,.2); LU=L('n_luefterA'); H=L('o_hotA'); K=bx(-40,40,-60,-10,-40,-31.2); cut=lambda s:s.intersect(K)
P=[(p,GN) for s in(1,-1) for n,p in lage(s).items() if n!='stift']+[(sp(L('stopfen'),s),GN) for s in(1,-1)]; M=[(p,RO) for s in(1,-1) for p in magnete(s).values()]
ex=[(m.translate(V(s*11,0,0)),RO) for s in(1,-1) for n,m in magnete(s).items() if n=='liegend']+[(sp(L('stopfen'),s).translate(V(s*21,0,0)),GN) for s in(1,-1)]
w=vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetSize(2600,2300); w.SetMultiSamples(8)
def act(r,s,col,off=0):
    n=vtk.vtkPolyDataNormals(); n.SetInputData(s.toVtkPolyData(.02,.2,False)); n.SetFeatureAngle(25); q=vtk.vtkPolyDataMapper(); q.SetInputConnection(n.GetOutputPort()); q.ScalarVisibilityOff()
    if off: q.SetResolveCoincidentTopologyToPolygonOffset(); q.SetRelativeCoincidentTopologyPolygonOffsetParameters(-2,-2)
    a=vtk.vtkActor(); a.SetMapper(q); a.GetProperty().SetColor(*col); a.GetProperty().SetAmbient(.2); r.AddActor(a)
F=[([(B,BL),(LU.translate(V(0,-26,0)),GR),(BD.translate(V(0,-46,0)),YE)]+ex,(.75,-1,.35),'Lüfter, Blende (gelb), Magnete (rot) mit Stopfen (grün)',1.2,(0,0,1),R),
 ([(B,BL),(LU,GR),(BD,YE)]+[(sp(L('stopfen'),s),BL) for s in(1,-1)],(.45,-1,.25),'Zusammengebaut: Magnete unsichtbar, Blende gelb nur zur Ansicht',1.2,(0,0,1),R),
 ([(B,BL)],(-.5,1,.6),'von hinten: Schlitz des Ringkanals zur Düse',1.2,(0,0,1),R),
 ([(cut(B),BL),(cut(H),AU),(cut(L('eddy2')),(.3,.36,.75))]+[(cut(p),c) for p,c in P+M if p.BoundingBox().zmin<-31.25],(0,0,1),'Schnitt von oben: Düse (gelb), Eddy (blau), Magnete (rot)',1.1,(0,1,0),cut(R))]
for i,(S,pos,t,z,up,o) in enumerate(F):
    r=vtk.vtkRenderer(); r.SetBackground(.94,.95,.97); r.SetViewport(i%2/2,(1-i//2)/2,(i%2+1)/2,(2-i//2)/2); [act(r,*q) for q in S]; act(r,o,OR,1)
    x=vtk.vtkTextActor(); x.SetInput(t); p=x.GetTextProperty(); p.SetColor(.1,.1,.1); p.SetFontSize(32); p.SetFontFamily(4); p.SetFontFile(fm.findfont('DejaVu Sans')); x.SetPosition(25,20); r.AddActor(x); w.AddRenderer(r)
    k=r.GetActiveCamera(); k.ParallelProjectionOn(); k.SetFocalPoint(0,0,0); k.SetPosition(*pos); k.SetViewUp(*up); r.ResetCamera(); k.Zoom(z); r.ResetCameraClippingRange()
w.Render(); G=vtk.vtkWindowToImageFilter(); G.SetInput(w); G.ReadFrontBufferOff(); p=vtk.vtkPNGWriter(); p.SetFileName('Bild_Cowl2.png'); p.SetInputConnection(G.GetOutputPort()); p.Write()
