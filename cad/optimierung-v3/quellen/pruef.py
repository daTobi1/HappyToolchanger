import sys
from v import *
from scipy import ndimage as nd
h=.2; X0,Y0,Z0=-30.,-57.,-36.; NX,NY,NZ=300,255,360   # y bis -6
def vox(f):
    T=stl(f); G=np.zeros((NY,NZ,NX),bool)
    lo=max(0,int((T[...,1].min()-Y0)/h)-1); hi=min(NY,int((T[...,1].max()-Y0)/h)+2)
    for j in range(lo,hi):
        s=seg(T,1,Y0+(j+.5)*h)[:,:,[0,2]]
        if len(s): G[j]=fillmask(s,X0,Z0,1/h,NX,NZ)
    return G
def netz(f):
    T=stl(f); q=np.round(T.reshape(-1,3)*1e4).astype(np.int64); _,i=np.unique(q,axis=0,return_inverse=True); i=i.reshape(-1,3); i=i[(i[:,0]!=i[:,1])&(i[:,1]!=i[:,2])&(i[:,0]!=i[:,2])]
    e=np.concatenate([i[:,[0,1]],i[:,[1,2]],i[:,[2,0]]]); n=i.max()+1; a=np.bincount(np.searchsorted(u:=np.unique(np.r_[e[:,0]*n+e[:,1],e[:,1]*n+e[:,0]]),e[:,0]*n+e[:,1]),minlength=len(u)); b=np.bincount(np.searchsorted(u,e[:,1]*n+e[:,0]),minlength=len(u)); return int((a!=b).sum()),round(float(np.einsum('ij,ij->i',T[:,0],np.cross(T[:,1],T[:,2])).sum()/6),1)
t=sys.argv[1]; new=dict(cowl=f'n/Cowl{t}',mount=f'n/Mount{t}',orb=f'n/Orb{t}',back='n/Backplate'); old=dict(cowl=f't{t}/Cowl_v2',mount=f't{t}/Hotend_Mount_heute',orb=f't{t}/Orbiter_Mount_heute',back='t1/Backplate_eddy')
rest=dict(fan=f't{t}/Luefter_3010',hot=f't{t}/Hotend_X1C',dist='t1/Distanzplatte_5_mm',scr='t1/Schrauben',eddy='t1/Eddysensor')
for k in new: print('T'+t,k,'offene Kanten,Volumen: alt',netz(old[k]),'neu',netz(new[k]))
R={k:vox(f) for k,f in rest.items()}; A={k:vox(f) for k,f in old.items()}; N={k:vox(f) for k,f in new.items()}
v=lambda a:round(float(a.sum()*h**3),2)
for k in new: print(' ',k,'weg',v(A[k]&~N[k]),'dazu',v(N[k]&~A[k]))
import itertools
for a,b in itertools.combinations(list(new)+list(rest),2):
    p=lambda D:v({**R,**D}[a]&{**R,**D}[b]); o,n=p(A),p(N)
    if n>.3 or o>.3: print('  Ueberschneidung',a,b,'alt',o,'neu',n)
sh=lambda G,d:np.concatenate([np.zeros((d,)+G.shape[1:],bool),G[:NY-d]]) if d else G
def weg(D):
    return max((v(D['cowl']&sh(D['mount']|R['hot'],d)),round(d*h,1)) for d in range(0,NY,5)),max((v(D['cowl']&sh(R['fan'],d)),round(d*h,1)) for d in range(0,NY,5))
print('  Einschub groesste Ueberschneidung (mm3, Weg): Mount+Hotend / Luefter  alt',weg(A),'neu',weg(N))
# Druck: neue ungestuetzte Flaechen je Schicht (45 Grad)
def frei(G,rev,ax):
    G=np.moveaxis(G,ax,0); G=G[::-1] if rev else G; st=nd.generate_binary_structure(2,2); o=[]
    for j in range(1,len(G)):
        u=G[j]&~nd.binary_dilation(G[j-1],st) 
        if G[:j].any(): o.append((v(u)/h,j))
    return o
for k,rev,ax in(('cowl',0,0),('orb',0,0),('back',0,0),('mount',1,1),('mount',0,0)):
    if k=='back': continue
    a=frei(A[k],rev,ax); n=frei(N[k],rev,ax); c=[(round(q[0]-p[0],1),round((Y0 if ax==0 else 0)+q[1]*h,1)) for p,q in zip(a,n) if q[0]-p[0]>.6]
    print('  Druck',k,'Vorderseite unten' if ax==0 else 'Oberseite unten','frei haengend alt',round(sum(p[0] for p in a)),'neu',round(sum(p[0] for p in n)),'mm2; neue Stellen',c[:8])
