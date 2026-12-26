# Optimierte Docks: Magnete nachtraeglich von aussen einsetzbar, Passkeil fuer die Profilnut, drei Varianten
import cadquery as cq,sys
from OCP.BRepCheck import BRepCheck_Analyzer
V=cq.Vector; L=lambda n:cq.Shape.importBrep(n+'.brep')
bx=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
cz=lambda x,y,z0,z1,d:cq.Solid.makeCylinder(d/2,z1-z0,V(x,y,z0),V(0,0,1))
cy=lambda x,z,y0,y1,d:cq.Solid.makeCylinder(d/2,y1-y0,V(x,y0,z),V(0,1,0))
def yz(P,x0,x1): return cq.Workplane('YZ',origin=(x0,0,0)).polyline(P).close().extrude(x1-x0).val()
from OCP.ShapeFix import ShapeFix_Shape
def gross(s):
    f=ShapeFix_Shape(s.clean().wrapped); f.Perform(); return max(cq.Shape.cast(f.Shape()).Solids(),key=lambda q:q.Volume())
PY=-63.2; PT=-45.9          # Profil 2020: Nutmitte y, Oberkante z
MB=[(-19.69,-52.99),(-19.69,-20.39),(19.69,-52.99),(19.69,-20.39)]; MBZ=(-37.14,-33.94)   # Magnete im Unterteil (Achse z)
WS=[(sx*24.5,y) for sx in(-1,1) for y in(-43.5,-35.0)]   # Haltewinkel: Schrauben ins Unterteil
SP=0.83   # einteiliges Dock: vordere Platte so weit nach hinten, dass 1,0 mm Spalt zum Cowl bleibt
PZ=[(-19.0,-39.25),(19.0,-39.25)]   # Passzapfen am Haltewinkel (Raute, druckt ohne Stuetze), Taschen im Unterteil
KY=1.3   # Raute in Druckrichtung (y) gestreckt: Dach und Unterseite 52 Grad steil statt genau 45, druckt sicher ohne Stuetze
def raute(x,y,r,z0,z1,lang=0): return cq.Workplane('XY',origin=(0,0,z0)).polyline([(x-r-lang,y),(x-lang,y+r*KY)]+([(x+lang,y+r*KY)] if lang else [])+[(x+r+lang,y),(x+lang,y-r*KY)]+([(x-lang,y-r*KY)] if lang else [])).close().extrude(z1-z0).val()
MFO=[(-18.48,26.93),(18.52,26.93)]; MFU=[(-19.7,-27.05),(19.69,-27.05)]; MFY=(-60.72,-57.42)   # Magnete im Rahmen (Achse y)
def keil(hinten=-60.5,quetsch=False):
    k=yz([(hinten,PT+.02),(hinten,PT-1.4),(-64.4,PT-1.4),(-65.8,PT+.02)],-30,30)
    for x in((-27,-13,11,25) if quetsch else ()): k=k.fuse(yz([(-62,PT+.02),(-62,PT-1.4),(-65.15,PT-1.4),(-66.57,PT+.02)],x,x+2))   # Quetschrippen druecken das Dock an die hintere Nutflanke
    return k.clean()
def unterteil(var,mk=True,mutter=True):
    b=L('dk_p')
    for x,y in MB: b=b.cut(cz(x,y,PT-.1,MBZ[1],6.16)).cut(cq.Solid.makeCone(3.5,3.0,.5,V(x,y,PT-.001),V(0,0,1)))   # Magnet von unten, Stopfen dahinter
    if var=='B':   # Winkelanschlag: Sockel und Leiste vor dem Profil
        f=b.intersect(bx(-34.0,34.0,-69.4,-69.3,-60,0)); q=cq.Compound.makeCompound([cq.Solid.extrudeLinear(u,V(0,-6.5,0)) for u in f.Faces() if abs(u.normalAt().y)>.99 and u.Center().y<-69.35])
        b=b.fuse(q.translate(V(0,.1,0)).intersect(bx(-40,40,-75.7,-69,-60,0))).fuse(bx(-34.0,34.0,-75.7,-73.2,PT-10,PT+.02)).fuse(bx(-34.0,34.0,-73.25,-69.6,PT,PT+2))
        b=b.cut(yz([(-73.2,PT-10.1),(-73.2,PT-9.3),(-74.0,PT-10.1)],-35,35))
    if mk:
        b=b.fuse(keil())
        for x in((-19.5,19.5) if mutter else ()): b=b.cut(cz(x,PY,PT-3,PT+1,4.3)).cut(cq.Workplane('XY',origin=(x,PY,PT-2)).polygon(6,7.3/0.866).extrude(5.4).val())   # Mutter M4 von unten: Rahmen wird auf der Werkbank verschraubt
    for x,y in WS: b=b.cut(cz(x,y,PT-2,PT+8.5,2.8))
    for i,(x,y) in enumerate(PZ): b=b.cut(raute(x,y,3.08,PT-2,PT+3.4,.25*i))   # linke Tasche genau, rechte in x 0,5 mm laenger (gleicht Schwund aus)   # Schrauben M3 fuer den Haltewinkel
    return gross(b)
def rahmen(seite=False):
    f=L('dkf_p')
    for x,z in MFO: f=f.cut(bx(x-3.075,x+3.075,MFY[0],MFY[1],z,34.5))          # oben: Schlitz von oben
    for x,z in MFU:
        if seite: f=f.cut(bx(min(x,x*1.4),max(x,x*1.4),MFY[0],MFY[1],z-3.05,z+3.05))   # einteilig: Schlitz von der Seite
        else: f=f.cut(bx(x-3.05,x+3.05,MFY[0],MFY[1],-37,z))                      # zweiteilig: Schlitz von unten, das Unterteil deckt ihn ab
    return gross(f)
def einteilig(mk=True):
    b=unterteil('A',mk,False); fr=rahmen()   # vordere Platte um SP dicker nach hinten: Spalt zum Cowl 1,0 statt 1,83 mm, Vorderseite bleibt buendig auf dem Druckbett
    u=b.fuse(fr).fuse(fr.translate(V(0,SP,0))).fuse(bx(-25.4,25.4,-70.03,-69.6+SP,PT,-33.4))
    for x,z in MFO+MFU: u=u.fuse(bx(x-3.2,x+3.2,MFY[0]-.1,MFY[0]+SP,-36.4 if z<0 else z-3.2,z+3.2 if z<0 else 33.8))   # Rest der alten Taschen vor den neuen schliessen
    for x,z in MFO: u=u.cut(bx(x-3.075,x+3.075,MFY[0]+SP,MFY[1]+SP,z,34.5)).cut(cy(x,z,MFY[0]+SP,MFY[1]+SP,6.1))   # Magnettaschen oben wandern mit nach hinten
    f0=b.intersect(bx(-34.0,34.0,-69.4,-69.3,-60,0)); q=cq.Compound.makeCompound([cq.Solid.extrudeLinear(w,V(0,-.75,0)) for w in f0.Faces() if abs(w.normalAt().y)>.99 and w.Center().y<-69.35]); u=u.fuse(q.intersect(bx(-40,40,-70.03,-69,-60,0)))
    u=u.fuse(bx(-25.4,-13.4,-69.9,-56.9+SP,-36.6,-33.4).fuse(bx(13.4,25.4,-69.9,-56.9+SP,-36.6,-33.4)))   # Fuge zwischen Rahmenfuss und Unterteil fuellen
    for sx in(-1,1):   # Ausrundung R4,4 in der Innenecke Rahmenschenkel/Unterteil: weicher Dick-duenn-Uebergang, weniger Verzug und Kerbwirkung
        u=u.fuse(bx(min(sx*25.3,sx*29.85),max(sx*25.3,sx*29.85),-70.03,-56.8+SP,-21.2,-16.5).cut(cy(sx*29.85,-16.5,-71,-55,8.8)))
    zt=fr.BoundingBox().zmax
    for sx in(-1,1):   # offene Kanaele in den Rahmenschenkeln (frueher Platz fuer Schraube und Schraubendreher) fuellen: ihre Decke hinge in Drucklage 7,7 mm frei
        xi=fr.intersect(bx(min(0,sx*30),max(0,sx*30),-69.3,-69.0,-5,5)).BoundingBox(); xi=xi.xmin if sx>0 else xi.xmax
        u=u.fuse(bx(min(xi,sx*24.3),max(xi,sx*24.3),-68.6,-58.0,-22.3,21.3))
    for sx in(-1,1):   # alte senkrechte Schraubenbohrungen (4,2 mm) in Rahmen und Unterteil schliessen: beim einteiligen Dock wird dort nichts mehr geschraubt
        for z0,z1 in((PT,-21.8),(20.8,zt)): u=u.fuse(cz(sx*19.5,-63.5,z0,z1,4.6).fuse(cz(sx*19.5,-63.5+SP,z0,z1,4.6)).fuse(bx(sx*19.5-2.3,sx*19.5+2.3,-63.5,-63.5+SP,z0,z1)))
    for x,z in MFU: u=u.cut(bx(x-3.05,x+3.05,MFY[0]+SP,MFY[1]+SP,PT-2,z)).cut(cy(x,z,MFY[0]+SP,MFY[1]+SP,6.1))   # einteilig: Schlitz von unten durch das Unterteil, das Profil deckt ihn ab
    return gross(u)
def vorn():   # D: einteilig, von vorn waagerecht in die vordere Profilnut geschraubt
    u=einteilig(False); VF=-78.2
    f0=u.intersect(bx(-40,40,-70.02,-69.95,-60,40)); q=cq.Compound.makeCompound([cq.Solid.extrudeLinear(w,V(0,VF+69.9,0)) for w in f0.Faces() if abs(w.normalAt().y)>.99 and w.Center().y<-69.98])
    u=u.fuse(q.translate(V(0,.1,0)).intersect(bx(-40,40,VF,-69,-60,40))).fuse(bx(-25.4,25.4,VF,-69.9,PT,-33.4)).fuse(bx(-25.4,25.4,VF,-73.2,PT-17,PT+.02))
    u=u.cut(yz([(-73.2,PT-17.1),(-73.2,PT-16.2),(-74.1,PT-17.1)],-26,26))
    for x in(-16,16): u=u.cut(cy(x,PT-10,VF-1,-73,4.4)).cut(cy(x,PT-10,VF-.1,VF+2.4,8.6))
    for x,z in MFU: u=u.cut(bx(x-3.05,x+3.05,MFY[0],MFY[1],PT-2,z))
    return gross(u)
def winkel():   # Haltewinkel: auf der Werkbank unter das Dock geschraubt, im Drucker waagerecht von innen in die hintere Profilnut
    w=bx(-33,33,-53.2,-48.4,PT-17,PT)
    for sx in(-1,1):
        w=w.fuse(bx(min(sx*15.5,sx*33),max(sx*15.5,sx*33),-53.2,-30.5,PT-6,PT))
        for x0 in(15.5,30): w=w.fuse(yz([(-48.5,PT-17),(-48.5,PT-5.9),(-37.4,PT-5.9)],min(sx*x0,sx*(x0+3)),max(sx*x0,sx*(x0+3))))
    w=w.clean()
    for x,y in PZ: w=w.fuse(raute(x,y,3.0,PT-.01,PT+2.6).cut(raute(x,y,3.6,PT+2.0,PT+3).cut(cq.Solid.makeCone(3.3,2.2,.62,V(x,y,PT+2.0),V(0,0,1)))).cut(yz([(y-3*KY-1,PT-.01),(y-3*KY,PT-.01),(y-3*KY+3.2,PT+3.19),(y-3*KY-1,PT+3.19)],x-4,x+4)))   # Unterkante in Drucklage 45 Grad ansteigend, sonst stuende sie waagerecht frei heraus   # Zapfen mit Einfuehrschraege
    for x in(-7.6,7.6): w=w.cut(cz(x,-50.6,PT-3,PT+1,3.4))   # Freistich unter den zwei 2,6-mm-Loechern des Duesen-Auflagehalters: Schraubenspitzen duerfen 3 mm durchstehen
    w=w.clean()
    for sx in(-1,1): w=w.cut(cy(sx*24.25,PT-10,-54,-48,4.4)).cut(bx(sx*24.25-4.6,sx*24.25+4.6,-48.4,-45.8,PT-6.1,PT-4.6))   # Linsenkopf M4 (7,6 x 2,2): Freiraum unter der Lasche
    for x,y in WS: w=w.cut(cz(x,y,PT-7,PT+1,3.4)).cut(cz(x,y,PT-6.1,PT-2.8,6.0))   # Zylinderkopf M3 versenkt (Kopf 5,5 x 3)
    return gross(w)
def rippen(k,P,n):   # kleine Quetschrippen
    for p in P: k=k.fuse(p)
    return k.clean()
def stopfen():
    r=cz(0,0,0,8.5,5.9).cut(cz(0,0,-1,10,2.5))
    for a in(0,120,240): r=r.fuse(bx(2.7,3.13,-.4,.4,1.2,7.5).rotate(V(0,0,0),V(0,0,1),a))
    def klotz(h): return bx(-2.95,2.95,0,3.2,0,h).fuse(bx(-3.12,-2.9,1.2,2.0,0,h-.6)).fuse(bx(2.9,3.12,1.2,2.0,0,h-.6)).clean()
    return {'rund':r.clean(),'oben':klotz(3.85),'unten':klotz(3.35),'lang':klotz(15.6)}
if __name__=='__main__':
    T={'uA':unterteil('A'),'rahmen':rahmen(),'eins':einteilig(),'winkel':winkel()}; T.update({'st_'+k:v for k,v in stopfen().items()})
    for n,s in T.items():
        s.exportBrep('dn_%s.brep'%n); b=s.BoundingBox(); print(n,len(s.Solids()),len(s.Shells()),BRepCheck_Analyzer(s.wrapped).IsValid(),round(s.Volume()),[round(x,2) for x in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)],flush=True)
    print('alt',round(L('dk_p').Volume()),round(L('dkf_p').Volume()))
