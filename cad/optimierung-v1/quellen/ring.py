# Bruecke vorne: verbindet die beiden Luftkanaele unter dem 3010-Luefter
import sys; from kanal import *
def haut(P,Q,z0,z1): return pl(P,z0,z1).cut(pl(Q,z0+1,z1-1))
def bruecke(yh=-49.5,b=9.,h=(-32.5,-30.4),z0=-33.5,z1=-27.7,fang=-43.4,xe=11.0):
    A=[(0,-55.2),(15.6,-55.2),(15.6,-48.8),(15.15,-48.8),(15.15,fang),(14.2,fang),(xe,fang-3.6),(xe-.6,yh),(0,yh)]
    I=[(-1,-54.2),(14.5,-54.2),(14.5,-48.2),(15.3,-47.35),(15.3,fang-1.0),(14.5,fang-1.1),(xe+.95,fang-4.1),(xe+.4,yh-1),(-1,yh-1)]
    k=pl(A,z0,z1).cut(pl(I,z0+.8,z1-.9))
    n=cq.Workplane('YZ',origin=(-1,0,0)).polyline([(yh-1.2,h[0]+.35),(yh+.2,h[0]),(yh+.2,h[1]),(yh-1.2,h[1]+.35)]).close().extrude(b+1).val()
    k=k.cut(n); return k,pl(I,z0+.8,z1-.9)
RVAR={'r1':dict(),'r2':dict(b=6.,h=(-32.5,-29.9)),'r3':dict(fang=-39.2,b=10,h=(-32.5,-29.7))}
if __name__=='__main__':
    for n in sys.argv[1:]:
        c=cq.Shape.importBrep('kn_z5.brep'); k,I=bruecke(**RVAR[n]); r=c.intersect(bx(-60,60,-100,40,-100,100)).fuse(k); S=r.clean().Solids(); k2=max(S,key=lambda s:s.Volume()); k2.exportBrep('kn_%s.brep'%n); print(n,[round(s.Volume(),2) for s in S],BRepCheck_Analyzer(k2.wrapped).IsValid(),flush=True)
