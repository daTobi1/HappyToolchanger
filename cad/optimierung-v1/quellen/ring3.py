# Ringkanal mit schraeg nach unten gerichtetem Schlitz (Dach laeuft zum Schlitz hin ab)
from kanal import *; from ring import haut
def bruecke3(yh=-47.4,b=10.,h=(-32.7,-30.1),z0=-33.5,z1=-27.7,fang=-39.2,xe=11.0,keil=5.5,bis=0.):
    A=[(0,-55.2),(15.6,-55.2),(15.6,-48.8),(15.15,-48.8),(15.15,fang),(14.2,fang),(xe,fang-3.6),(xe-.6,yh),(0,yh)]
    I=[(-1,-54.2),(14.5,-54.2),(14.5,-48.2),(15.3,-47.35),(15.3,fang-1.0),(14.5,fang-1.1),(xe+.95,fang-4.1),(xe+.4,yh-1),(-1,yh-1)]
    k=pl(A,z0,z1).cut(pl(I,z0+.8,z1-.9))
    n=cq.Workplane('YZ',origin=(-1,0,0)).polyline([(yh-1.2,h[0]+.1),(yh+.2,h[0]),(yh+.2,h[1]),(yh-1.2,h[1]+.3)]).close().extrude(b+1).val(); k=k.cut(n)
    if keil: k=k.fuse(cq.Workplane('YZ',origin=(0,0,0)).polyline([(yh-1-keil,z1-.8),(yh-.9,z1-.8),(yh-.9,h[1]+.25)]).close().extrude(xe+.6).val())
    if bis: k=k.cut(bx(-1,bis,yh-1.2,yh+.2,h[0],h[1]))
    return k,None
