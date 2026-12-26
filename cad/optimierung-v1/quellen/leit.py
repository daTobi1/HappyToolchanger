# Luftfuehrung Frontluefter: Leitkeil am Hotend-Mount und einrastendes Trennblech im Cowl
import cadquery as cq
from OCP.BRepCheck import BRepCheck_Analyzer
V=cq.Vector; L=lambda n:cq.Shape.importBrep(n)
def keil(sg): # fuellt die Luecke neben dem 5 mm schmaleren Rippenpaket, 45-Grad-Rampe lenkt die Luft in die Rippen
    def st(xa,z0,z1):
        y0=-43.55; P=[(xa,y0),(xa,-27.5),(xa-1.0,-26.5),(12.0,-26.5),(10.9,-28.4),(10.9,y0+3.3),(14.2,y0)] if xa>14.2 else [(xa,y0),(xa,-27.5),(xa-1.0,-26.5),(12.0,-26.5),(10.9,-28.4),(10.9,y0+3.3)]
        return cq.Workplane('XY',origin=(0,0,z0)).polyline([(sg*x,y) for x,y in P]).close().extrude(z1-z0).val()
    return st(14.2,-12.3,6.0).fuse(st(15.2,-1.8,6.0))
def blech(t0=False,d=.9,zo=-15.58): # Einzelteil, liegt zwischen Luefter und vorhandener Rastrippe
    P=[(-13.6,-54.05),(13.6,-54.05),(15.25,-52.4),(15.25,-42.5),(12.2,-39.4),(12.2,-34),(9.3,-34),(9.3,-42.4),(7.4,-44.3),(-7.4,-44.3),(-9.3,-42.4),(-9.3,-34),(-12.2,-34),(-12.2,-39.4),(-15.25,-42.5),(-15.25,-52.4)]
    b=cq.Workplane('XY',origin=(0,0,zo-d)).polyline(P).close().extrude(d).val(); w=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
    # Stege hinter dem Luefter hoch bis unter den Kuehlkoerper
    for sg in(-1,1): b=b.fuse(w(*sorted((sg*7.6,sg*14.0)),-44.10,-43.2,zo-d,-12.75))
    if not t0: b=b.fuse(w(-2.9,2.9,-44.7,-43.75,-16.2,zo)).fuse(w(-2.9,2.9,-44.10,-43.5,-15.7,-13.4)).fuse(w(-2.9,2.9,-44.10,-41.5,-14.3,-13.4))  # Lippe lenkt den Strahl zur Heatbreak
    return b.clean()
if __name__=='__main__':
    for n,sg,t in(('A',1,1),('B',-1,0)):  # Trennblech nur fuer A (T1 bis T5), bei T0 steht das Hotend andersherum
        B=blech(n=='B'); B.exportBrep('blech%s.brep'%n); print('Blech Teile',len(B.Solids()))
        m=L('o_mount%s.brep'%n); q=m.fuse(keil(sg)).clean(); print(n,len(q.Solids()),round(q.Volume()-m.Volume()),BRepCheck_Analyzer(q.wrapped).IsValid()); q=max(q.Solids(),key=lambda s:s.Volume()); q.exportBrep('p_mount%s.brep'%n)
        for nm,p in(('Keil',keil(sg)),('Blech',B)): print('  ',nm,{f:(round(p.distance(L(f+'.brep')),2),round(p.intersect(L(f+'.brep')).Volume(),2)) for f in('o_hot'+n,'mg_%d'%t,'n_luefter'+n,'eddy2','backeddy2')})
        # Aufschieben des Cowls von vorn: Weg pruefen
        c=L('mg_%d.brep'%t); print('   Aufschieben',[(d,round(keil(sg).intersect(c.translate(V(0,-d,0))).Volume(),2)) for d in(2,5,8,12,16,20,25)])
        H=L('o_hot%s.brep'%n); print('   Blech schiebt mit Cowl auf',[(d,round(B.translate(V(0,-d,0)).intersect(H).Volume(),2)) for d in(1,3,6)])
        k=min(H.Solids(),key=lambda s:s.BoundingBox().xlen); print('   Abstand zum heissen Teil: Blech %.2f, Keil %.2f'%(B.distance(k),keil(sg).distance(k)))
