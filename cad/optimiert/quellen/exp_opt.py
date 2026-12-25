from stl import *
import cadquery as cq,os,sys
L=lambda n:cq.Shape.importBrep(n); V=cq.Vector; os.makedirs('opt',exist_ok=True)
P=[('Hotend_Mount_optimiert_T0',L('p_mountB.brep')),('Hotend_Mount_optimiert_T1-T5',L('p_mountA.brep')),('Orbiter_Mount_optimiert',L('o_orb.brep'))]+[('Cowl_optimiert_T%d'%t,L('kh_%d.brep'%t)) for t in range(6)]
W_=sys.argv[1:]  # Teile, sonst alles
for n,s in P: # STL: Vorderseite auf dem Druckbett, Hotend-Mount mit der Oberseite (Tasche ohne Stuetzen)
    if W_ and not any(w in n for w in W_): continue
    HM='Hotend_Mount' in n or 'Trennblech' in n or 'Ring' in n
    if 'Cowl' not in n or n.endswith('T0') or 1: cq.exporters.export(cq.Workplane(obj=s),'opt/%s.step'%n)
    q=s.rotate(V(0,0,0),V(1,0,0),(0 if 'Trennblech' in n or 'Ring' in n else 180) if HM else 90); b=q.BoundingBox(); q=q.translate(V(-(b.xmin+b.xmax)/2,-(b.ymin+b.ymax)/2,-b.zmin)); ST=teil(s); assert 'No error' in ST[3]; X=ST[0]; X=X if 'Trennblech' in n or 'Ring' in n else np.c_[X[:,0],-X[:,1],-X[:,2]] if HM else np.c_[X[:,0],-X[:,2],X[:,1]]; X=X-[(X[:,0].min()+X[:,0].max())/2,(X[:,1].min()+X[:,1].max())/2,X[:,2].min()]; schreib(X,ST[1],'opt/%s.stl'%n); b=q.BoundingBox(); print(n,[round(x,2) for x in(b.xlen,b.ylen,b.zlen)],round(s.Volume()),'mm3 Auflage',round(sum(f.Area() for f in q.Faces() if abs(f.Center().z)<.01)))
W=(.92,.9,.84);T=(.1,.55,.56);B=(.12,.12,.13);G=(.2,.5,.35);AU=(.86,.6,.2);M=(.6,.6,.63);OR=(.85,.35,.15)
for t,v in((0,'B'),(1,'A')):
    if W_ and 'Druckkopf_T%d'%t not in W_: continue
    a=cq.Assembly(name='Druckkopf_optimiert_T%d'%t)
    for n,f,c in(('Hotend-Mount optimiert','p_mount'+v,OR),('Orbiter-Mount optimiert','o_orb',OR),('Cowl optimiert','kh_%d'%t,B),('Backplate eddy V2','backeddy2',T),('Eddysensor','eddy2',(.25,.3,.6)),('Hotend X1C','o_hot'+v,AU),('Luefter 3010','n_luefter'+v,B),('Orbiter Gehaeuse','o_tl%s_0'%v,B),('Orbiter Innenteile','o_tl%s_1'%v,M),('SHT36 Halter','o_tl%s_2'%v,W),('SHT36 Kaefig','o_tl%s_3'%v,W),('Abstandshalter SHT36','o_tl%s_4'%v,W),('Schrauben','t_hw',M)): a.add(cq.Workplane(obj=L(f+'.brep')),name=n,color=cq.Color(*c))
    from sicher import lage,magnete
    from fest import sp
    a.add(cq.Workplane(obj=L('blende.brep')),name='Luefter-Blende',color=cq.Color(*OR))
    for sd,sn in((-1,'links'),(1,'rechts')):
        for n,q in {**lage(sd),'stift':sp(L('stopfen.brep'),sd)}.items(): a.add(cq.Workplane(obj=q),name='Sicherung %s %s'%(n,sn),color=cq.Color(*OR))
        for n,q in magnete(sd).items(): a.add(cq.Workplane(obj=q),name='Magnet %s %s'%(n,sn),color=cq.Color(*M))
    a.export('opt/Druckkopf_optimiert_T%d.step'%t); print("fertig",t,flush=True)
