"""Rastnasen fuer die Magnete im einteiligen Dock (Variante C), wie im Cowl: Klemmweite 5,8 mm, Taschen 6,15 mm.
Arbeitet auf den fertigen STEP-Dateien. Aufruf: python rast.py <Dock.step> <Ausgabe.brep>"""
import cadquery as cq,sys
from OCP.BRepCheck import BRepCheck_Analyzer
V=cq.Vector; B=3.075; NECK=5.8; PT=-45.9
MB=[(-19.69,-52.99),(-19.69,-20.39),(19.69,-52.99),(19.69,-20.39)]; DECKE=-33.94      # Unterteil, Achse z, Oeffnung unten
MFO=[(-18.48,26.93),(18.52,26.93)]; MFU=[(-19.7,-27.05),(19.69,-27.05)]; Y0,Y1=-59.89,-56.59   # Rahmen, Achse y
bx=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
def xz(P,y0,y1): return cq.Workplane('XZ',origin=(0,y1,0)).polyline(P).close().extrude(y1-y0).val()
def nasen(x,z,r):  # Schlitz: r=+1 Oeffnung oben, -1 unten; Hoehe ab Magnetmitte wie im Cowl
    return [xz([(x+s*(B+.3),z+r*.55),(x+s*B,z+r*.55),(x+s*NECK/2,z+r*1.0),(x+s*B,z+r*2.2),(x+s*(B+.3),z+r*2.2)],Y0-.05,Y1+.05) for s in(-1,1)]
def nasen_rund(x,y): # Bohrung: zwei Nasen links und rechts, in Drucklage in der Schichtebene
    z=DECKE-3.15; return [xz([(x+s*(B+.3),z),(x+s*B,z),(x+s*NECK/2,z-.35),(x+s*B,z-1.5),(x+s*(B+.3),z-1.5)],y-.8,y+.8) for s in(-1,1)]
from rast_naht import repariert as lade
def einbau(k):
    C=[];F=[]
    for x,z in MFO+MFU: C+=[cq.Solid.makeCylinder(B,Y1-Y0,V(x,Y0,z),V(0,1,0)),bx(x-B,x+B,Y0,Y1,z,34.5) if z>0 else bx(x-B,x+B,Y0,Y1,PT-2,z)]
    for x,z in MFO: F+=nasen(x,z,1)
    for x,z in MFU: F+=nasen(x,z,-1)
    for x,y in MB: F+=nasen_rund(x,y)
    k=k.cut(*C); print('geschnitten',flush=True); return k.fuse(*F)
def stopfen_rund(): # vorn 1,75 mm duenner, damit er an den Nasen vorbei bis zum Magneten geht; das breite Ende steht auf dem Bett
    r=cq.Solid.makeCylinder(2.95,6.75).fuse(cq.Solid.makeCylinder(2.72,8.5)).cut(cq.Solid.makeCylinder(1.25,10,V(0,0,-1)))
    for a in(0,120,240): r=r.fuse(bx(2.7,3.13,-.4,.4,1.2,6.3).rotate(V(0,0,0),V(0,0,1),a))
    return max(r.clean().Solids(),key=lambda q:q.Volume())
if __name__=='__main__':
    s=lade(sys.argv[1]); print(s.ShapeType(),round(s.Volume(),1),flush=True); k=einbau(s); T=k.Solids(); q=max(T,key=lambda q:q.Volume())
    print(sys.argv[1],'gueltig vorher',BRepCheck_Analyzer(s.wrapped).IsValid(),'nachher',BRepCheck_Analyzer(q.wrapped).IsValid(),'Volumen %.1f -> %.1f'%(s.Volume(),q.Volume()),'Koerper',[round(t.Volume(),2) for t in T],'Schalen',len(q.Shells()),flush=True)
    q.exportBrep(sys.argv[2])
