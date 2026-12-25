import cadquery as cq,vtk,matplotlib.font_manager
from sicher import *
from fest import sp as sq
L=lambda f:cq.Shape.importBrep(f+'.brep'); c=L('kh_1'); BL=(.35,.6,.8);RO=(.8,.1,.1);OR=(.95,.55,.1);SW=(.12,.12,.12)
w=vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetSize(2600,2000); w.SetMultiSamples(8)
def act(r,s,col):
    n=vtk.vtkPolyDataNormals(); n.SetInputData(s.toVtkPolyData(.02,.2,False)); n.SetFeatureAngle(25); q=vtk.vtkPolyDataMapper(); q.SetInputConnection(n.GetOutputPort()); q.ScalarVisibilityOff(); a=vtk.vtkActor(); a.SetMapper(q); a.GetProperty().SetColor(*col); a.GetProperty().SetAmbient(.2); r.AddActor(a)
def zu(S,d): return [(s.moved(cq.Location(V(*d)*g)),k) for s,k,g in S]
W1,M1=lage(1),magnete(1); W0,M0=lage(-1),magnete(-1); W1['stift']=sq(L('stopfen'),1); W0['stift']=sq(L('stopfen'),-1); kl=lambda *b:c.intersect(quader(*b))
ax=(OB-UN).normalized()
expl=[(c,BL)]
for s,W,M in((1,W1,M1),(-1,W0,M0)):
    for n,mn,d,g1,g2 in(('hinten','hinten',V(0,1,0),9,17),('vorn','vorn',V(0,0,1),18,26),('oben','oben',V(0,1,0),15,20)): expl+=[(M[mn].translate(d*g1),RO),(W[n].translate(d*g2),OR)]
    a=V(0,0,1); expl+=[(M['liegend'].translate(V(s*12,0,0)),RO),(W['stift'].translate(V(s*20,0,0)),OR)]
B1=(5,30,-60,-44,-40,-16)
F=[(expl,(-.5,1,.55),'Reihenfolge: erst der Magnet (rot), dann die Sicherung (orange)',(0,-34,-1),47,(0,0,1)),
 ([(kl(5,30,-60,-10,-40,-31.),BL)]+[(M1[k].intersect(quader(5,30,-60,-10,-40,-31.)),RO) for k in('hinten','liegend')]+[(W1['hinten'].intersect(quader(5,30,-60,-10,-40,-31)),OR),(W1['stift'].intersect(quader(5,30,-60,-10,-40,-31)),OR),(L('backeddy2').intersect(quader(5,30,-60,-10,-40,-31)),(.45,.68,.66))],(0,0,1),'Schnitt von oben: hinten Stopfen vor der Backplate (türkis),\nvorn bündiger Stopfen von außen',(20,-34,0),24,(0,1,0)),
 ([(kl(5,30,-53.21,-10,-40,-10),BL)]+[(M1[k].intersect(quader(5,30,-53.21,-10,-40,-10)),RO) for k in('vorn','liegend')]+[(W1['vorn'].intersect(quader(5,30,-53.21,-10,-40,-10)),OR),(W1['stift'],OR)],(0,-1,0),'Schnitt von vorn: Stopfen über dem stehenden Magneten',(20,0,-25),11.5,(0,0,1)),
 ([(c.intersect(quader(5,18.5,-60,-40,15,40)),BL),(M1['oben'].intersect(quader(5,18.5,-60,-40,15,40)),RO),(W1['oben'].intersect(quader(5,18.5,-60,-40,15,40)),OR),(L('p_mountA').intersect(quader(5,18.5,-60,-37,15,40)),(.55,.4,.3)),(L('o_orb').intersect(quader(5,18.5,-60,-37,15,40)),(.55,.38,.72))],(1,0,0),'Schnitt oben: Stopfen vor Hotend-Mount (braun)\nund Orbiter-Mount (lila)',(0,-46,26),12,(0,0,1))]
for i,(S,pos,t,f,sc,up) in enumerate(F):
    r=vtk.vtkRenderer(); r.SetBackground(.94,.95,.97); r.SetViewport(i%2/2,(1-i//2)/2,(i%2+1)/2,(2-i//2)/2)
    for s,col in S: act(r,s,col)
    x=vtk.vtkTextActor(); x.SetInput(t); p=x.GetTextProperty(); p.SetColor(.1,.1,.1); p.SetFontSize(34); p.SetFontFamily(4); p.SetFontFile(__import__('matplotlib').font_manager.findfont('DejaVu Sans')); x.SetPosition(25,20); r.AddActor(x); w.AddRenderer(r)
    q=r.GetActiveCamera(); q.ParallelProjectionOn(); q.SetFocalPoint(*f); q.SetPosition(*[f[k]+pos[k]*300 for k in range(3)]); q.SetViewUp(*up); q.SetParallelScale(sc); r.ResetCameraClippingRange()
w.Render(); G=vtk.vtkWindowToImageFilter(); G.SetInput(w); G.ReadFrontBufferOff(); p=vtk.vtkPNGWriter(); p.SetFileName('Magnete_gesichert.png'); p.SetInputConnection(G.GetOutputPort()); p.Write()
