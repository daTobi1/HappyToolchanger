"""Backplate v3 mit Magnet-Auflage, Probestuecke und Stopfen als STEP/STL. Aufruf: python teile.py bau|probe|stl"""
import cadquery as cq,sys,os,subprocess,numpy as np
from OCP.BRepCheck import BRepCheck_Analyzer
L=cq.Shape.importBrep; V=cq.Vector; ok=lambda s:BRepCheck_Analyzer(s.wrapped).IsValid()
VAR=[('-0.2',0),('0.0',1),('0.2',2),('0.4',3),('0.6',4)]   # Luft an den Buchsen -> Auflage -0,2 bis +0,2 mm; Anzahl Punkte
if len(sys.argv)>2: VAR=[v for v in VAR if str(v[1]) in sys.argv[2]]
punkt=lambda i:cq.Solid.makeCylinder(.7,1.2,V(25.2,-8.2,-9.5-2.6*i),V(0,1,0))
if sys.argv[1]=='bau':
    for l,_ in VAR: subprocess.run([sys.executable,'auflage.py','BPv3_basis.step','bp_'+l],env={**os.environ,'LUFT':l},check=True,stdin=subprocess.DEVNULL)
if sys.argv[1]=='probe':
    for l,n in VAR:
        b=L('bp_%s.brep'%l); p=b.intersect(cq.Solid.makeBox(60,40,18.6,V(-30,-20,-24.4))); p=max(p.Solids(),key=lambda q:q.Volume())
        for i in range(n): p=p.cut(punkt(i)); b=b.cut(punkt(i))
        b=max(b.Solids(),key=lambda q:q.Volume()); b.exportBrep('bm_%s.brep'%l); print('Backplate',n,'Punkte',ok(b),round(b.Volume()),flush=True)
        p=max(p.Solids(),key=lambda q:q.Volume()); b=p.BoundingBox(); print('Probe',l,n,'Punkte',ok(p),round(p.Volume()),[round(v,1) for v in(b.xlen,b.ylen,b.zlen)],flush=True); p.exportBrep('pr_%s.brep'%l)
if sys.argv[1]=='stl':
    from netz import dicht,vol,schreib
    def netz(s):
        v,t=s.tessellate(.02,.15); return np.array([q.toTuple() for q in v])[np.array(t)]
    def dreh(T): return np.stack([T[...,0],-T[...,2],T[...,1]],-1)
    def legen(U,x=0,y=0):
        m,M=U.reshape(-1,3).min(0),U.reshape(-1,3).max(0); return U-[(m[0]+M[0])/2-x,(m[1]+M[1])/2-y,m[2]]
    def aus(n,Us):
        R=[]
        for U in Us:
            T,a,b,k=dicht(U); print(n,'offene Kanten',a,'->',b,'Vol %.1f'%vol(T),flush=True); R.append(T)
        T=np.concatenate(R); schreib(T,n+'.stl'); q=T.reshape(-1,3); print('  ',(q.max(0)-q.min(0)).round(1))
    import math
    N=V(0,math.sqrt(3)/2,-.5)
    st=netz(L('bp_0.2_stopfen.brep')); n=np.array(N.toTuple()); t=np.array([0,.5,math.sqrt(3)/2]); x=np.array([1.,0,0]); st=np.stack([st@x,-(st@t),st@n],-1)   # flach liegend
    if vol(st)<0: st=st[:,::-1]
    for l,k in VAR: aus('Backplate_v3_Magnetauflage_%d_Punkte'%k,[legen(dreh(netz(L('bm_%s.brep'%l))))])
    for l,k in VAR: aus('Auflage_Probestueck_%d_Punkte'%k,[legen(dreh(netz(L('pr_%s.brep'%l))))])
    if len(VAR)==5:
        aus('Auflage_Probestuecke',[legen(dreh(netz(L('pr_%s.brep'%l))),0,(2-i)*24) for i,(l,_) in enumerate(VAR)])
        aus('Magnet_Stopfen_Auflage_1_Backplate',[legen(st,-5,0),legen(st,5,0)])
        cq.exporters.export(cq.Workplane(obj=L('bm_0.2.brep')),'Backplate_v3_Magnetauflage_2_Punkte.step'); cq.exporters.export(cq.Workplane(obj=L('bp_0.2_stopfen.brep')),'Magnet_Stopfen_Auflage.step')
