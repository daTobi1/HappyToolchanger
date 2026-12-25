from fest import *
k=cq.Shape.importBrep('kh_1.brep'); b=cq.Shape.importBrep('blende.brep'); f=cq.Shape.importBrep('n_luefterA.brep')
b=b.cut(bx(-15,15,-49.5,-40,-17.26,-16)) # Hakenspitzen federn weg
for a in(1,2,4,7,10,14,18):
    r=b.rotate(V(0,-54.45,15.0),V(1,-54.45,15.0),-a); 
    if r.BoundingBox().ymin>-55.3: r=b.rotate(V(0,-54.45,15.0),V(1,-54.45,15.0),a)
    m=min(((round(r.translate(V(0,0,dz)).intersect(k).Volume()+r.translate(V(0,0,dz)).intersect(f).Volume(),3),dz) for dz in(0,-.2,-.35)),key=lambda q:q[0]); print('Kippwinkel',a,'Ueberschneidung',m)
s=cq.Shape.importBrep('stopfen.brep'); print('Stopfenweg',[round(s.translate(V(d,0,0)).intersect(k).Volume(),3) for d in(0,.3,.6,1,2,3,4)])
k.fuse(bx(-15.42,15.42,-55.19,-54.25,-20.1,14.9).cut(cq.Solid.makeCylinder(14.1,3,V(0,-56,-.5),V(0,1,0)))).exportBrep('kh_mitblende.brep')
