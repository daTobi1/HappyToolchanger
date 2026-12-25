# Teststueck: drei Klemmweiten fuer den Magnetsitz
import cadquery as cq
from magnet import *
from stl import *
b=cq.Solid.makeBox(30,8.6,11.5,V(0,0,0))
for i,n in enumerate((5.7,5.8,5.9)): b=b.cut(schlitz((5+i*10,2.2,4.5),(0,0,1),(0,1,0),9,n)); b=b.cut(tunnel((5+i*10,0,0),1,n).translate(V(0,60,0)))
for i in range(3):
    for j in range(i+1): b=b.cut(cq.Solid.makeCylinder(.5,.6,V(3.6+i*10+j*1.4,8.05,9.5),V(0,1,0)))
b=max(b.Solids(),key=lambda q:q.Volume()); S=teil(b); print(b.Volume(),S[3]); schreib(S[0],S[1],'opt/Magnet_Teststueck.stl'); cq.exporters.export(cq.Workplane(obj=b),'opt/Magnet_Teststueck.step')
