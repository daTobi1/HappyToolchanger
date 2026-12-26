import sys; from fest import *; from sicher import lage,magnete
L=lambda n:cq.Shape.importBrep(n+'.brep'); t=sys.argv[1]; v='B' if t=='0' else 'A'; k=L('ka_'+t); m,o=L('n_spacer'+v).Solids(); e=L('einsatz'+v)
D=[('luefter',L('g_luefter'+v)),('hotend',L('n_hot'+v)),('mount',m),('orbmount',o),('distanz',L('n_dist')),('eddy',L('eddy2')),('back',L('backeddy')),('schrauben',L('t_hw')),('dock',L('dk_p')),('dockF',L('dkf_p')),('stecker',L('n_stecker'+v)),('gehaeuse',L('n_tl%s_0'%v)),('einsatz',e)]
for s in(1,-1): D+=[('mag %s %d'%(n,s),q) for n,q in magnete(s).items()]+[('sich %s %d'%(n,s),q) for n,q in lage(s).items() if n!='stift']+[('stopfen %d'%s,sp(L('stopfen'),s))]
for n,q in D:
    x=k.intersect(q).Volume(); y=e.intersect(q).Volume() if n!='einsatz' else 0
    if x>.01 or y>.01: print(t,n,'cowl %.2f einsatz %.2f'%(x,y),flush=True)
print(t,'Hotend/Cowl',round(k.distance(L('n_hot'+v)),2),'Heizblock/Eddy',round(L('n_hot'+v).distance(L('eddy2')),2),'tiefster',round(k.BoundingBox().zmin-L('n_hot'+v).BoundingBox().zmin,2))
