# Reste der alten Stegspitzen vor den Oeffnungen entfernen
import sys; from kanal import *
def weg(k):
    for s in(1,-1):
        for y0,y1 in((-34.6,-32.6),(-44.6,-41.2)):
            b=bx(13.0,15.12,y0,y1,-33.45,-30.2); k=k.cut(b if s>0 else b.mirror('YZ'))
    return k.clean()
if __name__=='__main__':
    for t in sys.argv[1:]:
        c=cq.Shape.importBrep('kf_%s.brep'%t); k=weg(c); S=k.Solids(); q=max(S,key=lambda s:s.Volume()); q.exportBrep('ke_%s.brep'%t); print(t,round(c.Volume()-q.Volume(),3),[round(s.Volume(),2) for s in S],BRepCheck_Analyzer(q.wrapped).IsValid(),flush=True)
        if t=='1':
            for s in c.cut(q).Solids(): b=s.BoundingBox(); print('  weg',round(s.Volume(),3),[round(v,2) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
