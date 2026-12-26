import cadquery as cq,math
from dock1 import *
w=L('dn_winkel'); O=[('Cowl',L('kl_1')),('Backplate',L('backeddy')),('Hotend',L('n_hotA')),('Eddy',L('eddy2')),('Unterteil A',L('dn_uA')),('einteilig',L('dn_eins')),('Rahmen',L('dn_rahmen'))]
pr=cq.Workplane("YZ").rect(20,20).extrude(80).val()
for a in range(4): pr=pr.cut(cq.Workplane("YZ").rect(6.2,6).extrude(80).translate((0,0,8)).union(cq.Workplane("YZ").rect(11,2.2).extrude(80).translate((0,0,6.4))).rotate((0,0,0),(1,0,0),90*a).val())
pr=pr.translate(V(-40,PY,PT-10)); O.append(('Profil',pr))
for n,o in O: print('Winkel gegen',n,round(w.intersect(o).Volume(),3))
old=L('dk_p')
for x,y in WS:
    c=cz(x,y,PT+.01,PT+8.5,2.8); r=cz(x,y,PT+.01,PT+9.5,5.2); print('M3-Loch',x,y,'im Material %.0f%%'%(100*old.intersect(c).Volume()/c.Volume()),'Wand rundum (5,2 mm, 1 mm tiefer) %.0f%%'%(100*old.intersect(r).Volume()/r.Volume()))
for n in('dn_uA','dn_eins'):
    s=L(n); print(n,'Profil',round(s.intersect(pr).Volume(),3),'Mutter-Tasche Restwand ueber Mutter mm:', round(-21.9-(PT+3.4),1))
# Schraubendreher: waagerecht von innen, 8 mm dick, 200 mm lang, auf die M4 in der Leiste
for sx in(-1,1):
    d=cq.Solid.makeCylinder(4,200,V(sx*24.25,-48.3,PT-10),V(0,1,0)); print('Schraubendreher',sx,[(n,round(d.intersect(o).Volume(),2)) for n,o in O[:6]],'Winkel selbst',round(d.intersect(w).Volume(),2))
