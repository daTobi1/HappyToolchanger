from stl import *
import cadquery as cq,os,numpy as np
from dbild import teile
V=cq.Vector; L=lambda n:cq.Shape.importBrep(('df_%s.brep' if os.path.exists('df_%s.brep'%n) else 'dn_%s.brep')%n)   # df_: mit Fase an den Bettkanten (fase.py)
def netz(s,rot=None):
    if rot: s=s.rotate(V(0,0,0),V(*rot[0]),rot[1])
    b=s.BoundingBox(); s=s.translate(V(-(b.xmin+b.xmax)/2,-(b.ymin+b.ymax)/2,-b.zmin)); 
    try:
        T=teil(s); assert 'No error' in T[3]; return T[0],T[1]
    except Exception as e:
        k=mach(s); print('   Netz ueber Reparatur: Abweichung %.3f mm, Volumen %.1f, %s'%(k[0],k[1],k[2])); assert 'No' in k[2] and k[0]<.05; return k[4],k[5]
def platte(P,datei):
    X=[];F=[];n=0;x0=0
    for s,rot in P:
        a,f=netz(s,rot); w=a[:,0].max()-a[:,0].min(); a=a+[x0+w/2,0,0]; x0+=w+4; X.append(a); F.append(f+n); n+=len(a)
    X=np.vstack(X); X[:,0]-=X[:,0].mean(); schreib(X,np.vstack(F),datei)
BETT=((1,0,0),90)   # Vorderseite auf das Druckbett
S={k:L('st_'+k) for k in('rund','oben','unten','lang')}; LIEG=((1,0,0),90)
for v,T in(('A',[('Dock_Unterteil',L('uA')),('Dock_Unterteil_mit_hinterer_Platte',L('uAS')),('Dock_Rahmen',L('rahmen'))]),('C',[('Dock_einteilig',L('eins')),('Dock_einteilig_mit_hinterer_Platte',L('einsS'))])):
    d='dock/variante-%s/'%v; os.makedirs(d,exist_ok=True)
    T=T+[('Haltewinkel',L('winkel'))]
    for n,s in T:
        cq.exporters.export(cq.Workplane(obj=s),d+n+'.step'); platte([(s,BETT)],d+n+'.stl'); print(v,n,round(s.Volume()*1.05e-3,1),'g')
    P=[(S['rund'],None)]*4+[(S['oben'],None)]*2+([(S['unten'],None)]*2 if v!='C' else [(S['lang'],LIEG)]*2); platte(P,d+'Magnet_Stopfen_1_Dock.stl')
    for k in ['rund','oben']+(['unten'] if v!='C' else ['lang']): cq.exporters.export(cq.Workplane(obj=S[k]),d+'Magnet_Stopfen_%s.step'%k)
    a=cq.Assembly(name='Dock_Variante_%s'%v)
    for i,(s,c) in enumerate(teile(v)): a.add(cq.Workplane(obj=s),name='Teil %d'%i,color=cq.Color(*c))
    a.export(d+'Dock_Variante_%s_komplett.step'%v)
