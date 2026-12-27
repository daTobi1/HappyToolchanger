import json,sys
sys.path.insert(0,'/tmp/s')
from OCP.BinTools import BinTools
from OCP.TopoDS import TopoDS_Shape,TopoDS_Iterator
import cadquery as cq
def load(p='/tmp/w/p350'):
    s=TopoDS_Shape(); BinTools.Read_s(s,p+'.bin'); M=json.load(open(p+'.json')); it=TopoDS_Iterator(s); r=[]
    for n,b in M: r.append((n,b,it.Value())); it.Next()
    return r
def faces(sh,lab):
    print('==',lab)
    for f in cq.Shape.cast(sh).Faces():
        b=f.BoundingBox(); g=f.geomType(); e=''
        if g=='CYLINDER':
            c=f._geomAdaptor().Cylinder(); a=c.Axis(); e='r=%.2f ax=(%.2f,%.2f,%.2f) d=(%.1f,%.1f,%.1f)'%(c.Radius(),a.Location().X(),a.Location().Y(),a.Location().Z(),a.Direction().X(),a.Direction().Y(),a.Direction().Z())
        elif g=='PLANE': n=f.normalAt(); e='n=(%.2f,%.2f,%.2f)'%n.toTuple()
        print(g,e,'x%.2f..%.2f y%.2f..%.2f z%.2f..%.2f'%(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax))
