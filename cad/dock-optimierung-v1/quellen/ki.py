import cadquery as cq
from dock1 import L,V,bx
d=L('dn_einsS'); T={n:L(n) for n in('kl_1','backeddy','eddy2','n_hotA','t_hw')}
for dy in(2,5,10,25):
    for n in('kl_1','backeddy'):
        x=d.intersect(T[n].translate(V(0,dy,0)))
        if x.Volume()>.01: b=x.BoundingBox(); print('Weg',dy,n,round(x.Volume(),1),[round(v,2) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
# Auflage: Abstaende Werkzeug zu Dock nach unten (z) an mehreren y-Streifen
for n in('kl_1','backeddy'):
    for y0 in range(-56,-4,6):
        t=T[n].intersect(bx(-40,40,y0,y0+6,-60,60)); 
        if t.Volume()<1: continue
        g=None
        for dz in(.05,.1,.2,.3,.5,1,2,4):
            if d.intersect(t.translate(V(0,0,-dz))).Volume()>.02: g=dz; break
        print(n,'Streifen y %d..%d: Unterkante z %.2f, Luft nach unten < %s mm'%(y0,y0+6,t.BoundingBox().zmin,g))
