"""Drucker mit den optimierten Teilen: nimmt den Zusammenbau 'wie heute' (out/asmSZ.bin) und tauscht Cowls und Docks. python asm3.py SIZE"""
import sys,json,time,cadquery as cq; sys.path.insert(0,'/tmp/w'); from lib import *
from OCP.TopoDS import TopoDS_Shape,TopoDS_Iterator
SZ=int(sys.argv[1]); D=SZ-250; t0=time.time(); L=cq.Shape.importBrep; V=cq.Vector
X250=[25.9,93.7,161.8,229.5]; X350=[5.65,74,142.2,210.2,278,345.5]; X,Zp=(X250,257.5) if D==0 else (X350,348.9)
CX=127.0; zt=Zp+36.5; yd=(35.2-D/2); yh=160+D/2-8.86; held=(CX,yh,zt); xm=sum(X)/len(X); X=[xm+(t-(len(X)-1)/2)*68 for t in range(len(X))]
PO=[(x+(2-D/2)+1,yd,zt) for x in X]; TO=[held]+PO[1:]
at=lambda s,o:s.moved(cq.Location(V(*o)))
s=TopoDS_Shape(); BinTools.Read_s(s,'out/asm%d.bin'%SZ); M=json.load(open('out/meta%d.json'%SZ)); it=TopoDS_Iterator(s); A=[]; raus={}
dock=L('df_einsS.brep') if D else L('df_eins.brep'); wk=L('df_winkel.brep'); OPT=(.95,.55,.10); OPW=(.98,.78,.20)
mg=[cq.Solid.makeCylinder(3,3.0,V(x,y,-37.0),V(0,0,1)) for x,y in((-19.69,-52.99),(-19.69,-20.39),(19.69,-52.99),(19.69,-20.39))]+[cq.Solid.makeCylinder(3,3.0,V(x,-60.6+.83,z),V(0,1,0)) for x,z in((-18.48,26.93),(18.52,26.93),(-19.7,-27.05),(19.69,-27.05))]
for g,n,c in M:
    q=it.Value(); it.Next()
    if g.startswith('Dock T') and n in('Magnetic Dock','Dock Rahmen'): raus[n]=raus.get(n,0)+1; continue
    if g.startswith('Werkzeug T') and n.startswith('Magnetic Cowl T'):
        t=int(g[-1]); raus['Cowl']=raus.get('Cowl',0)+1; A.append((g,'Cowl T%d optimiert (v2, geschlossene Front)'%t,at(L('kl_%d.brep'%t),TO[t]).wrapped,OPT)); continue
    A.append((g,n,q,tuple(c)))
for t,o in enumerate(PO):
    g='Dock T%d optimiert'%t
    A.append((g,'Dock einteilig optimiert'+(' mit hinterer Platte' if D else ''),at(dock,o).wrapped,OPT)); A.append((g,'Haltewinkel optimiert',at(wk,o).wrapped,OPW))
    A.append((g,'Magnete 6x3',at(cq.Compound.makeCompound(mg),o).wrapped,(.85,.85,.87)))
print('ersetzt',raus,'Teile',len(A),flush=True)
# Pruefung: neue Teile gegen alle anderen (ausser dem eigenen Werkzeug/Dock-Gegenstueck wird mitgeprueft)
neu=[(i,a) for i,a in enumerate(A) if 'optimiert' in a[1]]; BB=[bb(a[2]) for a in A]; n=0
for i,a in neu:
    S=cq.Shape.cast(a[2]); b=BB[i]
    for j,o in enumerate(A):
        if j==i or ('optimiert' in o[1] and j<i): continue
        c=BB[j]
        if any(b[k]>c[k+3]-.01 or c[k]>b[k+3]-.01 for k in range(3)): continue
        try: v=S.intersect(cq.Shape.cast(o[2])).Volume()
        except Exception: v=-1
        if abs(v)>.5: n+=1; print('  Ueberschneidung %.1f mm3: %s / %s  <->  %s / %s'%(v,a[0],a[1],o[0],o[1]),flush=True)
print('Pruefung fertig, Treffer',n,round(time.time()-t0),flush=True)
json.dump([(g,n_,[round(v,2) for v in bb(s_)]) for g,n_,s_,c in A],open('out/partsO%d.json'%SZ,'w'))
if 'step' in sys.argv:
    import xp; xp.write(A,'Voron %d StealthChanger OPTIMIERT (Cowl v2, Dock C)'%SZ,'out/Voron%d_Optimiert.step'%SZ)
print('fertig',round(time.time()-t0))
