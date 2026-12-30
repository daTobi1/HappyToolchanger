"""Entwurf: Backplate mit passgenauer Auflage auf dem Fysetc-Shuttle und einschiebbaren Magneten 6x3 (statt Stellschrauben).
Koordinaten wie Druckkopf-Modell: x quer, y nach hinten, z hoch. Auflageebene: n=(0,.866,-.5) (zum Shuttle), t=(0,.5,.866) (hangaufwaerts)."""
import cadquery as cq,sys,math,os
from OCP.BRepCheck import BRepCheck_Analyzer
V=cq.Vector; N=V(0,math.sqrt(3)/2,-.5); T_=V(0,.5,math.sqrt(3)/2)
LUFT=float(os.environ.get('LUFT','.2'))      # gemessen am Drucker (30.12.2026): Luft zwischen Zapfenaufnahme und Buchse, wenn die Auflage traegt
DY,DZ=14.07,7.34-LUFT           # Shuttle -> Druckkopf
D0=5.67                          # Auflageebene heute
D=round(-(2.84-N.y*DY+.5*DZ),3)  # neue Ebene = Flaeche am Shuttle
WEB=.50; REL=.15                 # Haut vor dem Magneten, Freistellung zum Shuttle-Magneten
TM=.5*(-17.52+DY)+T_.z*(-24.67+7.14)  # Magnetmitte auf der Schraege
XM=17.51; OBEN=-13.0; UNTEN=-23.45
B=3.075; TT=3.15; NECK=float(os.environ.get('NECK','5.8'))   # Klemmweite der Magnettasche, siehe Magnet_Teststueck
val=lambda x,d,t:V(x,0,0)+N*d+T_*t
def quader(x0,x1,d0,d1,t0,t1): # Quader im schraegen System
    p=cq.Plane(origin=val(x0,d0,t0),xDir=(1,0,0),normal=T_)   # yDir = T x X
    s=cq.Workplane(p).polyline([(0,0),(x1-x0,0),(x1-x0,1),(0,1)]).close().extrude(t1-t0).val()
    sg=1 if (p.yDir.dot(N)>0) else -1
    return cq.Workplane(p).polyline([(0,0),(x1-x0,0),(x1-x0,sg*(d1-d0)),(0,sg*(d1-d0))]).close().extrude(t1-t0).val()
def kasten(x0,x1,y0,y1,z0,z1): return cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
sp=lambda q,s:q if s>0 else q.mirror('YZ',(0.01,0,0))
DM1=D-REL-WEB; DM0=DM1-TT       # Magnettasche von DM0 bis DM1
def tasche():
    n=NECK/2; u=[(0,-B),(.55,-B),(1.0,-n),(2.2,-B),(14,-B),(14,B),(2.2,B),(1.0,n),(.55,B),(0,B)]
    pl=cq.Plane(origin=val(XM,DM0,TM),xDir=T_,normal=N)
    return cq.Workplane(pl).polyline(u).close().extrude(TT).val().fuse(cq.Workplane(pl).circle(B).extrude(TT).val())
def seite(k,s):
    # 1. alte Bohrung, Senkung und Kegel fuellen
    f=cq.Solid.makeCylinder(3.4,D-.05+.6,val(XM-.1,-.6,-16.68),N)            # Senkung und Kegel, endet unter der Auflageflaeche
    f=f.fuse(cq.Solid.makeCylinder(1.6,4.6,val(XM-.1,-4.2,-16.68),N)) 
    f=f.fuse(kasten(XM-.1-3.4,XM-.1+3.4,-8.6,-7.4,-18.2,-12.6))
    # vorn nicht ueber die bestehende Form hinaus: Fuellung nur hinter der Schraege bzw. innerhalb der Platte
    # 2. Auflage bis zur Shuttle-Flaeche, breiter, oben 0,5 mm hoeher
    a=quader(12.37,22.36,2.0,D,UNTEN,OBEN)
    a=a.cut(kasten(0,30,-1.5,20,-30,0))                                    # nach hinten hoechstens wie noetig (Schraubenkoepfe am Shuttle)
    k=k.fuse(sp(f.intersect(HUELLE),s)).fuse(sp(a,s))
    if D<D0+.02: k=k.cut(sp(quader(12.2,22.6,D,D+1.5,-24.0,OBEN+.6),s))        # heutige Auflage steht weiter vor: abtragen
    k=k.cut(sp(tasche(),s)).cut(sp(cq.Solid.makeCylinder(3.5,REL+1,val(XM,D-REL,TM),N),s))
    return k
YM,Z0,HAUT=-5.45,14.7,.4      # mittlerer Magnet: Achse z, Unterkante Gehaeuse, Haut zum Shuttle-Magneten
def mitte(k): # Original: Tasche 6,0 mm nach unten offen, Magnet mit Senkloch angeschraubt. Neu: Magnet ohne Loch von hinten einschieben, Haut haelt ihn gegen den Zug nach unten
    f=cq.Solid.makeCylinder(3.42,3.6,V(0,YM,Z0)).fuse(kasten(-3.0,3.0,YM,-1.65,Z0,17.9))
    f=f.fuse(cq.Solid.makeCylinder(1.2,9.0,V(0,YM,17.6)))   # altes Schraubloch darueber fuellen, sonst bleibt ein eingeschlossener Hohlraum
    n=NECK/2; u=[(-B,0),(-B,.55),(-n,1.0),(-B,2.2),(-B,6),(B,6),(B,2.2),(n,1.0),(B,.55),(B,0)]
    c=cq.Workplane('XY',origin=(0,YM,Z0+HAUT)).polyline(u).close().extrude(TT).val().fuse(cq.Solid.makeCylinder(B,TT,V(0,YM,Z0+HAUT)))
    return k.fuse(f).cut(c)
HUELLE=None
def stopfen(): # Einschub entlang T; lokal wie sicher.py/flach
    pl=cq.Plane(origin=val(XM,DM0+.075,TM),xDir=T_,normal=N); h0,h1=2.25,OBEN-TM-.05
    p=cq.Workplane(pl).polyline([(h0,-3),(h1,-3),(h1,3),(h0,3)]).close().extrude(3.0).val()
    p=p.cut(cq.Workplane(pl).circle(3.08).extrude(4).val())
    for q in(-1,1): p=p.fuse(cq.Workplane(pl).workplane(offset=.3).center(h1-.6,q*(3.12-.35)).circle(.35).extrude(2.4).val())
    return max(p.clean().Solids(),key=lambda q:q.Volume())
def magnet(): return cq.Solid.makeCylinder(3,3,val(XM,DM1-3,TM),N)
if __name__=='__main__':
    src,out=sys.argv[1:3]
    k=cq.importers.importStep(src).val().Solids()[0]; v0=k.Volume()
    # Huelle fuer die Fuellung: hinter der Frontschraege (d>-3,92 in Richtung (0,-.5,.866)) und vor der neuen Auflage
    HUELLE=cq.Workplane('YZ').polyline([(-7.5,-8.9),(-10.55,-10.6),(-13.5,-12.3),(-13.5,-24),(-6,-24),(-1.5,-14)]).close().extrude(30).val()
    print('D',D,'TM',round(TM,3),'Tasche d',round(DM0,2),round(DM1,2),'Stopfenlaenge',round(OBEN-TM-.05-2.25,2))
    for s in(1,-1): k=seite(k,s)
    k=mitte(k); k=max(k.Solids(),key=lambda q:q.Volume())
    print('Volumen',round(v0),round(k.Volume()),'Koerper',len(k.Solids()),'Schalen',len(k.Shells()),'gueltig',BRepCheck_Analyzer(k.wrapped).IsValid())
    k.exportBrep(out+'.brep'); cq.exporters.export(cq.Workplane(obj=k),out+'.step'); stopfen().exportBrep(out+'_stopfen.brep')
