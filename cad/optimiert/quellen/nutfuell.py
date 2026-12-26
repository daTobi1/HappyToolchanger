# Hotend-Mount: Nut fuer die Cowl-Schiene an die duennere Schiene (14,28 bis 15,51) anpassen
from kanal import *
sp=lambda q,s:q if s>0 else q.mirror('YZ')
for v in 'AB':
    m=cq.Shape.importBrep('p_mount%s.brep'%v); a=m.Volume(); b0=m.BoundingBox(); w=m.intersect(bx(-30,30,-60,0,11.5,12.0)).BoundingBox()
    for x0,x1 in((w.xmin,-11.9),(11.9,w.xmax)): m=m.fuse(bx(x0,x1,w.ymin,w.ymax,12.0,14.15))
    m=max(m.clean().Solids(),key=lambda q:q.Volume()); m.exportBrep('q_mount%s.brep'%v); print(v,round(a),round(m.Volume()),BRepCheck_Analyzer(m.wrapped).IsValid(),len(m.Shells()),[round(x,2) for x in(w.xmin,w.xmax,w.ymin,w.ymax)])
    e=[cq.Edge.makeLine(V(x,-30,10),V(x,-30,19.5)).intersect(m) for x in(12.6,14,-14)]; print([[(round(q.BoundingBox().zmin,2),round(q.BoundingBox().zmax,2)) for q in c.Edges()] for c in e])
