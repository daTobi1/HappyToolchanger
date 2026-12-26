# Magnettaschen im Cowl: nachtraeglich einschiebbar, Rastnasen statt Kleber, fuer 6x3 mm Magnete
import cadquery as cq,sys
from OCP.BRepCheck import BRepCheck_Analyzer
V=cq.Vector; B=3.075; T=3.15; NECK=5.8
def huelle(s): # eingeschlossene Hohlraeume entfernen
    k=max(s.Solids(),key=lambda q:q.Volume()); o=max(k.Shells(),key=lambda q:q.BoundingBox().DiagonalLength); return cq.Solid.makeSolid(o)
def schlitz(c,rein,achse,weg,neck=NECK):
    """Tasche: c Magnetmitte, rein Richtung zur Oeffnung, achse Magnetachse, weg Abstand Mitte bis ausserhalb der Wand"""
    n=neck/2; u=[(0,-B),(.55,-B),(1.0,-n),(2.2,-B),(weg,-B),(weg,B),(2.2,B),(1.0,n),(.55,B),(0,B)]
    pl=cq.Plane(origin=c,xDir=rein,normal=achse)
    a=cq.Workplane(pl).workplane(offset=-T/2).polyline(u).close().extrude(T).val()
    return a.fuse(cq.Workplane(pl).workplane(offset=-T/2).circle(B).extrude(T).val())
def tunnel(c,weg,neck=NECK): # Magnetachse = y, Einschub von hinten (+y)
    t=cq.Solid.makeCylinder(B,weg+T/2,V(c[0],c[1]-T/2,c[2]),V(0,1,0)); y0=c[1]+T/2
    n=cq.Workplane('XY',origin=(c[0],0,c[2])).polyline([(-B-.3,y0-.0),(-B,y0),(-neck/2,y0+.35),(-B,y0+1.5),(-B-.3,y0+1.5)]).close().extrude(1.2).val().translate(V(0,0,-.6))
    for w in(90,210,330): t=t.cut(n.rotate(V(c[0],0,c[2]),V(c[0],1,c[2]),w))
    return t
def taschen(neck=NECK):
    R=[]
    for s in(-1,1):
        x=s*19.67
        R+=[('unten vorn',schlitz((x,-51.49,-31.53),(-s,0,0),(0,0,1),6,neck)),   # Oeffnung zur Cowl-Innenseite
            ('unten hinten',schlitz((x,-18.89,-31.53),(0,1,0),(0,0,1),6,neck)),  # Oeffnung hinten, Backplate deckt ab
            ('Front unten',schlitz((x,-53.21,-26.4),(0,0,1),(0,1,0),9,neck)),    # Oeffnung unter dem 4010-Luefter
            ('Front oben',tunnel((s*18.5,-53.21,26.97),11,neck))]               # Oeffnung hinten, Mounts decken ab
    return R
if __name__=='__main__':
    for t in sys.argv[2:]:
        s=cq.Shape.importBrep(sys.argv[1]%t); k=huelle(s); v0=k.Volume()
        for n,q in taschen(): k=k.cut(q)
        q=max(k.Solids(),key=lambda x:x.Volume()); q.exportBrep('mg_%s.brep'%t); print(t,round(s.Volume()),round(v0),round(q.Volume()),'Teile',[round(x.Volume(),2) for x in k.Solids()],'Schalen',len(q.Shells()),BRepCheck_Analyzer(q.wrapped).IsValid())
