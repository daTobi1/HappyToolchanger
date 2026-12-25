# Neue Leitstege und Oeffnungen im Luftkanal des Cowls. Lippen bleiben, wo sie sind (x = 15,1 mm).
import cadquery as cq,sys,json
from OCP.BRepCheck import BRepCheck_Analyzer
V=cq.Vector
bx=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
def ex(p,y0,y1): return cq.Workplane('XZ',origin=(0,y0,0)).polyline(p).close().extrude(-(y1-y0)).val()
def pl(p,z0,z1): return cq.Workplane('XY',origin=(0,0,z0)).polyline(p).close().extrude(z1-z0).val()
_P=None
def profil(c): # Kanalquerschnitt bei y=-30 (dort steht kein Steg) abtasten
    global _P
    if _P: return _P
    s=c.intersect(bx(14,27,-30,-29.98,-34,-20)); F=[];R=[]
    for i in range(48):
        x=15.12+i*.22
        if x>25.45: break
        L=cq.Edge.makeLine(V(x,-29.99,-34),V(x,-29.99,-21.2)); q=L.intersect(s); z=sorted((e.BoundingBox().zmin,e.BoundingBox().zmax) for e in q.Edges())
        lo=[b for a,b in z if b<-26 and a<-28 and (x>17.6 or b<-31.5)]; hi=[a for a,b in z if a>-31 and x<17.5]
        if x<15.5: F.append((x,-32.64))
        elif lo: F.append((x,max(lo)))
        if hi: R.append((x,min(hi)))
    _P=(F,R); return _P
def innen(c,d=.03,x0=15.12): # Kanalinneres, d mm in die Wand hinein
    F,R=profil(c); F=[p for p in F if p[0]>=x0]; R=[p for p in R if p[0]>=x0]
    P=[(x,z-d) for x,z in F]+[(25.5,-26.6),(25.5,-21.2),(17.5,-21.2)]+[(x,z+d) for x,z in R[::-1]]
    e=.17667; w=cq.Workplane('YZ',origin=(14,0,0)).polyline([(-47.34-.03+e*.3,-33.5),(-47.34-e*10.3-.03,-21.2),(-23.04+e*10.3+.03,-21.2),(-23.04+.03-e*.3,-33.5)]).close().extrude(14).val()
    return ex(P,-50,-20).intersect(w)
def bau(c,stege=(),fuell=(),dach=(),keile=(),alt=False,t=.85,zt=-25.5):
    I=innen(c); J=innen(c,.25)
    if not alt: c=c.cut(I)
    for y0,y1,h in dach: # Oberlippe um h anheben, laeuft nach innen aus
        k=ex([(13.5,-30.9),(15.4,-30.9),(17.6,-28.2),(17.6,-25.9),(17.45-h*.35,-25.9+h*.2),(15.1-h*.2,-30.04+h),(13.5,-30.6+h)],y0,y1); c=c.cut(k)
    for a in stege:
        z=a[4] if len(a)>4 else zt; d=V(a[2]-a[0],a[3]-a[1],0).normalized(); m=V(-d.y,d.x,0)*(t/2); p,q=V(a[0],a[1],0),V(a[2],a[3],0); c=c.fuse(pl([(u.x,u.y) for u in(p+m,q+m,q-m,p-m)],-33.3,z).intersect(J))
    for xe,yl,so,su in keile: # im Druck (y nach oben) selbsttragend: Unterseite steiler als Oberseite
        l=xe-15.0; c=c.fuse(pl([(15.0,yl+t/2),(15.0,yl-t/2),(xe,yl-t/2-l*su),(xe,yl+t/2-l*so)],-33.3,zt).intersect(J))
    for p,z in fuell: c=c.fuse(pl(p,-33.3,z).intersect(J))
    c=c.clean(); S=c.Solids(); k=max(S,key=lambda q:q.Volume()); return k,[round(s.Volume(),2) for s in S],BRepCheck_Analyzer(k.wrapped).IsValid()
HF=[(15.0,-22),(15.0,-30.3),(20.6,-25.8),(26,-23.6),(26,-22)]   # hinten zu, Luft nach vorn gelenkt
VM=[(20.6,-43.6,15.1,-41.6)]; MM=[(20.6,-35.6,15.1,-35.8)]
VAR={'w1':dict(alt=True,fuell=[(HF,-26.5)]),
 'w2':dict(fuell=[(HF,-26.5)]),
 'w3':dict(fuell=[(HF,-26.5)],stege=VM+MM),
 'w4':dict(fuell=[(HF,-26.5)],stege=VM+MM,dach=[(-47.3,-30.3,1.2)]),
 'w5':dict(fuell=[(HF,-26.5),([(15.0,-48),(15.0,-44.2),(20.6,-46.2),(20.6,-48)],-27)],stege=[(20.6,-41.6,15.1,-40.0),(20.6,-35.6,15.1,-35.8)],dach=[(-44.2,-30.3,1.2)])}
VAR['w0']=dict(stege=[(20.4,-46.4,15.1,-42.75),(24,-39.4,15.1,-33.5)])
def hf(y,sl): return [(15.0,-22),(15.0,y),(20.6,y+5.6*sl),(26,-23.6),(26,-22)]
def vf(y,sl): return [(15.0,-48.2),(15.0,y),(20.6,y-5.6*sl),(20.6,-48.2)]
VAR['x1']=dict(fuell=[(hf(-31.2,.95),-26.5),(vf(-43.4,.6),-27)],stege=[(20.6,-42.2,15.1,-39.6)],dach=[(-43.4,-31.2,1.2)])
VAR['x2']=dict(fuell=[(hf(-30.3,.8),-26.5),(vf(-44.2,.36),-27)],stege=[(20.6,-41.6,15.1,-40.0)])
VAR['x3']=dict(fuell=[(hf(-32.0,.95),-26.5),(vf(-45.0,.7),-27)],stege=[(20.6,-44.0,15.1,-41.4),(20.6,-39.2,15.1,-37.8)],dach=[(-45.0,-32.0,.8)])
VAR['y1']=dict(fuell=[(hf(-32.0,1.2),-26.5),(vf(-44.6,1.0),-27)],stege=[(20.6,-44.6,15.1,-41.2),(20.6,-39.6,15.1,-37.8)],dach=[(-44.6,-32.0,.8)])
VAR['y2']=dict(fuell=[(hf(-32.0,.95),-26.5),(vf(-45.0,.7),-27)],stege=[(20.6,-44.0,15.1,-41.4),(20.6,-39.2,15.1,-37.8)],dach=[(-45.0,-32.0,1.5)])
X3=dict(fuell=[(hf(-32.0,.95),-26.5),(vf(-45.0,.7),-27)],dach=[(-45.0,-32.0,.8)])
VAR['z1']=dict(X3,keile=[(18.8,-41.4,.45,.7),(18.8,-37.8,.25,.7)])
VAR['z2']=dict(X3,keile=[(20.6,-42.2,.7,.7),(20.6,-38.8,.7,.7)])
Z2=dict(fuell=[(hf(-32.0,.95),-26.5)],dach=[(-45.0,-32.0,.8)],keile=[(20.6,-42.2,.7,.7),(20.6,-38.8,.7,.7)])
VAR["z4"]=Z2
VAR['z3']=dict(Z2,fuell=Z2['fuell']+[(vf(-45.3,.45),-27)])
VAR['o2']=dict(Z2,dach=[(-45.0,-32.0,2.2)])
VAR['z5']=dict(Z2,dach=[])
VAR['z6']=dict(Z2,dach=[(-45.0,-38.0,.8)])
if __name__=='__main__':
    c=cq.Shape.importBrep('cm350_1.brep')
    for n in sys.argv[1:]:
        k,S,ok=bau(c,**VAR[n]); k.exportBrep('kn_%s.brep'%n); print(n,S,ok,flush=True)
