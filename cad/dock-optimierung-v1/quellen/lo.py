import cadquery as cq,sys,collections
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder
from OCP.TopAbs import TopAbs_REVERSED
s=cq.Shape.importBrep(sys.argv[1]+'.brep'); D=collections.defaultdict(list)
for f in s.Faces():
    a=BRepAdaptor_Surface(f.wrapped)
    if a.GetType()!=GeomAbs_Cylinder: continue
    c=a.Cylinder(); l=c.Axis().Location(); d=c.Axis().Direction(); ax=max(range(3),key=lambda i:abs((d.X(),d.Y(),d.Z())[i])); b=f.BoundingBox(); p=[l.X(),l.Y(),l.Z()]; q=[round(p[i],1) for i in range(3) if i!=ax]
    innen=(f.wrapped.Orientation()==TopAbs_REVERSED)
    lo,hi=[(b.xmin,b.xmax),(b.ymin,b.ymax),(b.zmin,b.zmax)][ax]; D[('xyz'[ax],tuple(q),round(2*c.Radius(),2),innen)].append((lo,hi,f.Area()))
for k,v in sorted(D.items()):
    A=sum(x[2] for x in v); 
    if k[2]<1.2 or A<8: continue
    print('Achse %s bei %s Ø%.2f %s von %.1f bis %.1f Flaeche %.0f'%(k[0],k[1],k[2],'Loch' if k[3] else 'aussen',min(x[0] for x in v),max(x[1] for x in v),A))
