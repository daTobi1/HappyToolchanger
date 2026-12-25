# Teststueck: drei Klemmweiten (1-3 Punkte), dazu Rundloch; Druckplatte mit den Stopfen fuer einen Cowl
import cadquery as cq
from sicher import *
from stl import *
def raus(b,n): S=teil(b); assert 'No error' in S[3]; schreib(S[0],S[1],'opt/%s.stl'%n); cq.exporters.export(cq.Workplane(obj=b),'opt/%s.step'%n); print(n,b.isValid(),round(b.Volume()),S[3])
b=quader(0,30,0,8.6,0,9.9).fuse(quader(30,39.6,0,8.6,0,11.1))
for i,n in enumerate((5.7,5.8,5.9)):
    b=b.cut(schlitz((5+i*10,2.2,4.5),(0,0,1),(0,1,0),9,n))
    for j in range(i+1): b=b.cut(cq.Solid.makeCylinder(.5,.6,V(3.6+i*10+j*1.4,8.05,8.),V(0,1,0)))
r=tunnel((0,0,0),11).rotate(V(0,0,0),V(1,0,0),90) # Oeffnung nach oben
b=b.cut(r.translate(V(34.8,4.3,.4+1.575)))
raus(max(b.clean().Solids(),key=lambda q:q.Volume()),'Magnet_Teststueck')
T=[]
for i in range(2): T+=[HINTEN.translate(V(i*9,-2.2,0)),VORN.translate(V(i*9,2.5,0)),OBEN.rotate(V(0,0,0),V(1,0,0),180).translate(V(i*9,13,OBEN.BoundingBox().zmax))]
_a=cq.Shape.importBrep('stopfen.brep')
for i,q in enumerate((_a,_a.mirror('YZ'))): q=q.rotate(V(0,0,0),V(0,1,0),180); g=q.BoundingBox(); T.append(q.translate(V(i*9-(g.xmin+g.xmax)/2,-8.5-(g.ymin+g.ymax)/2,-g.zmin)))
cq.exporters.export(cq.Workplane(obj=_a),'opt/Magnet_Sicherung_liegend.step')
b=cq.Shape.importBrep('blende.brep'); cq.exporters.export(cq.Workplane(obj=b),'opt/Luefter_Blende.step'); q=b.rotate(V(0,0,0),V(1,0,0),90); g=q.BoundingBox(); q=q.translate(V(0,-(g.ymin+g.ymax)/2,-g.zmin)); S_=teil(q); assert 'No error' in S_[3]; schreib(S_[0],S_[1],'opt/Luefter_Blende.stl'); print('Blende',[round(v,2) for v in(g.xlen,g.ylen,g.zlen)],'Auflage',round(sum(f.Area() for f in q.Faces() if abs(f.Center().z)<.01)))
# Rundstopfen steht auf dem breiten Ende
for n,p in(('Magnet_Sicherung_hinten',HINTEN),('Magnet_Sicherung_vorn',VORN),('Magnet_Sicherung_oben',OBEN)): cq.exporters.export(cq.Workplane(obj=p),'opt/%s.step'%n)
c=cq.Compound.makeCompound(T); cq.exporters.exportStl(cq.Workplane(obj=c),'opt/Magnet_Sicherungen_1_Cowl.stl',.01,.2) if hasattr(cq.exporters,'exportStl') else cq.exporters.export(cq.Workplane(obj=c),'opt/Magnet_Sicherungen_1_Cowl.stl',tolerance=.01,angularTolerance=.2)
B_=c.BoundingBox(); print([round(v,2) for v in(B_.xlen,B_.ylen,B_.zmin,B_.zmax)])
