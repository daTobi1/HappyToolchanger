import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zspanner import *
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '')
g, s, l = gehaeuse(), schlitten(), schlitten(.08)
for n, k in (('Z-Spanner_Gehaeuse', g), ('Z-Spanner_Schlitten', s), ('Z-Spanner_Schlitten_mehr_Spiel', l)):
    d = druck(k, 'Gehaeuse' in n); d.val().exportStl(O+n+'.stl', .02, .2); cq.exporters.export(d, O+n+'.step'); b = d.val().BoundingBox()
    print(n, d.val().isValid(), [round(x, 1) for x in (b.xlen, b.ylen, b.zlen)], round(d.val().Volume()/1000, 1), 'cm3')
a = cq.Assembly(name='Z-Spanner optimiert'); a.add(g, name='Z-Spanner Gehaeuse optimiert', color=cq.Color(.2, .5, .8)); a.add(s, name='Z-Spanner Schlitten optimiert', color=cq.Color(.92, .45, .15))
for n, k in normteile().items(): a.add(k, name={'M4': 'M4x20'}.get(n, n), color=cq.Color(.6, .6, .65))
a.export(O+'Z-Spanner_Zusammenbau.step')
