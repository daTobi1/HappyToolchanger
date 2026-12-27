"""Z-Riemenspanner mit gefuehrtem Schlitten, Spannschraube von oben.
Koordinaten wie im Voron350-Modell, Ecke vorne links. Alle vier Ecken nutzen dieselben Teile (rechts um 180 Grad gedreht)."""
import cadquery as cq
XF, XA, YA, ZA = -108.0, -101.2, -43.95, 437.08   # Profilflaeche, Rollenachse
XV = -87.0                                        # Vorderseite Gehaeuse
AUF, AB = 2.5, 4.0                                # Spannweg ab heutiger Rollenposition
ZU = 429.5                                        # Unterkante, 1,4 mm hoeher als der alte Block
XN = XA+2.6                                       # Aussparung Eckabdeckung (Corner Cable Hide): x < XN
BODEN = 448.7                                     # geschlossener Boden (1,8 mm) zwischen Schraube und Rolle
SP = 0.12                                         # Fuehrungsspiel je Seite


def q(x0, x1, v0, v1, z0, z1):
    return cq.Workplane("XY").box(x1-x0, v1-v0, z1-z0, centered=False).translate((x0, YA+v0, z0))


def prof(pts, x0, x1):
    """Umriss in (v, z), extrudiert von x0 nach x1"""
    return cq.Workplane("YZ", origin=(x0, YA, 0)).polyline(pts).close().extrude(x1-x0)


def kontur(b, h, zu, zs, zo):
    """Fluegel +-b von zu bis zs, 45-Grad-Schulter, Hals +-h bis zo"""
    s = b-h
    return [(-b, zu), (b, zu), (b, zs), (h, zs+s), (h, zo), (-h, zo), (-h, zs+s), (-b, zs)]


def cx(x0, x1, v, z, d):
    return cq.Workplane("YZ", origin=(x0, YA+v, z)).circle(d/2).extrude(x1-x0)


def cz(z0, z1, d):
    return cq.Workplane("XY", origin=(XA, YA, z0)).circle(d/2).extrude(z1-z0)


def cy(v0, v1, d):
    return cq.Workplane("XZ", origin=(XA, YA+v1, ZA)).circle(d/2).extrude(v1-v0)


def grundriss(pts, z0, z1):
    """Umriss in (x, |v|), nach beiden Seiten gespiegelt, extrudiert von z0 nach z1"""
    p = [(x, YA+v) for x, v in pts]+[(x, YA-v) for x, v in reversed(pts)]
    return cq.Workplane("XY", origin=(0, 0, z0)).polyline(p).close().extrude(z1-z0)


def schlitten(sp=0.0):
    b, h = 15.0-sp, 9.0-sp
    s = prof(kontur(b, h, ZU, 446.0, 460.2), -107.7, -91.2).edges(">X").chamfer(0.4)
    # hinten 0,3 mm Luft zur Eckabdeckung, dann 45-Grad-Schraege gegen die hinteren Leisten
    s = s.intersect(grundriss([(-91, b), (XN, b), (XN, b-0.3), (-104.1, b-0.3), (-107.6, b-3.8), (-108, b-3.8)], 420, 470))
    s = s.cut(q(-120, -80, -7.9, 7.9, 420, 446.9))                       # Rollentasche
    for a in (-1, 1):
        s = s.union(cy(min(a*7.5, a*8.2), max(a*7.5, a*8.2), 7.4))       # Anlaufbund, 15 mm Weite wie bisher
    s = s.cut(cy(-20, 20, 5.05))                                         # Achse 5 mm
    s = s.cut(q(XA-4.1, -80, -3.6, 3.6, 452.6, 457.8))                   # Tasche Stoppmutter, von vorne
    return s.cut(cz(BODEN, 470, 4.6))                                    # Schraube endet am Boden ueber der Rolle


def gehaeuse():
    g = q(XF, XV, -23.6, 23.6, 451.9, 471.9).edges("|Z and >X").chamfer(1.2)
    g = g.union(q(XF, XV, -20, 20, ZU, 452.5).edges("|Z and >X").chamfer(1.2))
    for a in (-1, 1):                                                    # Abdeckung liegt bei z 439,0 bis 452,0 ab |v| 15,2
        g = g.cut(q(-120, XN, *sorted((a*14.9, a*30)), ZA+1.5, ZA+15.3))
    b, h = 15+SP, 9+SP
    g = g.cut(prof(kontur(b, h, 420, 446+AUF+0.3, 463.4), -120, -91.0))       # Fuehrungskanal
    g = g.cut(prof(kontur(11.4, h, 420, 446+AUF+0.3-2.4, 455), -91.1, -80))   # Sichtfenster vorne
    for a in (-1, 1):                                                    # hintere Leisten, 45 Grad, ohne Stuetze druckbar
        g = g.union(cq.Workplane("XY", origin=(0, 0, ZU)).polyline([(x, YA+a*v) for x, v in ((-103.9, b), (-103.9, b+1), (XF, b+1), (XF, 11.4), (-107.62, 11.4))]).close().extrude(ZA+1.5-ZU))
    g = g.cut(cz(460, 480, 4.5)).cut(cz(467.0, 480, 9.8))                     # M4 von oben, Kopf versenkt
    for a in (-1, 1):
        g = g.cut(cx(-120, -80, a*17.2, 461.9, 5.4)).cut(cx(-97.4, -80, a*17.2, 461.9, 10.0))
        for v0, v1 in ((10.8, 14.2), (20.2, 23.2)):                           # Stege in der Profilnut
            v0, v1 = sorted((a*v0, a*v1))
            g = g.union(q(-109, XF+0.5, v0, v1, 459.0, 464.8).edges("<X").chamfer(0.4))
    return g


def normteile(hub=0.0, laenge=16):
    k = cz(467.8, 471.8, 7).cut(cz(469.8, 480, 3.4)).union(cz(467.8-laenge, 467.9, 4))
    w = cz(467.0, 467.8, 9).cut(cz(460, 470, 4.3))
    m = cq.Workplane("XY", origin=(XA, YA, 452.7)).polygon(6, 7/0.8660254).extrude(5).cut(cz(440, 470, 4)).translate((0, 0, hub))
    p = cy(-14, 14, 5).translate((0, 0, hub))
    s5 = cq.Workplane()
    for a in (-1, 1):
        s5 = s5.add(cx(-97.4, -94.65, a*17.2, 461.9, 9.5).union(cx(-113.4, -97.3, a*17.2, 461.9, 5)).val())
    return {"M4": k, "Scheibe_M4": w, "Stoppmutter_M4": m, "Stift_5x28": p, "M5x16": cq.Workplane(cq.Compound.makeCompound(s5.vals()))}


def druck(s, liegend=False):
    """Schlitten auf dem Kopf, Gehaeuse (liegend) auf der Vorderseite, Unterseite auf z=0"""
    s = s.rotate((0, 0, 0), (0, 1, 0), 90) if liegend else s.rotate((0, 0, 0), (1, 0, 0), 180); b = s.val().BoundingBox()
    return s.translate((-(b.xmin+b.xmax)/2, -(b.ymin+b.ymax)/2, -b.zmin))
