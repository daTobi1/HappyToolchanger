# Hintere Platte (350er Spacer aus Fusion) fest mit dem Dock verbinden: 0,3 mm tiefer als die Mittelstellung der Langloecher
import cadquery as cq
from dock1 import gross,L,V
from OCP.BRepCheck import BRepCheck_Analyzer
sp=L('spacer_p').translate(V(0,-.05,-.3))
for n in('uA','eins'):
    s=gross(L('dn_'+n).fuse(sp)); b=s.BoundingBox(); print(n,'mit Platte',len(s.Solids()),BRepCheck_Analyzer(s.wrapped).IsValid(),round(s.Volume()),round(L('dn_'+n).Volume()+sp.Volume()),[round(v,2) for v in(b.ymin,b.ymax)]); s.exportBrep('dn_%sS.brep'%n)
    for o in('kl_1','backeddy','eddy2','n_hotA'):
        O=L(o); print('  ',o,[round(s.intersect(O.translate(V(0,d,0))).Volume(),2) for d in(0,2,5,10,15,25,40)])
