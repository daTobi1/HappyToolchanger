# Bild: Zugang fuer den Kugelkopfschluessel schraeg von hinten oben, mit dem oberen Rahmenprofil des Druckers
import math,sys,cadquery as cq
from dbild import *
V=cq.Vector; w=15; d=V(0,math.sin(math.radians(w)),math.cos(math.radians(w)))
def szene(top):   # top: Unterkante des oberen Rahmenprofils in Dock-Koordinaten
    ob=bx(-34,34,-73.2,-53.2,top,top+20); sch=bx(-34,34,-76.2,-73.2,-66,top+20)
    K=[(cq.Solid.makeCylinder(1.5,115,V(x,-63.2,-23.4),d),RO) for x in(-19.5,19.5)]+[(cq.Solid.makeCylinder(5,30,V(x,-63.2,-23.4)+d*115,d),RO) for x in(-19.5,19.5)]
    return teile('C')+[(pr,AL),(ob,AL),(sch,(.6,.75,.9))]+K
cut=bx(-19.5,60,-90,30,-70,120)
bild('Dock_Zugang.png',[(szene(66.5),(-.75,.8,.45),'350er von hinten: Schlüssel 15° schräg durch das Fenster im Rahmen',Z),
  ([(s.intersect(cut),c) for s,c in szene(66.5)],(-1,0,0),'350er Schnitt: Scheibe vorn, oberes Rahmenprofil, Schlüssel',Z),
  ([(s.intersect(cut),c) for s,c in szene(57.9)],(-1,0,0),'250er Schnitt: oberes Rahmenprofil sitzt tiefer, passt auch',Z)],3,(3300,1300))
