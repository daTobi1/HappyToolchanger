import cadquery as cq,vtk,sys,matplotlib.font_manager as fm
V=cq.Vector; L=lambda n:cq.Shape.importBrep(n+'.brep'); bx=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
TE=(.42,.66,.64);OR=(.9,.45,.15);RO=(.8,.12,.12);GN=(.25,.65,.35);AL=(.72,.73,.76);BL=(.3,.55,.75)
pr=bx(-45,45,-73.2,-53.2,-65.9,-45.9)
for a in range(4): pr=pr.cut(bx(-45,45,-3.1,3.1,7,10.1).fuse(bx(-45,45,-5.5,5.5,4.5,8.2)).rotate(V(0,0,0),V(1,0,0),90*a).translate(V(0,-63.2,-55.9)))
MB=[(-19.69,-52.99),(-19.69,-20.39),(19.69,-52.99),(19.69,-20.39)]
mz=lambda x,y,d=0:cq.Solid.makeCylinder(3,3,V(x,y,-37.05-d),V(0,0,1)); my=lambda x,z:cq.Solid.makeCylinder(3,3,V(x,-60.6,z),V(0,1,0))
S={k:L('dn_st_'+k) for k in('rund','oben','unten','lang')}
def teile(v,ex=0):
    sp=V(0,.83 if v=='C' else 0,0)   # einteilig: vordere Platte 0,83 mm weiter hinten
    T=[(L('dn_u'+v),TE),(L('dn_rahmen').translate(V(0,0,ex*.9)),OR)] if v in 'AB' else [(L('dn_eins'),TE)]
    T+=[(L('dn_winkel').translate(V(0,ex*1.2,-ex*1.2)),(.95,.75,.2))]
    for x,y in MB: T+=[(mz(x,y,ex),RO),(S['rund'].translate(V(x,y,-45.8-ex*1.9)),GN)]
    for x,z in((-18.48,26.93),(18.52,26.93)): T+=[(my(x,z).translate(sp+V(0,0,ex*(.9 if v in 'AB' else 0)+ex*.55)),RO),(S['oben'].translate(sp+V(x,-60.67,30.0+ex*(.9 if v in 'AB' else 0)+ex*.95)),GN)]
    for x,z in((-19.7,-27.05),(19.69,-27.05)):
        if v in 'AB': T+=[(my(x,z).translate(V(0,0,ex*.45)),RO),(S['unten'].translate(V(x,-60.67,-33.45+ex*.25)),GN)]
        else: T+=[(my(x,z).translate(sp+V(0,0,-ex*1.5)),RO),(S['lang'].translate(sp+V(x,-60.67,-45.75-ex*2.1)),GN)]
    return T
def bild(aus,F,cols,size):
    w=vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetSize(*size); w.SetMultiSamples(8); rows=-(-len(F)//cols)
    for i,(ps,pos,t,up) in enumerate(F):
        r=vtk.vtkRenderer(); r.SetBackground(.95,.955,.97); a,b=i%cols,i//cols; r.SetViewport(a/cols,1-(b+1)/rows,(a+1)/cols,1-b/rows)
        for s,col in ps:
            n=vtk.vtkPolyDataNormals(); n.SetInputData(s.toVtkPolyData(.03,.2,False)); n.SetFeatureAngle(25); q=vtk.vtkPolyDataMapper(); q.SetInputConnection(n.GetOutputPort()); q.ScalarVisibilityOff(); o=vtk.vtkActor(); o.SetMapper(q); g=o.GetProperty(); g.SetColor(*col); g.SetAmbient(.22); r.AddActor(o)
        x=vtk.vtkTextActor(); x.SetInput(t); p=x.GetTextProperty(); p.SetColor(.1,.1,.1); p.SetFontSize(30); p.SetFontFamily(4); p.SetFontFile(fm.findfont('DejaVu Sans')); x.SetPosition(20,16); r.AddActor(x)
        k=r.GetActiveCamera(); k.ParallelProjectionOn(); k.SetFocalPoint(0,0,0); k.SetPosition(*pos); k.SetViewUp(*up); r.ResetCamera(); k.Zoom(1.15); r.ResetCameraClippingRange(); w.AddRenderer(r)
    w.Render(); G=vtk.vtkWindowToImageFilter(); G.SetInput(w); G.ReadFrontBufferOff(); p=vtk.vtkPNGWriter(); p.SetFileName(aus); p.SetInputConnection(G.GetOutputPort()); p.Write()
Z=(0,0,1); N={'A':'Variante A: Unterteil und Rahmen getrennt, Haltewinkel (gelb) hinten am Profil','B':'Variante B: Passkeil und Winkelanschlag vorn','C':'Variante C: Dock aus einem Stück, Haltewinkel (gelb) hinten am Profil'}
if __name__=='__main__':
    for v in sys.argv[1:]:
        cut=bx(-60,0.02,-90,0,-70,50)
        bild('Dock_%s.png'%v,[(teile(v)+[(pr,AL)],(.6,-1,.55),N[v],Z),(teile(v),(.5,-.7,-1),'von unten: Führungskeil, Haltewinkel, Stopfen in den Magnetbohrungen',Z),
          (teile(v,10)+[(L('kl_1'),BL)],(-.75,.8,.45),'Magnete (rot) und Stopfen (grün) werden nachträglich eingeschoben',Z),
          ([(s.intersect(cut),c) for s,c in teile(v)+[(pr,AL)]],(1,0,0),'Schnitt von der Seite: Sitz auf dem Profil',Z)],2,(2600,2200))
