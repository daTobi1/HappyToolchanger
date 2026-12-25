# Cowl mit vorgezogenen, auf die Duese gerichteten Luftkanaelen: cowlopt.py NR AUS [key=val]
import cadquery as cq,sys
from OCP.BRepCheck import BRepCheck_Analyzer
V=cq.Vector; P=dict(xe=10.0,zr=-30.3,zf=-32.75,ya=-42.7,yb=-25.7,n=0,xb=13.3)
nr,aus=sys.argv[1:3]
for a in sys.argv[3:]: k,v=a.split('='); P[k]=float(v)
xe,zr,zf,ya,yb=[P[k] for k in('xe','zr','zf','ya','yb')]; xb=P['xb']; Y=-36.07
def ex(p,y0,y1): return cq.Workplane('XZ',origin=(0,y0,0)).polyline(p).close().extrude(-(y1-y0)).val()
def pl(p,z0,z1): return cq.Workplane('XY',origin=(0,0,z0)).polyline(p).close().extrude(z1-z0).val()
c=cq.Shape.importBrep('cm350_%s.brep'%nr)
k=(-26.6-zr)/(17.5-xe); zt=lambda x:zr+k*(x-xe)       # Kanaldach
nase=ex([(19,-33.5),(xb+.75,-33.5),(xb,zf-.25),(xb,zf+.15),(xe,zr),(xe+.15,zr+.95),(14.9,zt(14.9)+1.25),(17,-24),(19,-24)],-48.2,-22.2)
w=.9 # Seitenwaende laufen zur Duese hin zusammen
# vorn (y < -44,1) nicht weiter nach innen als bisher, damit der 3010-Luefter weiter von unten hineinpasst
plan=lambda d,x:[(24,-48.2+.9-d),(18.2-d*3.6,-48.2+.9-d),(14.7,-43.2-d),(x,ya-d),(x,yb+d),(17-d*2.3,-22.2-.9+d),(24,-22.2-.9+d)]
nase=nase.intersect(pl(plan(w,xe-3),-40,-20))
xf=xe-3
innen=ex([(17.55,-21.5),(17.5,-26.6),(xf,zt(xf)),(xf,-37),(xb-.02,-37),(xb-.02,zf+.15),(17,-32.5),(18.8,-32.1),(20,-31.65),(21.5,-30.7),(23.5,-29.15),(24.3,-28.2),(25.45,-26.65),(25.45,-21.5)],-47.6,-22.8).intersect(pl(plan(0,xf),-40,-20).fuse(ex([(17,-40),(26,-40),(26,-20),(17,-20)],-47.6,-22.8)))
def steg(p,q,t=.8):
    d=V(q[0]-p[0],q[1]-p[1],0).normalized(); m=V(-d.y,d.x,0)*(t/2); a,b=V(*p,0),V(*q,0); return pl([(x.x,x.y) for x in(a+m,b+m,b-m,a-m)],-33.2,-25.5)
st=[steg(a,b) for a,b in (([((18.6,-46.1),(xe+.9,-40.9)),((18.6,-42.0),(xe+.9,-36.9)),((18.6,-29.3),(xe+.9,-32.2))] if P['n']==1 else [((18.4,-41.9),(xe+1.2,-36.9))]) if P['n'] else [])]
dom=ex([(xe+.8,zt(xe+.8)-.1),(xb+.3,-33.2),(21,-33.2),(21,-26),(17.5,-26),(xe+.8,zt(xe+.8)+.5)],-47.6,-22.8)
for s in(1,-1):
    f=(lambda q:q) if s>0 else (lambda q:q.mirror('YZ'))
    c=c.fuse(f(nase)).cut(f(innen))
    for q in st: c=c.fuse(f(q.intersect(dom)))
c=c.clean(); S=c.Solids(); b=c.BoundingBox()
print(nr,len(S),[round(q.Volume(),1) for q in S],BRepCheck_Analyzer(c.wrapped).IsValid(),[round(x,2) for x in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
max(S,key=lambda q:q.Volume()).exportBrep(aus)
