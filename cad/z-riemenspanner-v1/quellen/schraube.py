"""Kann die Spannschraube Riemen oder Rolle erreichen? Weg bis zum Anschlag je Schraubenlaenge, mit und ohne Scheibe"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zspanner import *
g, s = gehaeuse().val(), schlitten().val(); v = lambda h: cq.Vector(0, 0, h)
r = cy(-4.5, 4.5, 2*(443.82-ZA)).val()                                   # Riemen auf der Rolle
for l in (12, 16, 20, 25):
    for n, d in (('mit Scheibe', 0), ('ohne Scheibe', -.8)):
        k = normteile(0, l)['M4'].val().translate(v(d)); lo, hi = -9, 6
        for _ in range(10):
            m = (lo+hi)/2; f = s.translate(v(m)); lo, hi = (m, hi) if f.intersect(g).Volume()+f.intersect(k).Volume() < .001 else (lo, m)
        print('M4x%d %s: Rolle bis %+.1f, dann Schraube-Riemen %.1f mm' % (l, n, lo, k.distance(r.translate(v(lo)))))
