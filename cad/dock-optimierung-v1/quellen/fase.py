# Fase 0,4 mm an allen Bettkanten (Vorderseite liegt auf dem Bett), als vier feine Stufen von 0,1 mm: gegen Elefantenfuss
import cadquery as cq,sys
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.ShapeFix import ShapeFix_Shape
V=cq.Vector; L=lambda n:cq.Shape.importBrep('dn_%s.brep'%n)
def fase(s,d=.4,n=4):
    y0=s.BoundingBox().ymin; F=[f for f in s.Faces() if abs(f.Center().y-y0)<.02 and abs(f.normalAt().y)>.99]; C=[]
    for f in F:
        for k in range(n):
            o=d*(n-k)/n; a=f.outerWire().offset2D(-o); i=[q for w in f.innerWires() for q in w.offset2D(o)]
            kl=cq.Face.makeFromWires(a[0],i) if len(a)==1 else None
            ring=cq.Solid.extrudeLinear(f,V(0,d/n+ (.01 if k==0 else 0),0)).translate(V(0,k*d/n-(.01 if k==0 else 0),0))
            if kl: ring=ring.cut(cq.Solid.extrudeLinear(kl,V(0,d/n+.04,0)).translate(V(0,k*d/n-.02,0)))
            C.append(ring)
    r=s
    for c in C: r=r.cut(c)
    f=ShapeFix_Shape(r.clean().wrapped); f.Perform(); r=max(cq.Shape.cast(f.Shape()).Solids(),key=lambda q:q.Volume()); return r,len(F)
if __name__=='__main__':
    for n in sys.argv[1:]:
        s=L(n); r,k=fase(s); print(n,'Bettflaechen',k,'gueltig',BRepCheck_Analyzer(r.wrapped).IsValid(),'abgetragen mm3',round(s.Volume()-r.Volume(),1),flush=True); r.exportBrep('df_%s.brep'%n)
