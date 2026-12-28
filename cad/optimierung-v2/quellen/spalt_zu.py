# Schliesst den Spalt (0,35 bis 0,65 mm) im Kanalboden zwischen Ringkanal und Seitenkanal.
# Er war ungewollt: Die Bruecke endet bei x = 15,15, die Lippe des Seitenkanals beginnt erst bei x = 15,5 bis 15,8.
# Aufruf: python spalt_zu.py <Ordner mit Cowl_v2_T*.step> <Zielordner> [Nummern]
import sys, os, numpy as np, cadquery as cq
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../dock-optimierung-v1/quellen'))
from stl import teil, schreib
from OCP.BRepCheck import BRepCheck_Analyzer
V = cq.Vector; ein, aus = sys.argv[1:3]
for t in sys.argv[3:] or '012345':
    d = .6 if t == '0' else 1.1; s = cq.importers.importStep(f'{ein}/Cowl_v2_T{t}.step').val(); v0 = s.Volume(); b = s.BoundingBox()
    y0, y1 = -55.0, -39.2 + d
    for x in (15.0, -16.1): s = s.fuse(cq.Solid.makeBox(1.1, y1 - y0, .8, V(x, y0, -33.5)))
    s = s.clean(); S = s.Solids(); assert len(S) == 1; k = S[0]; b1 = k.BoundingBox()
    cq.exporters.export(cq.Workplane(obj=k), f'{aus}/Cowl_v2_T{t}.step')
    X, F, _, st, vol, _ = teil(k); assert 'No error' in st or 'NoError' in st, st
    X = np.c_[X[:, 0], -X[:, 2], X[:, 1]]; X -= [(X[:, 0].min() + X[:, 0].max()) / 2, (X[:, 1].min() + X[:, 1].max()) / 2, X[:, 2].min()]
    schreib(X, F, f'{aus}/Cowl_v2_T{t}.stl')
    print('T' + t, 'gueltig', BRepCheck_Analyzer(k.wrapped).IsValid(), 'Volumen %.1f -> %.1f' % (v0, k.Volume()), 'Netz', st, round(vol, 1), 'Box gleich', all(abs(getattr(b, a) - getattr(b1, a)) < .01 for a in ('xmin', 'xmax', 'ymin', 'ymax', 'zmin', 'zmax')), flush=True)
