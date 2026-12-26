# Hintere Platte (350er Spacer aus Fusion) fest mit dem Dock verbinden.
# Die Auflage unter dem Fuss der Backplate liegt 0,4 mm tiefer; zwei Stellschrauben M3 von unten stellen den Druckkopf genau rechtwinklig.
import cadquery as cq
from dock1 import gross,L,V,bx,cz,PT
from OCP.BRepCheck import BRepCheck_Analyzer
FUSS=-33.75; BODEN=FUSS-.4; ST=[(-18.5,-11.0),(18.5,-11.0)]
sp=L('spacer_p').translate(V(0,-.05,-.3))
for n in('uA','eins'):
    s=L('dn_'+n).fuse(sp).cut(bx(-27.5,27.5,-16.6,-5.9,BODEN,FUSS+.2))
    for x,y in ST: s=s.cut(cz(x,y,PT-1,FUSS+1,2.8)).cut(cz(x,y,PT-1,PT+2.5,6.2))   # Stellschraube M3x12 Zylinderkopf, Kopf versenkt
    s=gross(s); b=s.BoundingBox(); print(n,'mit Platte',len(s.Solids()),BRepCheck_Analyzer(s.wrapped).IsValid(),round(s.Volume()),[round(v,2) for v in(b.ymin,b.ymax)]); s.exportBrep('dn_%sS.brep'%n)
    for o in('kl_1','backeddy','eddy2','n_hotA'):
        O=L(o); print('  ',o,'angedockt',round(s.intersect(O).Volume(),2),'Luft nach unten <',next((dz for dz in(.05,.1,.2,.3,.4,.5,1,2) if s.intersect(O.translate(V(0,0,-dz))).Volume()>.02),None))
    bp=L('backeddy')
    for x,y in ST:
        for h in(0,.4,1.0): print('   Stellschraube',x,'%.1f mm ueber der Auflage: trifft Fuss'%h, round(bp.intersect(cz(x,y,BODEN,BODEN+h+.01,3.0)).Volume(),3))
