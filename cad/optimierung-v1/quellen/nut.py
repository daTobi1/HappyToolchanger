# Gegenstueck zu Stufe und Nut am Hotend-Zapfen in die Tasche einsetzen (wird von opt.py benutzt)
import cadquery as cq
V=cq.Vector
bx=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
cy=lambda r,h,p,d:cq.Solid.makeCylinder(r,h,V(*p),V(*d))
def mass(hot,Y0): # Stufe und Nut am Hotend messen; f=-1: Stufe vorn, Nut hinten
    h=max(hot.Solids(),key=lambda s:len(s.Faces()) if s.BoundingBox().xlen>20 else 0); t=h.intersect(bx(-3.9,3.9,Y0-6.05,Y0+6.05,6.5,12.6))
    top=t.BoundingBox().zmax; oben=max((k for k in t.Faces() if k.geomType()=='PLANE' and abs(k.Center().z-top)<.01),key=lambda k:k.Area()); f=-1 if oben.Center().y>Y0 else 1
    st=max((k for k in t.Faces() if k.geomType()=='PLANE' and k.normalAt().z>.99 and 10<k.Center().z<top-.5),key=lambda k:k.Area())
    kante=min((abs(e.Center().y-Y0) for e in st.Edges() if e.BoundingBox().ylen<.01)); o=t.BoundingBox(); 
    # Nut: Breite aus einer Scheibe 0,1 bis 0,4 mm hinter der Stirnflaeche, Tiefe entlang der Mitte
    e=Y0-f*6; q=bx(-2.7,2.7,min(e+f*.1,e+f*.4),max(e+f*.1,e+f*.4),7,10).cut(t); b=max(q.Solids(),key=lambda k:k.Volume()).BoundingBox()
    v=bx(-.2,.2,min(e,e+f*2),max(e,e+f*2),7,7.3).cut(t).BoundingBox()
    return dict(f=f,top=round(top,3),stufe=round(st.Center().z,3),kante=round(kante,3),schraeg=round(abs(min((abs(e.Center().y-Y0) for e in oben.Edges() if e.BoundingBox().ylen<.01 and (e.Center().y-Y0)*f>0))),3),nx=(round(b.xmin,3),round(b.xmax,3)),nt=round(v.ylen,3))
def einbau(M,d,Y0,xl,xr,yf,yr,PY,PZ):
    f=d['f']; SP=.12  # Spiel an der Stufe, Hoehenanlage bleibt die Kuehlkoerper-Oberseite
    y=lambda u:Y0+f*u; aus=(yr if f>0 else yf)+f*.3
    k=d['kante']+.08; s=d['schraeg']+.08; zs=d['stufe']+SP
    z1=d['top']-(k-s)+SP  # Beginn der 45-Grad-Schraege
    P=[(aus,zs),(y(k),zs),(y(k),z1),(y(k-(12.75-z1)),12.75),(aus,12.75)]
    B=cq.Workplane('YZ',origin=(xl-.3,0,0)).polyline(P).close().extrude(xr-xl+.6).val()
    # Feder: 0,05 Spiel je Seite, 0,08 vor dem Nutgrund, unten Einfuehrschraege; in x zur Anlage hin 0,03 versetzt
    g=yf if f>0 else yr; r=1 if f>0 else -1; a,b=d['nx'][0]+.08,d['nx'][1]-.02; tief=Y0-f*(6-d['nt']+.08)
    F=cq.Workplane('XY',origin=(0,0,6.3)).polyline([(a,g-r*.3),(a,tief-r*.15),(a+.15,tief),(b-.15,tief),(b,tief-r*.15),(b,g-r*.3)]).close().extrude(6.4).val()
    kf=cq.Workplane('YZ',origin=(-3,0,0)).polyline([(g,6.2),(tief+r*.05,6.2),(tief+r*.05,7.0)]).close().extrude(6).val(); F=F.cut(kf)
    for dy in(-3.42,3.42):
        yy,zz=Y0+dy+PY,9.03+PZ; B=B.cut(cy(2.35,5.6,(3.4,yy,zz),(1,0,0))).cut(cy(1.6,20,(-10,yy,zz),(1,0,0)))
    return M.fuse(B).fuse(F).clean()
