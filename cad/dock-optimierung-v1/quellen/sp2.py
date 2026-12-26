import cadquery as cq
V=cq.Vector
sp=cq.Shape.importBrep('spacer_p.brep').translate(V(0,0,-38.2)); sp.exportBrep('spacer_p.brep'); b=sp.BoundingBox(); print('Spacer',[round(v,2) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
for n in('kl_1','backeddy','n_hotA','eddy2','dn_winkel','dk_p','t_hw','n_spacerA','n_luefterA'):
    try:
        o=cq.Shape.importBrep(n+'.brep'); x=sp.intersect(o); ob=o.BoundingBox(); print(n,'Ueberschneidung',round(x.Volume(),2),'Abstand',round(sp.distance(o),2) if x.Volume()<.01 else '', 'bbox y %.1f..%.1f z %.1f..%.1f'%(ob.ymin,ob.ymax,ob.zmin,ob.zmax))
    except Exception as e: print(n,'fehlt',repr(e)[:40])
