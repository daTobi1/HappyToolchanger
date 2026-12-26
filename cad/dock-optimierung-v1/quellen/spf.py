# Hintere Platte (350er Spacer aus Fusion) fest mit dem Dock verbinden.
# Die Auflage unter dem Fuss der Backplate liegt 0,4 mm tiefer; zwei Stellschrauben M3 von unten stellen den Druckkopf genau rechtwinklig.
import cadquery as cq
from dock1 import gross,L,V,bx,cz,cy,yz,PT,MBZ
from OCP.BRepCheck import BRepCheck_Analyzer
FUSS=-33.75; BODEN=FUSS-.4; ST=[(-18.5,-11.0),(18.5,-11.0)]
sp=L('spacer_p').translate(V(0,-.05,-.3))
for n in('uA','eins'):
    s=L('dn_'+n).fuse(sp)
    # Langloecher der Platte und Einschmelzloecher im Dock schliessen: die Platte ist fest angedruckt, dort wird nichts mehr geschraubt
    for sx in(-1,1):
        s=s.fuse(bx(sx*24.09-2.9,sx*24.09+2.9,-16.7,-4.86,-45.5,-33.95)).fuse(cy(sx*24.09,-39.45,-31.9,-16.5,5.0))
        s=s.cut(cz(sx*19.69,-20.39,PT-.1,MBZ[1],6.16)).cut(cq.Solid.makeCone(3.5,3.0,.5,V(sx*19.69,-20.39,PT-.001),V(0,0,1)))   # Magnetbohrung wieder frei
    s=s.cut(bx(-27.5,27.5,-16.6,-5.9,BODEN,FUSS+.2))
    # Druckbarkeit (Vorderseite auf dem Bett): unter zwei frei haengende Kanten der Platte 45-Grad-Keile setzen
    s=s.fuse(yz([(-16.45,-44.2),(-16.45,-41.65),(-19.0,-44.2)],-14.0,14.0))                     # unter dem mittleren Steg der Platte
    for sx in(-1,1): s=s.fuse(yz([(-5.8,-34.2),(-5.8,-31.62),(-7.3,-33.12),(-7.3,-34.2)],min(sx*14.3,sx*27.0),max(sx*14.3,sx*27.0)))   # unter der hinteren Lippe, 0,2 mm Luft zum Fuss der Backplate
    for x,y in ST: s=s.cut(cz(x,y,PT-1,FUSS+1,2.8)).cut(cz(x,y,PT-1,PT+2.5,6.2))   # Stellschraube M3x12 Zylinderkopf, Kopf versenkt
    s=gross(s); b=s.BoundingBox(); print(n,'mit Platte',len(s.Solids()),BRepCheck_Analyzer(s.wrapped).IsValid(),round(s.Volume()),[round(v,2) for v in(b.ymin,b.ymax)]); s.exportBrep('dn_%sS.brep'%n)
    for o in('kl_1','backeddy','eddy2','n_hotA'):
        O=L(o); print('  ',o,'angedockt',round(s.intersect(O).Volume(),2),'Luft nach unten <',next((dz for dz in(.05,.1,.2,.3,.4,.5,1,2) if s.intersect(O.translate(V(0,0,-dz))).Volume()>.02),None))
    bp=L('backeddy')
    for x,y in ST:
        for h in(0,.4,1.0): print('   Stellschraube',x,'%.1f mm ueber der Auflage: trifft Fuss'%h, round(bp.intersect(cz(x,y,BODEN,BODEN+h+.01,3.0)).Volume(),3))
