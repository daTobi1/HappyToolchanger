"""Dock C "aus einem Guss": Reste der frueheren Einzelteile entfernen (Rillen auf der Front, Schlitze neben dem Rahmen, Rille und Absatz am Spacer,
Umrisse der alten Langloecher). Nach rast.py ausfuehren. Aufruf: python guss.py <ein.brep> <aus.brep> [platte]"""
import cadquery as cq,sys
from OCP.BRepCheck import BRepCheck_Analyzer
V=cq.Vector; YB=-70.03
def bx(x0,x1,y0,y1,z0,z1): return cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
def dr(x0,x1,y0,y1,z0,z1): return bx(x0,x1,YB+z0,YB+z1,-y1-6.72,-y0-6.72)   # Koordinaten der Drucklage (y zur Rueckseite, z ab Bett)
G=lambda s:BRepCheck_Analyzer(s.wrapped).IsValid()
g=lambda s:max(s.Solids(),key=lambda q:q.Volume())
def guss(k,platte):
    F=[]
    for s in(-1,1): F.append(dr(*sorted((s*25.3,s*26.3)),14.3,26.83,.4,13.84))      # Schlitz zwischen Rahmen und Unterteil
    if platte:
        r=max((q for q in k.Faces() if q.geomType()=='PLANE' and q.normalAt().z<-.99),key=lambda q:q.Area()).Center().z    # Rueckseite genau treffen
        F.append(bx(-34,34,YB+51.4,YB+65.19,r,r+.05).fuse(bx(-34,34,YB+51.4,YB+53.6,r,r+.5)))   # Rille hinten zwischen Unterteil und Spacer, Spacer buendig
        for s in(-1,1):
            F.append(dr(*sorted((s*21.2,s*27)),27.5,38.85,65.0,65.19))             # Umriss der alten Langloecher oben
            for q in k.intersect(dr(*sorted((s*28.5,s*34.1)),17.1,24.55,53.3,53.5)).Solids(): # vordere Rundung des Unterteils bis oben weiterfuehren, innen bleibt alles wie es war
                f=max(q.Faces(),key=lambda f:f.Center().y); F.append(cq.Solid.extrudeLinear(f,V(0,65.19-53.5,0)))
    k=g(k.fuse(*F))
    if platte: # Bohrungen, die in die gefuellte Rueckseite reichen, wieder frei: Magnete (rast.py) und Stellschrauben (spf.py)
        for s in(-1,1): k=k.cut(cq.Solid.makeCylinder(3.075,2,V(s*19.69,-20.39,r-.1)),cq.Solid.makeCone(3.5,3.0,.5,V(s*19.69,-20.39,r-.001),V(0,0,1)),cq.Solid.makeCylinder(3.1,2,V(s*18.5,-11.0,r-.1)))
        k=g(k); print('Rueckseite z',round(r,4))
    print('gefuellt',G(k),round(k.Volume(),1),flush=True)
    C=[cq.Solid.extrudeLinear(q,V(0,YB+13.84-q.Center().y,0)) for q in k.Faces() if q.geomType()=='PLANE' and 13.9<q.Center().y-YB<14.1 and q.normalAt().y>.99]
    k=g(k.cut(*C)); print('Absaetze ueber der Rahmenflaeche',len(C),G(k),round(k.Volume(),1),flush=True)   # 0,1 bis 0,2 mm hoehere Stellen auf Rahmenhoehe
    s=k.intersect(bx(-50,50,YB+.45,YB+.55,-60,60)); f=[q for q in s.Faces() if abs(q.Center().y-YB-.45)<.001]    # Umriss knapp ueber der Bettfase
    print('Front: Flaechen',len(f),'Fenster',[len(q.innerWires()) for q in f],flush=True); f=max(f,key=lambda q:q.Area())
    k=k.cut(bx(-60,60,YB-1,YB+.42,-70,70)); S=[]      # Front mit allen alten Rillen weg und in einem Stueck neu: vier Stufen a 0,1 mm als Bettfase, nur am Umriss
    for i in range(4):
        o=.1*(4-i); a=f.outerWire().offset2D(-o); w=[q for u in f.innerWires() for q in u.offset2D(o)]; assert len(a)==1
        S.append(cq.Solid.extrudeLinear(cq.Face.makeFromWires(a[0],w),V(0,-(.45-.1*i),0)))   # jede Stufe reicht bis ins Teil, so gibt es keine Trennflaechen
    r=g(k.fuse(*S)); print('Front in einem Stueck',G(r),round(r.Volume(),1),'Schalen',len(r.Shells()),[round(q,2) for q in(r.BoundingBox().ymin,r.BoundingBox().ymax)],flush=True); return r
if __name__=='__main__': guss(cq.Shape.importBrep(sys.argv[1]),len(sys.argv)>3).exportBrep(sys.argv[2])
