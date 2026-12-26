import cadquery as cq
V=cq.Vector
sp=cq.Shape.importBrep('fk_1.brep'); b=sp.BoundingBox()
sp=sp.translate(V(-(b.xmin+b.xmax)/2,-16.49-b.ymin,-45.9+(b.zmin-37.89))); sp.exportBrep('spacer_p.brep'); b=sp.BoundingBox(); print('Spacer',[round(v,2) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
dk=cq.Shape.importBrep('dk_p.brep')
def zyl(s,name):
    for f in s.Faces():
        if f.geomType()=='CYLINDER':
            from OCP.BRepAdaptor import BRepAdaptor_Surface
            a=BRepAdaptor_Surface(f.wrapped).Cylinder(); d=a.Axis().Direction(); p=a.Location(); fb=f.BoundingBox()
            if abs(d.Y())>.99 and fb.ymax>-30: print(name,'Zylinder Achse y: R %.2f x %.2f z %.2f y %.1f..%.1f'%(a.Radius(),p.X(),p.Z(),fb.ymin,fb.ymax))
zyl(sp,'Spacer'); zyl(dk,'Dock')
print('Ueberschneidung Spacer/Dock',round(sp.intersect(dk).Volume(),2))
for n in('kl_1','backeddy','n_hotA','eddy2','dn_winkel'): print(n,round(sp.intersect(cq.Shape.importBrep(n+'.brep')).Volume(),2))
# Profil des Spacers: Hoehe ueber x
for x in range(-33,34,6):
    c=sp.intersect(cq.Solid.makeBox(.5,30,60,V(x,-20,-60))); cb=c.BoundingBox(); print(x,round(cb.zmin,1),round(cb.zmax,1),'Dock hinten z', [round(v,1) for v in (lambda q:(q.zmin,q.zmax))(dk.intersect(cq.Solid.makeBox(.5,1,60,V(x,-17.4,-60))).BoundingBox())])
