import cadquery as cq
from dock1 import L,V,bx
d=L('dn_einsS'); bp=L('backeddy')
for x in(-22,-19,-17,-14,-10,0,10,14,17,19,22):
    r=[]
    for y in(-14,-11,-9):
        c=d.intersect(bx(x-.5,x+.5,y-.5,y+.5,-50,-20)); f=bp.intersect(bx(x-.5,x+.5,y-.5,y+.5,-36,-30))
        r.append('y%d Dock %.1f..%.1f voll %.0f%% | Fuss ab %.2f'%(y,c.BoundingBox().zmin,c.BoundingBox().zmax,100*c.Volume()/max(c.BoundingBox().zlen,.01),f.BoundingBox().zmin if f.Volume()>0 else 99))
    print(x,' ; '.join(r))
