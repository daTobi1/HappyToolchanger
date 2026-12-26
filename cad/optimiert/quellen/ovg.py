import sys; A_=sys.argv[1:]
from fest import *; from sicher import lage,magnete
L=lambda n:cq.Shape.importBrep(n+'.brep'); t,teil=A_; v='B' if t=='0' else 'A'
k=L('kj_'+t); D=[('luefter',L('g_luefter'+v)),('hotend',L('o_hot'+v)),('mount',L('p_mount'+v)),('eddy',L('eddy2')),('back',L('backeddy2')),('orb',L('o_orb')),('schrauben',L('t_hw')),('dock',L('dk_p')),('dockF',L('dkf_p')),('gehaeuse',L('o_tl%s_0'%v)),('stecker',L('n_stecker'+v))]
for s in(1,-1):
    D+=[('mag %s %d'%(n,s),q) for n,q in magnete(s).items()]+[('sich %s %d'%(n,s),q) for n,q in lage(s).items() if n!='stift']+[('stopfen %d'%s,sp(L('stopfen'),s))]
if teil=='w':
    f=D[0][1]; print('Luefter von hinten',[(d,round(f.translate(V(0,d,0)).intersect(k).Volume(),2)) for d in(0,.3,.6,1,2,4,8,16,30)])
    for n in(1,2): print(D[n][0]+' von hinten',[(d,round(D[n][1].translate(V(0,d,0)).intersect(k).Volume(),2)) for d in(0,.5,2,5,10,16,24,32)])
    for n in(1,2,3,4,5): x=f.intersect(D[n][1]).Volume(); print('Luefter/'+D[n][0],round(x,2))
else:
    for n,q in D[int(teil)::3]:
        x=k.intersect(q); vv=x.Volume(); b=x.BoundingBox() if vv>.01 else None; print(t,n,'%.2f'%vv,[round(z,1) for z in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)] if b else 'frei',flush=True)
