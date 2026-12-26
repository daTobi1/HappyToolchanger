import cadquery as cq
from dock1 import L,V,bx
e=L('dn_eins'); c=L('kl_1'); o=L('dn_rahmen').translate(V(0,.83,0))
print('Spalt Cowl zur vorderen Platte',round(c.distance(e.intersect(bx(-26,26,-72,-55.5,-20,40))),2),'(Platte allein',round(c.distance(o),2),')')
for n in('cm350_0','cm350_1','backeddy','t_hw','n_hotA','n_luefterA','n_spacerA'):
    t=L(n); print(n,'Ueberschneidung',round(e.intersect(t).Volume(),2))
