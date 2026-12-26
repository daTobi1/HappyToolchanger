import cadquery as cq
from dock1 import L,V,bx
f=L('dn_rahmen'); e=L('dn_eins')
for n in('kl_1','cm350_1'):
    try: c=L(n)
    except Exception as ex: print(n,'fehlt'); continue
    b=c.BoundingBox(); fb=f.BoundingBox(); print(n,'Cowl vorn y %.2f, Rahmen hinten y %.2f, Abstand kleinster %.2f'%(b.ymin,fb.ymax,c.distance(f)))
    for z0,z1,t in((20,34,'oben bei den Magneten'),(-10,10,'Mitte'),(-33,-21,'unten bei den Magneten')):
        cc=c.intersect(bx(-30,30,-60,-40,z0,z1)); ff=f.intersect(bx(-30,30,-72,-50,z0,z1))
        if cc.Volume()>0 and ff.Volume()>0: print('   ',t,'Cowl vorn %.2f Rahmen %.2f Spalt %.2f'%(cc.BoundingBox().ymin,ff.BoundingBox().ymax,cc.distance(ff)))
