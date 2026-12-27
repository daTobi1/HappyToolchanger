"""Eckabdeckung: Huellquader der am Gesamtmodell gemessenen Ueberschneidung mit Fassung 1, beide Seiten"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zspanner import *
g, s = gehaeuse().val(), schlitten().val()
for a in (-1, 1):
    k = q(XF, XA+2.1, *sorted((a*15.2, a*24.0)), ZA+1.9, ZA+14.9).val()
    print('Seite', a, 'Gehaeuse', round(k.intersect(g).Volume(), 3), 'Abstand', round(k.distance(g), 2),
          'Schlitten', [(h, round(k.distance(s.translate(cq.Vector(0, 0, h))), 2)) for h in (-AB, 0, AUF)])
p = normteile(AUF)['Stift_5x28'].val()
for d in (1.0, 2.0): print('Stift bei +3, seitlich', d, 'mm verschoben, trifft Wange mit', round(p.translate(cq.Vector(0, d, 0)).intersect(g).Volume(), 2), 'mm3')
