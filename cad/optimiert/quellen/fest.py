# Cowl aus einem Stueck: Ringkanal fest, Frontluefter von vorn mit Rastblende, liegender Magnet von aussen mit buendigem Stopfen
import sys; from kanal import *; from ring import bruecke; from magnet import schlitz,B,T; from sicher import achse,RP,quader
sp=lambda q,s:q if s>0 else q.mirror('YZ')
RING=dict(fang=-39.2,b=10,h=(-32.5,-29.7))   # Form r3: Luft vorn und hinten ausgewogen
FA=-54.25                 # Rueckseite der Blende (Luefter beginnt bei -54.2)
MX,MY,MZ=19.67,-51.49,-31.53   # liegender Magnet
def blende(y0=-55.19):
    b=bx(-15.25,15.25,y0,FA,-20.0,14.8).cut(cq.Solid.makeCylinder(14.1,3,V(0,-56,-.5),V(0,1,0)))
    b=b.fuse(pl([(-13,-54.7),(13,-54.7),(12.5,FA),(-12.5,FA)],14.7,15.4))      # Lippe oben, greift hinter die Front
    for s in(1,-1): # Haken greifen hinter den Boden unter dem Luefter
        h=cq.Workplane('YZ',origin=(10.4,0,0)).polyline([(FA-.3,-17.25),(-48.35,-17.25),(-48.35,-16.55),(-47.9,-16.55),(-47.1,-17.3),(-47.1,-18.1),(-53.2,-18.6),(FA-.3,-19.4)]).close().extrude(3.6).val(); b=b.fuse(sp(h,s))
    return max(b.clean().Solids(),key=lambda q:q.Volume())
def pocke(r,d,x): return cq.Solid.makeCylinder(r,3.0,V(x,MY+d,MZ-1.5))
def stopfen(voll): # aussen buendig, rastet hinten in eine Rille
    p=voll.intersect(bx(MX+2.25,MX+9,MY-3.0,MY+3.0,MZ-1.5,MZ+1.5)).cut(cq.Solid.makeCylinder(3.08,5,V(MX,MY,MZ-2.5)))
    p=p.fuse(pocke(.4,2.85,23.3).intersect(bx(20,30,-60,-40,MZ-1.4,MZ+1.4))).fuse(pocke(.4,-2.65,23.3)); return max(p.clean().Solids(),key=lambda q:q.Volume())
def bau_fest(c,ring=RING):
    y0=min(f.Center().y for f in c.Faces())
    c=c.cut(bx(-15.4,15.4,-55.3,-53.9,-20.15,14.95)).cut(bx(-15.15,15.15,-54.5,-44.6,-15.6,14.95)).cut(bx(-13.4,13.4,-54.85,-53.95,14.9,15.55))
    for s in(1,-1):
        # alte Oeffnung innen schliessen, alte Stiftbohrung fuellen
        c=c.fuse(sp(bx(15.45,22.8,-54.7,-48.3,-33.2,-29.85),s)).fuse(sp(achse(RP+.02,2.5).intersect(quader(10,25,-60,-40,-32.5,-21.0)),s))
        c=c.fuse(sp(bx(15.15,16.6,-50.3,-47.7,-32.7,-29.8),s))
    voll=c
    for s in(1,-1):
        c=c.cut(sp(schlitz((MX,MY,MZ),(1,0,0),(0,0,1),7),s)).cut(sp(pocke(.5,2.9,23.3),s))
        # Fuehrungen, Boden unter dem Luefter (45 Grad, ohne Stuetzen), Quersteg
        c=c.fuse(sp(pl([(15.15,-53.6),(15.6,-54.05),(15.6,-44.6),(15.15,-44.6)],-15.7,14.96),s))
        c=c.fuse(sp(pl([(15.6,-54.1),(10.0,-48.5),(14.6,-48.5),(14.6,-45.0),(15.6,-45.0)],-17.1,-15.6),s))
        c=c.fuse(sp(bx(-.5,15.6,-55.2,-50.7,-25.5,-20.15),s))
    k,_=bruecke(**ring); k=k.intersect(bx(0,60,-100,40,-100,100)); c=c.fuse(k).fuse(k.mirror("YZ")).cut(bx(-60,60,-57,y0,-60,60)); c=c.clean(); S=c.Solids()
    return max(S,key=lambda q:q.Volume()),[round(q.Volume(),2) for q in S],voll
if __name__=='__main__':
    for t in sys.argv[1:]:
        c=cq.Shape.importBrep('kf_%s.brep'%t); k,S,voll=bau_fest(c); k.exportBrep('kh_%s.brep'%t); print(t,S,'Schalen',len(k.Shells()),BRepCheck_Analyzer(k.wrapped).IsValid(),flush=True)
        if t=='1':
            p=stopfen(voll); p.exportBrep('stopfen.brep'); b=blende(); b.exportBrep('blende.brep'); print('Stopfen',round(p.Volume(),1),p.isValid(),[round(v,2) for v in(p.BoundingBox().xmin,p.BoundingBox().xmax)],'Blende',round(b.Volume()),b.isValid(),'Schnitt Cowl/Stopfen %.3f Cowl/Blende %.3f Abstand %.3f'%(k.intersect(p).Volume(),k.intersect(b).Volume(),k.distance(b)))
            f=cq.Shape.importBrep('n_luefterA.brep'); print('Blende/Luefter %.3f'%b.intersect(f).Volume(),'Cowl/Luefter %.3f'%k.intersect(f).Volume(),'Blende/Hotend',[round(b.distance(cq.Shape.importBrep('o_hot%s.brep'%q)),2) for q in 'AB'],'Dock',round(b.distance(cq.Shape.importBrep('dkf_p.brep')),2))
