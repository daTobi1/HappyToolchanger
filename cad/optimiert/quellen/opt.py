# Optimierte Aufnahme: T0 (Stufe hinten) und T1 bis T5 (Stufe vorn), Duese 36,07 mm vor dem Nullpunkt, Spacer integriert
import cadquery as cq
from nut import mass,einbau
from OCP.BRepCheck import BRepCheck_Analyzer
V=cq.Vector; L=lambda n:cq.Shape.importBrep(n)
bb=lambda s:[round(x,2) for x in(s.BoundingBox().xmin,s.BoundingBox().xmax,s.BoundingBox().ymin,s.BoundingBox().ymax,s.BoundingBox().zmin,s.BoundingBox().zmax)]
bx=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
cy=lambda r,h,p,d:cq.Solid.makeCylinder(r,h,V(*p),V(*d))
X0=.02; Y0=-36.07; YF=-44.17; YR=-20.17; YB=-15.19
m,o=L('n_spacerA.brep').Solids(); dist=L('n_dist.brep')
def fz(h,x,y): # Oberkante der Rippen
    q=h.intersect(bx(x-.05,x+.05,y-.05,y+.05,3,12)); return round(q.BoundingBox().zmax,3) if q.Solids() else None
hA=L('n_hotA.brep').translate(V(0,Y0+34.97,0)); hB=L('n_hotB.brep').translate(V(0,Y0+35.47,0))
for n,h in(('A',hA),('B',hB)): print(n,[(x,fz(h,x,Y0+3)) for x in(-14,-12,-10,-8,-6,-4.5,4.5,6,8,10,12,14)],bb(h))
# Rippenprofil: Mitte ZS, faellt zu den Seiten
z=lambda x:max(v for v in(fz(hA,x,Y0+3),fz(hB,x,Y0+3)) if v)
ZC=z(-4.5); z10=z(-10); s=(ZC-z10)/4.0; print('Schulter',ZC,z10,'Gefaelle',round(s,4))
zb=lambda x:ZC-s*max(0,abs(x)-6)
S=cq.Workplane('XZ',origin=(0,YR,0)).polyline([(-15.26,zb(15.26)),(-6,ZC),(6,ZC),(15.34,zb(15.34)),(15.34,12.28),(12.02,12.28),(12.02,17),(-12.02,17),(-12.02,12.28),(-15.26,12.28)]).close().extrude(24).val()
M=m.fuse(S)
for p,r,z0,z1 in(((-19.49,-34.98),2.25,18.98,24.38),((17.51,-34.98),2.25,18.98,26.98),((X0,-34.97),2.1,15,26.98)): M=M.fuse(cy(r+.05,z1-z0,(*p,z0),(0,0,1)))
M=M.fuse(dist.intersect(bx(-40,40,YR-.02,YB+1,10,26.98)))
M=M.fuse(bx(-7.6,7.6,-21,-18.6,24.4,26.98))
# vorn/hinten Schraubloecher fuer Cowl-Backplate frei halten
cut=[cy(1.76,30,(x,YF-.5,20.01),(0,1,0)) for x in(-12.5,12.5)]
cut+=[cy(2.1,20,(X0,Y0,10),(0,0,1)), cq.Solid.makeCone(2.1,2.7,.6,V(X0,Y0,26.39),V(0,0,1)), cy(2.25,12,(-19.49,Y0,18),(0,0,1)),cy(4,3,(-19.49,Y0,24.38),(0,0,1)),cy(2.25,11.1,(17.51,Y0,15.9),(0,0,1))]
# Tasche: Anlage rechts und vorn, Spiel links und hinten, Quetschrippen links
xr,xl,yf,yr=3.80,-3.90,Y0-6.03,Y0+6.18
pk=bx(xl,xr,yf,yr,0,12.6)
rib=[cq.Workplane('XY',origin=(0,0,6.6)).polyline([(xl-.3,y-.55),(xl+.25,y-.2),(xl+.25,y+.2),(xl-.3,y+.55)]).close().extrude(6.2).val() for y in(Y0-5.55+.1,Y0-.05,Y0+5.45)]
for r in rib: pk=pk.cut(r)
lead=cq.Workplane('XY',origin=(0,0,ZC-.02)).rect(7.7+1,12.21+1).workplane(offset=.55).rect(7.7,12.21).loft(combine=True).val().translate(V((xl+xr)/2,(yf+yr)/2,0))
cut+=[pk,lead]
PY,PZ=-.10,.10   # Schrauben ziehen das Hotend nach vorn und nach oben in die Anlage
for dy in(-3.42,3.42):
    y,zz=Y0+dy+PY,9.03+PZ
    cut+=[cy(1.6,7.5,(-10.6,y,zz),(1,0,0)),cy(2.9,5.2,(-15.5,y,zz),(1,0,0)),cy(2.35,5.6,(3.4,y,zz),(1,0,0)),cy(2.8,7,(8.87,y,zz),(1,0,0))]
for sx in(-1,1):
    e=15.34 if sx>0 else -15.26
    cut.append(cq.Workplane('XY',origin=(0,0,5)).polyline([(e+sx*.5,YF-.5),(e-sx*1.6,YF-.5),(e+sx*.5,YF+1.6)]).close().extrude(7.28).val())
for c in cut: M=M.cut(c)
M=M.clean()
MV={}
for n,h in(('A',hA),('B',hB)):
    d=mass(h,Y0); print('Zapfen',n,d); MV[n]=einbau(M,d,Y0,xl,xr,yf,yr,PY,PZ)
# Extruder-Mount: mit dem Orbiter 1,10 mm nach vorn, hinten bis zur Backplate
O=o.translate(V(0,Y0+34.97,0)).intersect(bx(-40,40,YF,40,20,40)).fuse(o.intersect(bx(-40,40,-24.7,YR,20,40)))
O=O.fuse(dist.intersect(bx(-40,40,YR-.02,YB+1,26.98,40)))
O=O.fuse(bx(-7.6,7.6,-21.4,-18.6,26.98,33.88))
for x in(-12.5,12.5): O=O.fuse(cy(3.25,17.2,(x,-32.5,30.43),(0,1,0)))
O=O.fuse(cy(2.2,7,(X0,-22.2,30.15),(0,1,0)))
for x in(-12.5,12.5): O=O.cut(cy(1.76,40,(x,YF-1,30.43),(0,1,0))).cut(cy(3.06,20,(x,-28.24,30.43),(0,1,0)))
O=O.cut(cy(1.76,14,(X0,-26.5,30.15),(0,1,0))).clean()
for n,s_ in(('o_mountA',MV['A']),('o_mountB',MV['B']),('o_orb',O)):
    q=s_.Solids(); print(n,len(q),[round(k.Volume(),1) for k in q][:5],len(s_.Faces()),BRepCheck_Analyzer(s_.wrapped).IsValid(),bb(s_)); s_=max(q,key=lambda k:k.Volume()); s_.exportBrep(n+'.brep')
for nm,h,d in(('A',hA,Y0+34.97),('B',hB,Y0+35.47)):
    h.exportBrep('o_hot%s.brep'%nm)
    for i in range(5):
        t=L('n_tl%s_%d.brep'%(nm,i)).translate(V(0,d,0))
        if i==4: t=t.cut(bx(-40,40,-40,-16.22+d,0,90))
        t.exportBrep('o_tl%s_%d.brep'%(nm,i))
