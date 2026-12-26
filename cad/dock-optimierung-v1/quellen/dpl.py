import cadquery as cq
from dbild import teile,GN,RO
for v in 'ABC':
    T=teile(v); H=[s for s,c in T if c not in(GN,RO)]
    for s,c in T:
        if c in(GN,RO):
            o=sum(s.intersect(h).Volume() for h in H); b=s.BoundingBox(); print(v,'Stopfen' if c==GN else 'Magnet ',round(s.Volume(),1),'Ueberlappung',round(o,2),'x %.1f y %.1f..%.1f z %.1f..%.1f'%((b.xmin+b.xmax)/2,b.ymin,b.ymax,b.zmin,b.zmax))
