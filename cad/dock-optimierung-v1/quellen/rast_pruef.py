# Einschub und Sitz: Magnet 6x3 und Stopfen gegen das Dock
import cadquery as cq,sys
from rast import *
k=cq.Shape.importBrep(sys.argv[1]); v=lambda a:round(sum(s.Volume() for s in a.Solids()),3)
ym=(Y0+Y1)/2-1.5; S=lambda n:cq.importers.importStep('Magnet_Stopfen_%s.step'%n).val(); ob,la=S('oben'),S('lang'); ru=stopfen_rund()
def zeig(n,s): print(n,'Ueberschneidung mm3',v(k.intersect(s)),flush=True)
E_=[]
for i,(x,z) in enumerate(MFO+MFU):
    r=1 if z>0 else -1; n='Rahmen %s %d'%('oben' if r>0 else 'unten',i%2); m=lambda d,R=3:cq.Solid.makeCylinder(R,3,V(x,ym,z+r*d),V(0,1,0))
    zeig(n+' Magnet eingerastet',m(0))
    if i%2==0:
        for d in(1.5,3,5): zeig(n+' Magnet %.1f mm weiter aussen'%d,m(d))
    s=(ob if r>0 else la); b=s.BoundingBox(); s=s.translate(V(x,Y0+.05-b.ymin,(z+3) if r>0 else z-3-b.zmax)); zeig(n+' Stopfen',s); E_.append(('%s Stopfen am Ende bei z %.2f'%(n,s.BoundingBox().zmax if r>0 else s.BoundingBox().zmin)))
for i,(x,y) in enumerate(MB):
    n='Unterteil %d'%i; zeig(n+' Magnet eingerastet',cq.Solid.makeCylinder(3,3,V(x,y,DECKE-3)))
    if i==0:
        for d in(.5,1,3): zeig(n+' Magnet %.1f mm weiter aussen'%d,cq.Solid.makeCylinder(3,3,V(x,y,DECKE-3-d)))
    zeig(n+' Stopfen',ru.translate(V(x,y,PT+.1)))
print(*E_,sep='\n')
