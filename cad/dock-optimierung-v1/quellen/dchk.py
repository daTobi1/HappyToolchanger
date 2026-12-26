import cadquery as cq,sys
from sicher import magnete
V=cq.Vector; L=lambda n:cq.Shape.importBrep(n+'.brep'); bx=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
pr=bx(-60,60,-73.2,-53.2,-65.9,-45.9).cut(bx(-60,60,-66.3,-60.1,-52,-45.8))
n=sys.argv[1]; T={'A':[L('dn_uA'),L('dn_rahmen')],'B':[L('dn_uB'),L('dn_rahmen')],'C':[L('dn_eins')]}[n]
cw=L('kl_1'); O=[('Cowl',cw),('Profil',pr),('Backplate',L('backeddy')),('Hotend',L('n_hotA')),('Eddy',L('eddy2'))]
mg=[cq.Solid.makeCylinder(3,3.1,V(x,y,-37.1),V(0,0,1)) for x,y in((-19.69,-52.99),(-19.69,-20.39),(19.69,-52.99),(19.69,-20.39))]+[cq.Solid.makeCylinder(3,3.2,V(x,-60.7+(.83 if n=='C' else 0),z),V(0,1,0)) for x,z in((-18.48,26.93),(18.52,26.93),(-19.7,-27.05),(19.69,-27.05))]
for i,t in enumerate(T):
    for nm,o in O:
        x=t.intersect(o); v=x.Volume(); b=x.BoundingBox() if v>.005 else None; print(n,i,nm,round(v,2),[round(q,1) for q in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)] if b else '', 'heute %.2f'%(L('dk_p').intersect(o).Volume()+L('dkf_p').intersect(o).Volume()) if i==0 else '')
    print(n,i,'Magnete im Material',[round(t.intersect(m).Volume(),2) for m in mg])
if len(T)==2: print(n,'Unterteil/Rahmen',round(T[0].intersect(T[1]).Volume(),2),'heute',round(L('dk_p').intersect(L('dkf_p')).Volume(),2))
u=T[0]
for d in(0,.5,1,1.5,3): print(n,'Profil von oben aufsetzen, Hoehe',d,round(u.translate(V(0,0,d)).intersect(pr).Volume(),2))
