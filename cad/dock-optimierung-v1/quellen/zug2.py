# Schluesselschaft (6 mm) schraeg gegen Rahmen/Dock: darf nichts schneiden
import cadquery as cq,math
V=cq.Vector; L=lambda n:cq.Shape.importBrep('dn_%s.brep'%n)
for n in('rahmen','eins','uA'):
    s=L(n)
    for w in(12,15,20,25):
        d=V(0,math.sin(math.radians(w)),math.cos(math.radians(w)))
        o=[round(s.intersect(cq.Solid.makeCylinder(3,150,V(x,-63.2,-21.4)+d*1.0,d)).Volume(),2) for x in(-19.5,19.5)]
        print(n,w,'Grad Ueberschneidung mm3',o)
