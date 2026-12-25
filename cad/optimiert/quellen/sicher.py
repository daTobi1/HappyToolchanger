# Sicherung der Magnete im Cowl: Einlegestopfen (Formschluss durch Nachbarteile) und Querstift aus 1,75er Filament
import cadquery as cq,sys
from OCP.BRepCheck import BRepCheck_Analyzer
from magnet import V,B,T,schlitz,tunnel
RP=.975  # Bohrung 1,95 mm fuer den Stift
OB,UN=V(17.47,-50.75,-21.0),V(16.2,-49.17,-31.5)   # Stiftachse: oben am Luefterrand, unten hinter dem Magneten
def achse(r,oben=0,unten=0):
    d=(UN-OB).normalized(); a=OB-d*oben; b=UN+d*unten; return cq.Solid.makeCylinder(r,(b-a).Length,a,d)
sp=lambda q,s:q if s>0 else q.mirror('YZ')
def quader(x0,x1,y0,y1,z0,z1): return cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
def cowl(k):
    for s in(1,-1):
        k=k.fuse(sp(quader(15.1,15.9,-50.7,-48.85,-29.955,-25.5),s)).cut(sp(achse(RP,2.5).intersect(quader(10,25,-60,-40,-40,-19.5)),s))
    return max(k.clean().Solids(),key=lambda q:q.Volume())
def rippen(p,xs,ys): return p
def flach(h0,h1): # Stopfen fuer die Schlitze: x Breite, y Einschub (0 = Magnetmitte), z Dicke
    p=cq.Workplane('XY').rect(6.0,2*h1).extrude(3.0).val().intersect(quader(-4,4,h0,h1,0,3)).cut(cq.Solid.makeCylinder(3.08,5,V(0,0,-1)))
    for s in(-1,1): p=p.fuse(cq.Solid.makeCylinder(.35,2.4,V(s*(3.12-.35),h1-.6,.3)))   # Klemmrippen 6,24 im 6,15er Schlitz
    return max(p.clean().Solids(),key=lambda q:q.Volume())
def rund(l): # Stopfen oben: Laenge ab Magnetrueckseite
    p=cq.Solid.makeCylinder(2.75,l,V(0,0,0)).fuse(cq.Solid.makeCylinder(2.98,l-1.75,V(0,0,1.75))).cut(cq.Solid.makeCylinder(1.25,l-1.5,V(0,0,1.5)))
    for w in(30,150,270): p=p.fuse(cq.Solid.makeCylinder(.35,l-2.6,V(2.78,0,2.2)).rotate(V(0,0,0),V(0,0,1),w))
    return max(p.clean().Solids(),key=lambda q:q.Volume())
HINTEN=flach(2.25,18.89-15.2-.07); VORN=flach(2.25,26.4-21.0-.08); OBEN=rund(51.71-44.14-.15)
STIFT=achse(.875,-.15,0)
def lage(s): # Einbaulage aller Sicherungen einer Seite
    x=19.67
    return {'hinten':sp(cq.Workplane(cq.Plane((x,-18.89,-31.53-1.5),(1,0,0),(0,0,1))).add(HINTEN).val().moved(cq.Location(V(x,-18.89,-31.53-1.5))),s),
      'vorn':sp(VORN.rotate(V(0,0,0),V(1,0,0),90).moved(cq.Location(V(x,-53.21+1.5,-26.4))),s),
      'oben':sp(OBEN.rotate(V(0,0,0),V(1,0,0),-90).moved(cq.Location(V(18.5,-51.70,26.97))),s),'stift':sp(STIFT,s)}
def magnete(s): return {'hinten':cq.Solid.makeCylinder(3,3,V(s*19.67,-18.89,-33.03)),'liegend':cq.Solid.makeCylinder(3,3,V(s*19.67,-51.49,-33.03)),'vorn':cq.Solid.makeCylinder(3,3,V(s*19.67,-54.71,-26.4),V(0,1,0)),'oben':cq.Solid.makeCylinder(3,3,V(s*18.5,-54.71,26.97),V(0,1,0))}
if __name__=='__main__':
    for t in sys.argv[1:]:
        q=cq.Shape.importBrep('mk_%s.brep'%t); k=cowl(q); k.exportBrep('ms_%s.brep'%t); print(t,round(q.Volume(),1),round(k.Volume(),1),'Schalen',len(k.Shells()),BRepCheck_Analyzer(k.wrapped).IsValid(),flush=True)
