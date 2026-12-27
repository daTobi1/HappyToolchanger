"""Pruefung im Zusammenbau: Koerper, Ueberschneidungen ueber den Spannweg, Umgebung, Kippspiel"""
import sys, math; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from zspanner import *; from c import load
R = load(); S = lambda i: cq.Shape.cast(R[i][2])
g, s = gehaeuse().val(), schlitten().val(); N = normteile()
for n, k in (('Gehaeuse', g), ('Schlitten', s)): print(n, k.isValid(), len(k.Solids()), round(k.Volume()/1000, 2), 'cm3')
V = lambda a, b: round(a.intersect(b).Volume(), 3)
rolle = [S(216), S(217)]; mv = lambda k, h: k.translate(cq.Vector(0, 0, h))
for h in (-6, -AB, 0, AUF):
    sh = mv(s, h); n = {k: w.val() for k, w in normteile(h).items()}
    print('Hub', h, 'Schl/Geh', V(sh, g), 'Schl/Rolle', [V(sh, mv(r, h).translate(cq.Vector(0, .4, 0))) for r in rolle], 'Geh/Rolle', [V(g, mv(r, h).translate(cq.Vector(0, .4, 0))) for r in rolle], 'Schraube/Rolle', [V(n['M4'], mv(r, h).translate(cq.Vector(0, .4, 0))) for r in rolle],
          'Schraube/Schl', V(n['M4'], sh), 'Schraube/Geh', V(n['M4'], g), 'Mutter/Schl', V(n['Stoppmutter_M4'], sh), 'Riemen/Geh', V(S(272), g), 'Riemen/Schl', V(mv(S(272), h), sh), 'Abstand Spitze-Flansch', round(n['M4'].distance(mv(rolle[0], h)), 2))
print('Normteile/Gehaeuse', {k: V(w.val(), g) for k, w in N.items()})
print('Hubreserve oben', V(mv(s, AUF+.25), g), V(mv(s, AUF+.5), g))
bb = lambda k: (lambda b: (b.xmin, b.ymin, b.zmin, b.xmax, b.ymax, b.zmax))(k.BoundingBox())
alt = set((216, 217, 218, 219, 220, 221, 222, 506, 507, 508, 509, 510))
for nm, k in (('Gehaeuse', g), ('Schlitten', s), ('M5', N['M5x16'].val())):
    B = bb(k)
    for i, (n, b, _) in enumerate(R):
        if i in alt or not all(b[j] < B[j+3]+1 and b[j+3] > B[j]-1 for j in range(3)): continue
        v = V(k, S(i)); print(' ', nm, 'mit', i, n[-40:], v)
hoch = sorted(((b[5], n[-40:]) for i, (n, b, _) in enumerate(R) if i not in alt and b[0] < -87 and b[3] > -108 and b[1] < YA+20 and b[4] > YA-20 and b[5] < 428), reverse=True)[:3]; print('hoechste Teile unter dem Halter', hoch)
# Kippen um x: groesster Winkel ohne Durchdringung
for sp in (0, .08):  # Startwert ohne Drehung muss frei sein
    k = schlitten(sp).val(); lo, hi = 0, 3
    for _ in range(9):
        a = (lo+hi)/2; best = min(k.rotate(cq.Vector(XA, YA, ZA), cq.Vector(XA+1, YA, ZA), a).translate(cq.Vector(0, d, 0)).intersect(g).Volume() for d in (-.2, -.1, 0, .1, .2))
        lo, hi = (a, hi) if best < .01 else (lo, a)
    print('Schlitten -%.2f je Seite: Kippwinkel bis %.2f Grad' % (sp, lo))
