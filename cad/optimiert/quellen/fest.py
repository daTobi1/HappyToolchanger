# Cowl aus einem Stueck: Ringkanal fest, Frontluefter von vorn mit zwei Klipsen, liegender Magnet von aussen
import sys; from kanal import *; from ring import bruecke; from magnet import schlitz,B,T; from sicher import achse,RP,quader
sp=lambda q,s:q if s>0 else q.mirror('YZ')
RING=dict(fang=-39.2,b=10,h=(-32.5,-29.7))   # Form r3: Luft vorn und hinten ausgewogen
XP,YP=23.48,-50.45       # Filamentstift aussen vor dem liegenden Magneten, oben vom 4010-Luefter verdeckt
def stift(r,z0=-31.3,z1=-18.9):
    if r<.9: z1=-21.05   # Stift buendig unter dem 4010-Luefter
    return cq.Solid.makeCylinder(r,z1-z0,V(XP,YP,z0))
def bau_fest(c,ring=RING):
    y0=min(f.Center().y for f in c.Faces())
    c=c.cut(bx(-15.4,15.4,-55.3,-53.9,-15.6,14.95)).cut(bx(-15.15,15.15,-54.5,-44.6,-15.6,14.95))
    for s in(1,-1):
        # alte Oeffnung innen schliessen, alte Stiftbohrung fuellen
        c=c.fuse(sp(bx(15.45,22.8,-54.7,-48.3,-33.2,-29.85),s)).fuse(sp(achse(RP+.02,2.5).intersect(quader(10,25,-60,-40,-32.5,-21.0)),s))
        c=c.fuse(sp(bx(15.15,16.6,-50.3,-47.7,-32.7,-29.8),s))
        c=c.cut(sp(schlitz((19.67,-51.49,-31.53),(1,0,0),(0,0,1),7),s)).cut(sp(stift(RP),s))
        # Boden unter dem Luefter, seitliche Fuehrungen
        c=c.fuse(sp(bx(-.5,15.6,-55.2,-45.0,-17.1,-15.6),s))
        for z0,z1 in((8.6,14.96),(-15.7,-3.6)): c=c.fuse(sp(pl([(15.15,-54.6),(15.4,-55.2),(15.6,-55.2),(15.6,-44.6),(15.15,-44.6)],z0,z1),s))
        c=c.fuse(sp(bx(-.5,15.6,-55.2,-52.7,-25.5,-15.6),s)).fuse(sp(pl([(15.6,-52.7),(15.6,-45.2),(14.2,-46.6),(14.2,-52.7)],-23.0,-15.6),s))
        # Klips: Zunge aus der Seitenwand, Nase vor der Luefterkante
        c=c.cut(sp(bx(15.0,17.0,-55.3,-45.2,-3.1,-2.5),s)).cut(sp(bx(15.0,17.0,-55.3,-45.2,7.5,8.1),s)).cut(sp(bx(16.4,17.0,-55.3,-45.2,-3.1,8.1),s))
        c=c.fuse(sp(pl([(15.8,-55.2),(15.1,-55.2),(14.45,-54.6),(14.45,-54.25),(15.8,-54.25)],-2.5,7.5),s))
    k,_=bruecke(**ring); k=k.intersect(bx(0,60,-100,40,-100,100)); c=c.fuse(k).fuse(k.mirror("YZ")).cut(bx(-60,60,-57,y0,-60,60)); c=c.clean(); S=c.Solids(); return max(S,key=lambda q:q.Volume()),[round(q.Volume(),2) for q in S]
if __name__=='__main__':
    for t in sys.argv[1:]:
        c=cq.Shape.importBrep('kf_%s.brep'%t); k,S=bau_fest(c); k.exportBrep('kh_%s.brep'%t); print(t,S,'Schalen',len(k.Shells()),BRepCheck_Analyzer(k.wrapped).IsValid(),flush=True)
