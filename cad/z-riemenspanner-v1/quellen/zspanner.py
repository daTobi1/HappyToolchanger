"""Z-Riemenspanner mit gefuehrtem Schlitten, Spannschraube von oben.
Koordinaten wie im Voron350-Modell, Ecke vorne links. Alle vier Ecken nutzen dieselben Teile (rechts um 180 Grad gedreht)."""
import cadquery as cq
XF, XA, YA, ZA = -108.0, -101.2, -43.95, 437.08   # Profilflaeche, Rollenachse
XV = -87.0                                        # Vorderseite Gehaeuse
AUF, AB = 3.0, 4.0                                # Spannweg ab heutiger Rollenposition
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


def schlitten(sp=0.0):
    b, h = 15.0-sp, 9.0-sp
    s = prof(kontur(b, h, 428.08, 446.0, 459.2), -105.4, -91.2).edges("|Z").chamfer(0.4)  # Fluegel und Hals
    s = s.union(prof(kontur(11.2, h-0.5, 428.08, 446.0, 459.2), -107.7, -104.9))    # Ruecken
    s = s.faces("<Z").edges().chamfer(0.6)
    s = s.cut(q(-120, -80, -7.9, 7.9, 420, 446.9))                       # Rollentasche
    for a in (-1, 1):
        s = s.union(cy(min(a*7.5, a*8.2), max(a*7.5, a*8.2), 7.4))       # Anlaufbund, 15 mm Weite wie bisher
    s = s.cut(cy(-20, 20, 5.05))                                         # Achse 5 mm
    s = s.cut(cq.Workplane("XY", origin=(XA, YA, 440)).polygon(6, 7.2/0.8660254).extrude(456.7-440).rotate((XA, YA, 0), (XA, YA, 1), 30))
    return s.cut(cz(450, 470, 4.4))


def gehaeuse():
    g = q(XF, XV, -23.6, 23.6, 451.9, 471.9).edges("|Z and >X").chamfer(1.2)
    g = g.union(q(XF, XV, -20, 20, 428.08, 452.5).edges("|Z and >X").chamfer(1.2))
    b, h = 15+SP, 9+SP
    g = g.cut(prof(kontur(b, h, 420, 446+AUF+0.3, 463.4), -105.55, -91.0))    # Fuehrungskanal
    g = g.cut(prof(kontur(11.4, h, 420, 446+AUF+0.3, 463.4), -120, -105.5))   # Ruecken offen zum Profil
    g = g.cut(prof(kontur(11.4, h, 420, 446+AUF+0.3-2.4, 455), -91.1, -80))   # Sichtfenster vorne
    g = g.cut(cz(460, 480, 4.5)).cut(cz(467.0, 480, 9.8))                     # M4 von oben, Kopf versenkt
    for a in (-1, 1):
        g = g.cut(cx(-120, -80, a*17.2, 461.9, 5.4)).cut(cx(-97.4, -80, a*17.2, 461.9, 10.0))
        for v0, v1 in ((10.8, 14.2), (20.2, 23.2)):                           # Stege in der Profilnut
            v0, v1 = sorted((a*v0, a*v1))
            g = g.union(q(-109, XF+0.5, v0, v1, 459.0, 464.8).edges("<X").chamfer(0.4))
    return g


def normteile(hub=0.0):
    k = cz(467.8, 471.8, 7).cut(cz(469.8, 480, 3.4)).union(cz(447.8, 467.9, 4))
    w = cz(467.0, 467.8, 9).cut(cz(460, 470, 4.3))
    m = cq.Workplane("XY", origin=(XA, YA, 451.7)).polygon(6, 7/0.8660254).extrude(5).rotate((XA, YA, 0), (XA, YA, 1), 30).cut(cz(440, 470, 4)).translate((0, 0, hub))
    p = cy(-14, 14, 5).translate((0, 0, hub))
    s5 = cq.Workplane()
    for a in (-1, 1):
        s5 = s5.add(cx(-97.4, -94.65, a*17.2, 461.9, 9.5).union(cx(-113.4, -97.3, a*17.2, 461.9, 5)).val())
    return {"M4x20": k, "Scheibe_M4": w, "Stoppmutter_M4": m, "Stift_5x28": p, "M5x16": cq.Workplane(cq.Compound.makeCompound(s5.vals()))}


def druck(s):
    """auf den Kopf gestellt, Oberseite auf z=0"""
    s = s.rotate((0, 0, 0), (1, 0, 0), 180); b = s.val().BoundingBox()
    return s.translate((-(b.xmin+b.xmax)/2, -(b.ymin+b.ymax)/2, -b.zmin))
