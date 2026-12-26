# Cowl mit fester, geschlossener Front. Der 3010-Luefter wird von hinten gerade eingeschoben, bevor Hotend und Mount folgen.
import sys; from kanal import *; from ring import bruecke; from ring3 import bruecke3; from magnet import schlitz; from sicher import achse,RP,quader; from fest import sp,pocke,MX,MY,MZ,RING
RS=14.3                 # Unterkante der oberen Schienen (frueher 12,4), macht dem Luefter Platz
ZF=RS-15.14               # Mitte Luefter: Oberkante bleibt unter den Schienen
def bau_glatt(c,ring=RING,fenster=True,boden=True,rast=True,leiste=True):
    y0=min(f.Center().y for f in c.Faces()); zu,zo=ZF-15.12,ZF+15.12
    voll0=c
    c=c.cut(bx(-15.45,15.45,-54.19,-43,-20,RS-.02)).cut(bx(-14.0,14.0,-55.3,-54.19,-20,RS))
    for s in(1,-1):
        c=c.fuse(sp(bx(15.45,22.8,-54.7,-48.3,-33.2,-29.85),s)).fuse(sp(achse(RP+.02,2.5).intersect(quader(10,25,-60,-40,-32.5,-21.0)),s))
        c=c.fuse(sp(bx(15.15,16.6,-50.3,-47.7,-32.7,-29.8),s))
    voll=c
    for s in(1,-1):
        c=c.cut(sp(schlitz((MX,MY,MZ),(1,0,0),(0,0,1),7),s)).cut(sp(pocke(.5,2.9,23.3),s))
        # Seitenwand gerade statt eingezogen, untere Schiene entfaellt
        c=c.fuse(sp(bx(15.45,16.5,-36.6 if fenster else -48.5,-20.2,-17.5,-1.5),s)).cut(sp(bx(0,15.45,-43.5,-19,-17.95,-1.0),s)).cut(sp(bx(0,15.45,-44.6,-43,-17.95,RS-.02),s))
        if fenster: # Fensterende spitz, damit es ohne Bruecke druckbar ist
            for q in([(-41.6,-13),(-36.5,-13),(-36.5,-7.4)],[(-41.6,-2),(-36.5,-2),(-36.5,-7.6)]): c=c.fuse(sp(cq.Workplane('YZ',origin=(15.45,0,0)).polyline(q).close().extrude(1.05).val(),s))
        c=c.cut(sp(bx(0,15.45,-44.6,-19,5,RS-.02),s))
        # Fuehrungsleisten seitlich, Schienen oben bis zur Front verlaengert
        for z in(-14.5,6.0): c=c.fuse(sp(pl([(15.15,-54.3),(15.6,-54.3),(15.6,-44.0),(15.15,-44.4)],z,z+3),s))
        c=c.fuse(sp(bx(12.5,15.6,-54.3,-44.0,RS-.02,15.2),s))
        if rast: c=c.fuse(sp(pl([(15.6,-44.15),(14.95,-43.85),(14.95,-43.6),(15.6,-42.6)],-14.5,-11.5),s))
    # Front: durchgehende Platte mit Loch, Boden unter dem Luefter
    f=bx(-15.6,15.6,y0,-54.2,-33.0,15.2).cut(cq.Solid.makeCylinder(14.1,3,V(0,-56,ZF),V(0,1,0))); c=c.fuse(f)
    if boden: c=c.fuse(bx(-15.6,15.6,y0,-48.5,zu-.9,zu))
    c=c.cut(bx(-14.9,14.9,-54.2,-49.6,-27.6,zu-1))
    if leiste:
        for s in(1,-1):
            c=c.fuse(sp(bx(12.5,15.6,-48.7,-20.2,zu-.9,zu),s))      # Auflage: Luefter gleitet darauf nach vorn, bremst Luft zum Heizblock
            for z in(-14.0,7.0): c=c.fuse(sp(pl([(15.2,-49.5),(14.93,-50.8),(14.93,-53.0),(15.2,-54.25)],z,z+1.2),s))   # Quetschrippen gegen Klappern
    k,_=(bruecke3 if "yh" in ring else bruecke)(**ring); k=k.intersect(bx(0,60,-100,40,-100,100)); c=c.fuse(k).fuse(k.mirror("YZ")).cut(bx(-60,60,-57,y0,-60,60)); c=c.clean(); S=c.Solids()
    return max(S,key=lambda q:q.Volume()),[round(q.Volume(),2) for q in S],voll
if __name__=='__main__':
    n,t=sys.argv[1:3]; kw=eval('dict(%s)'%(sys.argv[3] if len(sys.argv)>3 else ''))
    c=cq.Shape.importBrep('kf_%s.brep'%t); k,S,voll=bau_glatt(c,**kw); k.exportBrep('kj_%s.brep'%n); print(n,S,'Schalen',len(k.Shells()),BRepCheck_Analyzer(k.wrapped).IsValid(),'alt',round(cq.Shape.importBrep('kh_%s.brep'%t).Volume()),flush=True)
