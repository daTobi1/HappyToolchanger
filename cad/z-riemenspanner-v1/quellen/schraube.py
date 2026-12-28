"""Spannweg je Schraubenlaenge: Anschlag oben, Mutter ganz im Gewinde, Ueberstand ueber das Profil, Luft zum Riemen"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zspanner import *
g, s = gehaeuse().val(), schlitten().val(); v = lambda h: cq.Vector(0, 0, h)
lo, hi = 0, 9
for _ in range(10):
    m = (lo+hi)/2; lo, hi = (m, hi) if s.translate(v(m)).intersect(g).Volume() < .001 else (lo, m)
print('Anschlag oben +%.2f' % lo)
r = cy(-4.5, 4.5, 2*(443.82-ZA)).val()                                   # Riemen auf der Rolle, wandert mit
for l in (16, 20, 25, 30):
    k = normteile(0, l)['M4'].val(); sp = KOPF+l
    print('M4x%d: Mutter ganz im Gewinde ab %+.1f, fasst ab %+.1f, Ueberstand oben bei 0: %+.1f, am Anschlag %+.1f, Kopf-Riemen immer %.2f mm'
          % (l, MUT+5.8-sp, MUT+0.8+2-sp, sp-471.9, sp+lo-471.9, k.distance(r)))
