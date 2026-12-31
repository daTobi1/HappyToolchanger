"""STEP/STL der Docks mit Rastnasen, Stopfenplatte und Zusammenbau schreiben. Aufruf: python aus.py dock <brep> <Name> <Ordner> | stopfen | komplett <Dock_Variante_C_komplett.step> [Verschiebung y der Rahmenmagnete, einmalig -0.2]"""
import cadquery as cq,sys,numpy as np
from netz import dicht,vol,schreib   # netz.py und v.py liegen in ../../optimierung-v3/quellen
from rast import stopfen_rund,V
def netz(s):
    v,t=s.tessellate(.01,.15); return np.array([q.toTuple() for q in v])[np.array(t)]
def bett(U,x=0):
    q=U.reshape(-1,3); m,M=q.min(0),q.max(0); return U-[(m[0]+M[0])/2-x,(m[1]+M[1])/2,m[2]]
kipp=lambda T:np.stack([T[...,0],-T[...,2],T[...,1]],-1)
def zu(U,n):
    T,a,b,k=dicht(U); print(n,'offene Kanten',a,'->',b,'Volumen %.1f'%vol(T),flush=True); return T
if sys.argv[1]=='dock':
    s=cq.Shape.importBrep(sys.argv[2]); n=sys.argv[3]; cq.exporters.export(cq.Workplane(obj=s),sys.argv[4]+'/'+n+'.step'); T=zu(bett(kipp(netz(s))),n); schreib(T,sys.argv[4]+'/'+n+'.stl'); q=T.reshape(-1,3); print((q.max(0)-q.min(0)).round(2),'CAD %.1f'%s.Volume())
S=lambda n:cq.importers.importStep('Magnet_Stopfen_%s.step'%n).val()
if sys.argv[1]=='stopfen':
    r=stopfen_rund(); print('rund',r.isValid(),round(r.Volume(),1)); cq.exporters.export(cq.Workplane(obj=r),'neu/Magnet_Stopfen_rund.step')
    P=[netz(r)]*4+[netz(S('oben'))]*2+[kipp(netz(S('lang')))]*2; x=0; A=[]
    for U in P:
        q=U.reshape(-1,3); w=q[:,0].max()-q[:,0].min(); A.append(zu(bett(U,x+w/2),'Stopfen')); x+=w+4
    T=np.concatenate(A); T[...,0]-=(x-4)/2; schreib(T,'neu/Magnet_Stopfen_1_Dock.stl'); q=T.reshape(-1,3); print((q.max(0)-q.min(0)).round(2))
if sys.argv[1]=='komplett':
    a=cq.Assembly.importStep(sys.argv[2]); n=cq.Assembly(name='Dock_Variante_C'); r=stopfen_rund()
    for s,k,l,c in a:
        k=k.split('/')[-1]; g=s.moved(l)
        if k=='Teil 0': g=cq.Shape.importBrep('fe.brep')
        elif k in('Teil 3','Teil 5','Teil 7','Teil 9'): b=g.BoundingBox(); g=r.translate(V(round((-19.69 if b.xmin<0 else 19.69),2),-52.99 if b.ymin<-40 else -20.39,b.zmin))
        b=g.BoundingBox()
        if len(sys.argv)>3 and b.ymin>-60.5 and b.ymax<-56: g=g.translate(V(0,float(sys.argv[3]),0))   # Magnete und Stopfen im Rahmen mitverschieben
        n.add(cq.Workplane(obj=g),name=k,color=c)
    n.export('neu/Dock_Variante_C_komplett.step')
    for s,k,l,c in n: b=s.moved(l).BoundingBox(); print(k,round(s.Volume(),1),[round(v,1) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
