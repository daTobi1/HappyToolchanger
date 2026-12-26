# Bild: Zugang fuer den Kugelkopfschluessel schraeg von hinten oben, mit dem oberen Rahmenprofil des Druckers
import math,sys,cadquery as cq
from dbild import *
V=cq.Vector; PT=-45.9; GE=(.95,.75,.2)
def szene(top):   # top: Unterkante des oberen Rahmenprofils in Dock-Koordinaten
    ob=bx(-34,34,-73.2,-53.2,top,top+20); sch=bx(-34,34,-76.2,-73.2,-66,top+20)
    K=[]
    for x in(-24.25,24.25): K+=[(cq.Solid.makeCylinder(3.5,4,V(x,-48.4,PT-10),V(0,1,0)),(.3,.3,.32)),(cq.Solid.makeCylinder(1.5,90,V(x,-44.4,PT-10),V(0,1,0)),RO),(cq.Solid.makeCylinder(7,45,V(x,45.6,PT-10),V(0,1,0)),RO)]
    return teile('C')+[(pr,AL),(ob,AL),(sch,(.6,.75,.9))]+K
cut=bx(-24.25,60,-90,120,-70,120)
bild('Dock_Zugang.png',[(szene(66.5),(-.75,.8,-.35),'von hinten unten: Schraubendreher gerade von innen, unter dem Dock',Z),
  ([(s.intersect(cut),c) for s,c in szene(66.5)],(-1,0,0),'350er Schnitt: Scheibe vorn, Haltewinkel (gelb) an der Profilrückseite',Z),
  ([(s.intersect(cut),c) for s,c in szene(57.9)],(-1,0,0),'250er Schnitt: gleiche Lage, oberes Rahmenprofil sitzt tiefer',Z)],3,(3300,1300))
