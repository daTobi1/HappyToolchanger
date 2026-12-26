# Haltewinkel und Schraubendreher am ganzen Drucker: gegen alle Teile (Huellquader), Gantry in jeder Hoehe
import json,cadquery as cq
V=cq.Vector
for sz in(350,250):
    P=json.load(open('out/parts%d.json'%sz)); R=[(g,b) for g,n,b in P if n=='Dock Rahmen']
    xs=[b[0]+25.46 for g,b in R]; oy=R[0][1][1]+70.03; oz=R[0][1][2]+36.45; PTz=oz-45.9
    print(sz,'Docks x',[round(x) for x in xs],'Profil oben z',round(PTz,1))
    W=[(x-33,oy-53.2,PTz-17,x+33,oy-30.5,PTz) for x in xs]             # Winkel
    S=[(x+s*24.25-4,oy-48.4,PTz-14,x+s*24.25+4,oy+150,PTz-6) for x in xs for s in(-1,1)]   # Schraubendreher 8 mm, 200 mm lang
    GA=('Belt','Front Idlers','Gantry','Z_Joints','MiniBFI','X Axis','XY','Fysetc','Werkzeug T0','Z Belts')
    def ov(a,b,ax): return all(a[k]<b[k+3]-.05 and b[k]<a[k+3]-.05 for k in ax)
    for nm,Q in(('Winkel',W),('Schraubendreher',S)):
        fest=set(); gan=set()
        for g,n,b in P:
            if g.startswith('Dock T') : continue
            mov=any(k in g for k in GA)
            for q in Q:
                if ov(q,b,(0,1) if mov else (0,1,2)): (gan if mov else fest).add((g[:24],n[:30]))
        print(' ',nm,'feste Teile im Weg:',sorted(fest)[:8]); print(' ',nm,'Gantry-Teile, die beim Hoch- und Runterfahren darueber laufen:',sorted(gan)[:12])
# Riemen genau: wie weit reichen sie vorn nach innen (x), im Bereich y des Winkels
import glob
for f in sorted(glob.glob('gp350_*.brep')):
    s=cq.Shape.importBrep(f); b=s.BoundingBox()
    if b.ymin<-45 and b.xlen>100:
        c=s.intersect(cq.Solid.makeBox(600,25,800,V(-150,-70,-100))); xs=sorted((q.BoundingBox().xmin,q.BoundingBox().xmax) for q in c.Solids()) if c.Volume()>0 else []
        print(f,'vorn (y -70..-45) x-Bereiche',[(round(a),round(b)) for a,b in xs])
