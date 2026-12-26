# Luftleiteinsatz fuer die heutigen Hotend-Mounts: schliesst den offenen Spalt neben dem Kuehlkoerper und dient als Kabelkanal.
# Wird nach dem Luefter von hinten eingeschoben, rastet im Seitenfenster des Cowls ein.
from kanal import *
def einsatz(yv=-44.05,yh=-27.3,xi=10.68,xa=15.33,zu=-15.75,zo=5.45,t=.85,tf=.7,nase=.5):
    P=[(xi,yv),(xa,yv),(xa,-36.0),(xa-tf,-36.0),(xa-tf,yv+t+.5),(xa-tf-.5,yv+t),(xi+t,yv+t),(xi+t,yh),(xi,yh)]
    k=pl(P,zu,zo).cut(bx(xi-1,xa-t-.2,yv+t+.01,yh+1,zu-1,-11.6))
    k=k.cut(bx(xa-t-.3,xa+1,yv+2.5,yh+1,zu-1,-10.9)).cut(bx(xa-t-.3,xa+1,yv+2.5,yh+1,-2.4,zo+1))
    n=cq.Workplane('YZ',origin=(xa-.2,0,0)).polyline([(-40.2,-10.1),(-39.3,-10.1),(-36.85,-7.5),(-39.3,-4.9),(-40.2,-4.9)]).close().extrude(.95).val()
    n=n.intersect(pl([(xa-.3,-40.3),(xa+.02,-40.3),(xa+nase,-39.0),(xa+nase,-36),(xa-.3,-36)],-12,-3)); k=k.fuse(n)   # Rastnase, spitz wie das Fenster
    k=k.cut(bx(14.7,xa+1,yv-.1,-42.35,-14.75,-11.25))   # Platz fuer die Luefter-Nase im Cowl
    return k.clean()
if __name__=='__main__':
    L=lambda n:cq.Shape.importBrep(n+'.brep'); e=einsatz(); e.exportBrep('einsatzA.brep'); f=e.mirror('YZ'); f.exportBrep('einsatzB.brep')
    print(len(e.Solids()),e.isValid(),round(e.Volume()))
    for t,v,q in(('1','A',e),('0','B',f)):
        k=L('ka_'+t); m=L('n_spacer'+v).Solids()[0]
        for n,s in(('cowl',k),('mount',m),('hot',L('n_hot'+v)),('luefter',L('g_luefter'+v)),('eddy',L('eddy2')),('stecker',L('n_stecker'+v)),('back',L('backeddy'))):
            x=q.intersect(s); b=x.BoundingBox() if x.Volume()>.01 else None; print(t,n,round(x.Volume(),2),round(q.distance(s),2),[round(c,1) for c in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)] if b else '')
        print(t,'Weg',[(d,round(q.translate(V(0,d,0)).intersect(k).Volume(),2)) for d in(0,.3,1,2,4,8,16)])
        w=k.intersect(bx(15.5,16.4,-60,-30,-7.6,-7.4) if v=='A' else bx(-16.4,-15.5,-60,-30,-7.6,-7.4)); print('Fenster',[(round(z.BoundingBox().ymin,2),round(z.BoundingBox().ymax,2)) for z in w.Solids()])
