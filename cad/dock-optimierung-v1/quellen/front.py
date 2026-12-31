"""Front (Bettfase) des Docks als Polygonstufen neu, damit der Koerper als STEP lesbar bleibt. python front.py ein.brep aus.brep aus.step"""
import cadquery as cq,sys
V=cq.Vector; YB=-70.03
g=lambda s:max(s.Solids(),key=lambda q:q.Volume())
def bx(x0,x1,y0,y1,z0,z1): return cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
def poly(w):   # Drahtzug mit hoechstens 0,02 mm Abweichung als Polygon, Punkte unter 0,05 mm Abstand weg
    P=[]
    from OCP.BRepTools import BRepTools_WireExplorer
    from OCP.TopoDS import TopoDS
    from OCP.TopAbs import TopAbs_REVERSED
    from OCP.GCPnts import GCPnts_QuasiUniformDeflection
    x=BRepTools_WireExplorer(w.wrapped)
    while x.More():
        e=cq.Edge(x.Current()); d=GCPnts_QuasiUniformDeflection(e._geomAdaptor(),.02); q=[V(d.Value(i+1)) for i in range(d.NbPoints())]
        if x.Current().Orientation()==TopAbs_REVERSED: q=q[::-1]
        P+=q; x.Next()
    R=[]
    for p in P:
        if not R or (p-R[-1]).Length>.05: R.append(p)
    while (R[0]-R[-1]).Length<=.05: R.pop()
    # gerade Zwischenpunkte weg
    K=[p for i,p in enumerate(R) if (R[i-1]-p).cross(R[(i+1)%len(R)]-p).Length/((R[i-1]-R[(i+1)%len(R)]).Length+1e-9)>1e-4]
    return cq.Wire.makePolygon(K,close=True)
def front(k):
    s=k.intersect(bx(-50,50,YB+.45,YB+.55,-60,60)); f=max([q for q in s.Faces() if abs(q.Center().y-YB-.45)<.001],key=lambda q:q.Area())
    k=k.cut(bx(-60,60,YB-1,YB+.42,-70,70)); S=[]
    for i in range(4):
        o=.1*(4-i); a=f.outerWire().offset2D(-o); w=[q for u in f.innerWires() for q in u.offset2D(o)]; assert len(a)==1 and len(w)==len(f.innerWires())
        S.append(cq.Solid.extrudeLinear(cq.Face.makeFromWires(poly(a[0]),[poly(q) for q in w]),V(0,-(.45-.1*i),0)))
    return g(k.fuse(*S))
if __name__=='__main__':
    k=cq.Shape.importBrep(sys.argv[1]); r=front(k); r.exportBrep(sys.argv[2]); cq.exporters.export(cq.Workplane(obj=r),sys.argv[3])
    v=cq.importers.importStep(sys.argv[3]).val(); B=lambda s:[round(q,3) for q in(lambda b:(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax))(s.BoundingBox())]
    print(sys.argv[1],round(k.Volume(),1),'->',r.isValid(),round(r.Volume(),1),'Flaechen',len(r.Faces()),B(k)==B(r)); print('STEP gelesen',v.ShapeType(),v.isValid(),round(v.Volume(),1),len(v.Solids()),B(v))
