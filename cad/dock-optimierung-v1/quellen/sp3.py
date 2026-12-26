import cadquery as cq
V=cq.Vector; sp=cq.Shape.importBrep('spacer_p.brep'); bp=cq.Shape.importBrep('backeddy.brep'); kl=cq.Shape.importBrep('kl_1.brep'); dk=cq.Shape.importBrep('dk_p.brep')
for dz in(-2.875,-1.5,0,1.5,2.875):
    s=sp.translate(V(0,0,dz)); x=s.intersect(bp); b=x.BoundingBox() if x.Volume()>.01 else None
    print('Versatz',dz,'Backplate',round(x.Volume(),2),[round(v,1) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)] if b else '','Cowl',round(s.intersect(kl).Volume(),2))
# Andockweg: Werkzeug kommt von hinten (+y): Cowl und Backplate um d nach hinten geschoben
for d in(2,5,10,15,25,40):
    print('Werkzeug %d mm vor dem Dock: Spacer/Cowl %.2f  Spacer/Backplate %.2f  Dock/Cowl %.2f'%(d,sp.intersect(kl.translate(V(0,d,0))).Volume(),sp.intersect(bp.translate(V(0,d,0))).Volume(),dk.intersect(kl.translate(V(0,d,0))).Volume()))
