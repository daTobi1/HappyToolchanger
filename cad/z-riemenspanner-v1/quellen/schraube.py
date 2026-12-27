"""Kann die Spannschraube Riemen oder Rolle erreichen? Abstand der Spitze ueber den Weg bis zum Anschlag"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zspanner import *
g, s = gehaeuse().val(), schlitten().val(); v = lambda h: cq.Vector(0, 0, h)
lo, hi = 0, 8
for _ in range(9):
    m = (lo+hi)/2; lo, hi = (m, hi) if s.translate(v(m)).intersect(g).Volume() < .001 else (lo, m)
r = cy(-4.5, 4.5, 2*(443.82-ZA)).val(); k = normteile()['M4x20'].val()   # Riemen auf der Rolle
print('Anschlag bei +%.2f' % lo)
for n, d in (('mit Scheibe', 0), ('ohne Scheibe', -.8)):
    print(n, [(round(h, 2), round(k.translate(v(d)).distance(r.translate(v(h))), 2)) for h in (-AB, 0, AUF, lo)])
