"""Schraege des mittleren Fensters im Dock ab Z0 (Drucklage) senkrecht, damit Wand und Decke der inneren Magnettaschen geschlossen sind.
Nach front.py. python fenster.py ein.step aus.brep aus.step"""
import cadquery as cq,sys
V=cq.Vector; YB=-70.03; Z0=11.0      # Hoehe, ab der gefuellt wird
g=lambda s:max(s.Solids(),key=lambda q:q.Volume())
def dr(x0,x1,y0,y1,z0,z1): return cq.Solid.makeBox(x1-x0,z1-z0,y1-y0,V(x0-1.5,YB+z0,-y1-6.72))    # Quader in Drucklage
def mass(k,x0,x1,y0,y1,z0,z1,achse,ende):   # Grenze des freien Raums in einem Pruefquader
    m=max(dr(x0,x1,y0,y1,z0,z1).cut(k).Solids(),key=lambda q:q.Volume()).BoundingBox()
    return {'x':(m.xmin+1.5,m.xmax+1.5),'y':(-m.zmax-6.72,-m.zmin-6.72),'z':(m.ymin-YB,m.ymax-YB)}[achse][ende]
def fenster(k):
    ZT=max((q for q in k.Faces() if q.geomType()=='PLANE' and q.normalAt().y>.99 and 13.5<q.Center().y-YB<14),key=lambda q:q.Area()).Center().y-YB   # Oberkante Rahmen
    YU=mass(k,9,12,10,20,Z0,Z0+.2,'y',1); YR=mass(k,-12.8,-12.2,24.5,29,Z0,Z0+.2,'y',1)        # Oberkante grosses Fenster, hintere Kante des mittleren
    r=dr(-40,40,YU,YR,Z0,Z0+.01).cut(k); c=[q for q in r.Solids() if abs(q.Center().x)<.5 and q.Volume()>.5]; assert len(c)==1,len(c)
    f=min(c[0].Faces(),key=lambda q:q.Center().y); w=cq.Solid.extrudeLinear(f.outerWire(),[],V(0,ZT-Z0+1,0))
    a=mass(k,-18,-12,23.5,23.6,11.7,11.8,'x',1); b=mass(k,15,21,23.5,23.6,11.7,11.8,'x',0); zc=mass(k,-18.5,-18,19.5,19.6,12.3,13.7,'z',1)   # Innenwaende und Decke der Taschen
    print('Rahmen %.4f, y %.3f..%.3f, Innenwand %.3f und %.3f, Decke %.4f'%(ZT,YU,YR,a,b,zc),flush=True)
    n=dr(a,b,YU,YR,Z0,ZT).cut(w).fuse(dr(a-5.9,a,17.3,YR,zc,ZT),dr(b,b+5.9,17.3,YR,zc,ZT))
    ziel=k.Volume()+153     # Zuwachs, beide Docks gleich
    for tol in(None,1e-4,5e-4,1e-3):       # OCC verliert bei deckungsgleichen Flaechen manchmal den Hauptkoerper, deshalb am Volumen pruefen
        r=k
        for q in n.Solids(): r=g(r.fuse(q,tol=tol) if tol else r.fuse(q))
        c=r.clean(); print('Toleranz',tol,round(r.Volume(),1),round(c.Volume(),1),'Soll',round(ziel,1),flush=True)
        for x in(c,r):
            if x.isValid() and abs(x.Volume()-ziel)<1: return x,w
    raise SystemExit('Vereinigung fehlgeschlagen')
if __name__=='__main__':
    k=g(cq.importers.importStep(sys.argv[1]).val()); r,w=fenster(k); r.exportBrep(sys.argv[2]); cq.exporters.export(cq.Workplane(obj=r),sys.argv[3])
    v=cq.importers.importStep(sys.argv[3]).val(); B=lambda s:[round(q,3) for q in(lambda b:(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax))(s.BoundingBox())]
    print(round(k.Volume(),1),'->',r.isValid(),round(r.Volume(),1),'Schalen',len(r.Shells()),B(k)==B(r),'STEP',v.ShapeType(),v.isValid(),round(v.Volume(),1),len(v.Solids()))
    d=r.cut(k); d.exportBrep(sys.argv[2]+'.neu')
    for q in d.Solids():
        b=q.BoundingBox()
        if q.Volume()>.05: print('neu',round(q.Volume(),2),'Drucklage x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f'%(b.xmin+1.5,b.xmax+1.5,-b.zmax-6.72,-b.zmin-6.72,b.ymin-YB,b.ymax-YB))
    print('weg',round(k.cut(r).Volume(),3))
