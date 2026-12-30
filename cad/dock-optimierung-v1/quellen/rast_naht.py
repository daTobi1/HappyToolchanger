"""STEP der Docks reparieren: beim Einlesen fehlen schmale Wandflaechen (0,1 mm hoch) an der Bettfase. Aufruf: python naht.py <Dock.step> <aus.brep>"""
import cadquery as cq,sys
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepBuilderAPI import BRepBuilderAPI_Sewing
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism
from OCP.ShapeAnalysis import ShapeAnalysis_FreeBounds
G=lambda s:BRepCheck_Analyzer(s.wrapped).IsValid()
def kanten(s):
    f=ShapeAnalysis_FreeBounds(s.wrapped); r=[]
    for c in(f.GetClosedWires(),f.GetOpenWires()):
        if not c.IsNull(): r+=cq.Shape.cast(c).Edges()
    return r
def wand(u,o): return cq.Shape.cast(BRepPrimAPI_MakePrism(u.wrapped,cq.Vector(0,o.startPoint().y-u.startPoint().y,0).wrapped).Shape())
def repariert(datei):
    w=cq.importers.importStep(datei).val(); E=kanten(w); eb={}
    for e in E:
        a,b=e.startPoint(),e.endPoint()
        if abs(a.y-b.y)<1e-6: eb.setdefault(frozenset(((round(a.x,3),round(a.z,3)),(round(b.x,3),round(b.z,3)))),[]).append(e)
    F=[wand(*sorted(v,key=lambda e:e.startPoint().y)) for v in eb.values() if len(v)==2]; print('freie Kanten',len(E),'ergaenzt',len(F),'ohne Partner',sum(len(v)!=2 for v in eb.values()),'Flaeche mm2',round(sum(f.Area() for f in F),2),'y',sorted({round(v[0].startPoint().y,2) for v in eb.values()}),flush=True)
    q=BRepBuilderAPI_Sewing(1e-3); q.Add(w.wrapped); [q.Add(f.wrapped) for f in F]; q.Perform(); s=cq.Shape.cast(q.SewedShape()); print('danach frei',q.NbFreeEdges(),s.ShapeType(),flush=True)
    k=cq.Solid.makeSolid(max(s.Shells(),key=lambda x:x.Area())); print('Koerper gueltig',G(k),round(k.Volume(),1),flush=True); return k
if __name__=='__main__': repariert(sys.argv[1]).exportBrep(sys.argv[2])
