"""Z-Riemenspanner mit gefuehrtem Schlitten, Spannschraube von oben.
Koordinaten wie im Voron350-Modell, Ecke vorne links. Alle vier Ecken nutzen dieselben Teile (rechts um 180 Grad gedreht)."""
import cadquery as cq
XF, XA, YA, ZA = -108.0, -101.2, -43.95, 437.08   # Profilflaeche, Rollenachse
XV = -87.0                                        # Vorderseite Gehaeuse
AUF, AB = 4.3, 3.2                                # Spannweg ab heutiger Rollenposition, Mutter greift ganz
KOPF, PLATTE = 447.6, 451.6                       # Auflage Schraubenkopf, Oberseite Schlittenplatte
BODEN = PLATTE+AUF+0.2                            # Unterseite des Gehaeusebodens unter der Mutter
MUT = BODEN+2.5                                   # Auflage der Scheibe
M5V = 17.6
ZU = 429.5                                        # Unterkante, 1,4 mm hoeher als der alte Block
XN = XA+2.6                                       # Aussparung Eckabdeckung (Corner Cable Hide): x < XN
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
    b, h = 15.0-sp, 12.0-sp
    s = prof(kontur(b, h, ZU, 446.0, PLATTE), -107.7, -91.2).edges(">X").chamfer(0.4)
    # hinten 0,3 mm Luft zur Eckabdeckung, dann 45-Grad-Schraege gegen die hinteren Leisten
    s = s.intersect(grundriss([(-91, b), (XN, b), (XN, b-0.3), (-104.1, b-0.3), (-107.6, b-3.8), (-108, b-3.8)], 420, 470))
    s = s.cut(q(-120, -80, -7.9, 7.9, 420, 446.7))                       # Rollentasche
    s = s.union(q(-107.7, -91.2, -4.8, 4.8, 444.8, 447))                 # Steg zwischen den Bordscheiben, haelt den Sechskant
    for a in (-1, 1):
        s = s.union(q(-107.7, -98.2, *sorted((a*8.1, a*h)), 449, 466.9))  # Fuehrungsarme neben der Mutter
        s = s.union(cy(min(a*7.5, a*8.2), max(a*7.5, a*8.2), 7.4))       # Anlaufbund, 15 mm Weite wie bisher
    s = s.cut(cy(-20, 20, 5.0))                                          # Achse 5 mm, stramm
    s = s.cut(cq.Workplane("XY", origin=(XA, YA, 440)).polygon(6, 7.15/0.8660254).extrude(KOPF-440).rotate((XA, YA, 0), (XA, YA, 1), 30))
    return s.cut(cz(440, 470, 4.1))


def gehaeuse():
    g = q(XF, XV, -23.6, 23.6, 451.9, 471.9).edges("|Z and >X").chamfer(1.2)
    g = g.union(q(XF, XV, -20, 20, ZU, 452.5).edges("|Z and >X").chamfer(1.2))
    for a in (-1, 1):                                                    # Abdeckung liegt bei z 439,0 bis 452,0 ab |v| 15,2
        g = g.cut(q(-120, XN, *sorted((a*14.9, a*30)), ZA+1.5, ZA+15.3))
    b, h = 15+SP, 12+SP
    g = g.cut(prof(kontur(b, h, 420, 446+AUF+0.3, BODEN), -120, -91.0))       # Fuehrungskanal
    g = g.cut(q(-91.1, -80, -11.4, 11.4, 420, 449))                           # Sichtfenster vorne
    for a in (-1, 1):
        g = g.cut(q(-120, -98, *sorted((a*7.9, a*h)), 450, 480))              # Schlitze fuer die Fuehrungsarme
        # hintere Leisten, 45 Grad, ohne Stuetze druckbar
        g = g.union(cq.Workplane("XY", origin=(0, 0, ZU)).polyline([(x, YA+a*v) for x, v in ((-103.9, b), (-103.9, b+1), (XF, b+1), (XF, 11.4), (-107.62, 11.4))]).close().extrude(ZA+1.5-ZU))
    g = g.cut(cz(440, 480, 4.5)).cut(cz(MUT, 480, 11))                        # Mutter von oben, Steckschluessel SW 7
    for a in (-1, 1):
        g = g.cut(cx(-120, -80, a*M5V, 461.9, 5.4)).cut(cx(-97.4, -80, a*M5V, 461.9, 10.0))
        for v0, v1 in ((12.8, 14.6), (20.6, 23.2)):                           # Stege in der Profilnut
            v0, v1 = sorted((a*v0, a*v1))
            g = g.union(q(-109, XF+0.5, v0, v1, 459.0, 464.8).edges("<X").chamfer(0.4))
    return g


def sechskant(z, h, sw):
    return cq.Workplane("XY", origin=(XA, YA, z)).polygon(6, sw/0.8660254).extrude(h).rotate((XA, YA, 0), (XA, YA, 1), 30)


def normteile(hub=0.0, laenge=20):
    """Schraube, Stift bewegen sich mit dem Schlitten, Scheibe und Mutter bleiben im Gehaeuse"""
    v = (0, 0, hub)
    k = sechskant(KOPF-2.8, 2.8, 7).union(cz(KOPF-1, KOPF+laenge, 4)).translate(v)
    w = cz(MUT, MUT+0.8, 9).cut(cz(440, 480, 4.3))
    m = sechskant(MUT+0.8, 5, 7).cut(cz(440, 480, 4))
    s5 = [cx(-97.4, -94.65, a*M5V, 461.9, 9.5).union(cx(-113.4, -97.3, a*M5V, 461.9, 5)).val() for a in (-1, 1)]
    return {"M4": k, "Scheibe_M4": w, "Stoppmutter_M4": m, "Stift_5x28": cy(-14, 14, 5).translate(v), "M5x16": cq.Workplane(cq.Compound.makeCompound(s5))}


def druck(s, vorn=False):
    """Gehaeuse auf der Vorderseite (vorn), Schlitten auf der Rueckseite, Unterseite auf z=0"""
    s = s.rotate((0, 0, 0), (0, 1, 0), 90 if vorn else -90); b = s.val().BoundingBox()
    return s.translate((-(b.xmin+b.xmax)/2, -(b.ymin+b.ymax)/2, -b.zmin))
