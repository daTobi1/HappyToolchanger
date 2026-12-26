# Waermeabfuhr am Bauteil: waerme.py FALL...   Loest die Lufttemperatur auf der fertigen Stroemung (am Betriebspunkt des Geblaeses),
# Bauteil 150, Heizblock 225, Zuluft und Umgebung 60 Grad. Ausgabe Waermestromdichte q in kW/m2 auf der Bauteiloberflaeche.
import sys,re,os,numpy as np,scipy.sparse as S,scipy.sparse.linalg as SL
YN=-36.07; PZ=-35.4; NU=1.6e-5; PR=.71; PRT=.85; RC=1.03*1007
F={'basis':.5327,'basisfh':None,'z5f':.3201,'z5fh':.3204}
def body(p):
    b=open(p,'rb').read(); return b
def liste(b,a,dt,nc):
    m=re.compile(rb'(\d+)\s*\(').search(b,a); n=int(m[1]); x=np.frombuffer(b,dt,n*nc,m.end()); return (x.reshape(-1,nc) if nc>1 else x),m.end()+n*nc*np.dtype(dt).itemsize
def feld(p,nc):
    b=body(p); a=b.find(b'internalField'); r={}
    k=b[a:a+200]
    if b'nonuniform' in k: I,e=liste(b,a,'<f8',nc)
    else: I=float(re.search(rb'uniform\s+([-\d.e+]+)',k)[1]); e=a
    e=b.find(b'boundaryField',e); 
    return b,I,e
def rand(b,e,name,n,nc=1):
    a=re.compile(rb'\n\s*'+name.encode()+rb'\s*\{').search(b,e).end(); v=b.find(b'value',a)
    if b[v:v+40].split()[1]==b'nonuniform': return liste(b,v,'<f8',nc)[0]
    return np.full(n,float(b[v:v+80].split()[2].strip(b';(')))
def netz(d):
    P,_=liste(body(d+'points'),body(d+'points').find(b'}'),'<f8',3)
    b=body(d+'faces'); O,e=liste(b,b.find(b'}'),'<i4',1); L,_=liste(b,e,'<i4',1); 
    ow=liste(body(d+'owner'),body(d+'owner').find(b'}'),'<i4',1)[0]; nb=liste(body(d+'neighbour'),body(d+'neighbour').find(b'}'),'<i4',1)[0]
    t=open(d+'boundary').read(); B={m[1]:(int(m[3]),int(m[2])) for m in re.finditer(r'(\w+)\s*\{[^}]*?nFaces\s+(\d+);\s*startFace\s+(\d+);',t)}
    nF=len(O)-1; cnt=np.diff(O); f=np.repeat(np.arange(nF),cnt); c0=np.stack([np.bincount(f,P[L][:,k],nF) for k in range(3)],1)/cnt[:,None]
    nx=np.arange(len(L))+1; nx[O[1:]-1]=O[:-1]; A=P[L]; Bp=P[L[nx]]; t3=np.cross(Bp-A,c0[f]-A)/2; Sf=np.stack([np.bincount(f,t3[:,k],nF) for k in range(3)],1)
    w=np.linalg.norm(t3,axis=1)+1e-30; Cf=np.stack([np.bincount(f,w*((A+Bp+c0[f])/3)[:,k],nF) for k in range(3)],1)/np.bincount(f,w,nF)[:,None]
    n=max(ow.max(),nb.max())+1; ni=len(nb); x=np.zeros((n,3)); c=np.bincount(ow,minlength=n)+np.bincount(nb,minlength=n)
    for k in range(3): x[:,k]=(np.bincount(ow,Cf[:,k],n)+np.bincount(nb,Cf[:ni,k],n))/c
    V=np.zeros(n); X=np.zeros((n,3))
    for i,s in((ow,1),(nb,-1)):
        m=len(i); pv=s*np.einsum('ij,ij->i',Sf[:m],Cf[:m]-x[i])/3; V+=np.bincount(i,pv,n)
        for k in range(3): X[:,k]+=np.bincount(i,pv*(.75*Cf[:m,k]+.25*x[i][:,k]),n)
    return Sf,Cf,ow,nb,B,V,X/V[:,None]
def loese(n,f):
    c='/tmp/cfd/%s/'%n; T=max((x for x in os.listdir(c) if x.isdigit() and x!='0'),key=int); Sf,Cf,ow,nb,B,V,C=netz(c+'constant/polyMesh/')
    ni=len(nb); N=len(V); b,ph,e=feld(c+T+'/phi',1); assert len(ph)==ni; ph=ph*f; bn,nut,en=feld(c+T+'/nut',1); nut=np.maximum(nut,0)*f; aC=NU/PR+nut/PRT
    A=np.linalg.norm(Sf,axis=1); O=ow[:ni]; d=C[nb]-C[O]; nn=Sf[:ni]/A[:ni,None]; dn=np.maximum(np.einsum('ij,ij->i',d,nn),.05*np.linalg.norm(d,axis=1))
    wo=np.abs(np.einsum('ij,ij->i',C[nb]-Cf[:ni],nn)); wn=np.abs(np.einsum('ij,ij->i',Cf[:ni]-C[O],nn)); w=wo/(wo+wn+1e-30)
    D=(w*aC[O]+(1-w)*aC[nb])*A[:ni]/dn; dg=np.zeros(N); q=np.zeros(N); div=np.bincount(O,ph,N)-np.bincount(nb,ph,N); R={}
    for k,(s,m) in B.items():
        if m==0: continue
        i=ow[s:s+m]; cf=Cf[s:s+m]; phb=rand(b,e,k,m)*f if k in('geblaese_einlass','aussen') else np.zeros(m); div+=np.bincount(i,phb,N)
        if k in('geblaese_einlass','aussen'): z=np.maximum(-phb,0); dg+=np.bincount(i,np.maximum(phb,0),N); dg+=0; q+=np.bincount(i,z*60,N)
        if k in('druck','hot'):
            na=rand(bn,en,k,m)*f; y=np.maximum(np.abs(np.einsum('ij,ij->i',cf-C[i],Sf[s:s+m]/A[s:s+m,None])),5e-6); g=(NU/PR+np.maximum(na,0)/PRT)/y
            Tw=np.full(m,150.) if k=='druck' else np.where(cf[:,2]<-.0115,225.,60.); dg+=np.bincount(i,g*A[s:s+m],N); q+=np.bincount(i,g*A[s:s+m]*Tw,N); R[k]=(cf,A[s:s+m],g,i,Tw,Sf[s:s+m]/A[s:s+m,None])
    # div(phi T)-T div(phi), aufwind implizit, Rest (van Leer) nachgezogen
    pp=np.maximum(ph,0); pm=np.minimum(ph,0); dg+=np.bincount(O,D+pp,N)+np.bincount(nb,D-pm,N)-div
    M=S.csr_matrix((np.r_[dg,-D+pm,-D-pp],(np.r_[np.arange(N),O,nb],np.r_[np.arange(N),nb,O])),(N,N)); J=1/M.diagonal(); Mi=SL.spilu(M.tocsc(),drop_tol=1e-3,fill_factor=6) ; P=SL.LinearOperator((N,N),Mi.solve)
    x=np.full(N,60.); up=ph>0; cu=np.where(up,O,nb); cd=np.where(up,nb,O); dv=np.where(up[:,None],d,-d); wu=np.where(up,w,1-w); alt=None
    for it in range(14):
        if it:
            Tf=w*x[O]+(1-w)*x[nb]; G=np.stack([(np.bincount(O,Tf*Sf[:ni,k],N)-np.bincount(nb,Tf*Sf[:ni,k],N)) for k in range(3)],1)
            for k,(s,m) in B.items():
                if m: 
                    i=ow[s:s+m]; tb=R[k][4] if k in R else x[i]
                    for j in range(3): G[:,j]+=np.bincount(i,tb*Sf[s:s+m,j],N)
            G/=V[:,None]; dT=x[cd]-x[cu]; r=2*np.einsum('ij,ij->i',G[cu],dv)/np.where(np.abs(dT)<1e-9,1e-9,dT)-1; r=np.clip(r,0,1e6); co=ph*(1-wu)*(2*r/(1+r))*.5*2*dT*.5
            qq=q-np.bincount(O,co,N)+np.bincount(nb,co,N)
        else: qq=q
        y,inf=SL.bicgstab(M,qq,x0=x,rtol=1e-7,maxiter=300,M=P); ch=np.abs(y-x).max(); x=y if it<2 else .7*y+.3*x
    cf,Ab,g,i,Tw,nb_=R['druck']; return cf*1e3,Ab,RC*g*(Tw-x[i]),x,C,ch,inf,nb_
def zahlen(X,A,q,h):
    s=1 if h else -1; ok=X[:,0]>-1e-6; r=np.hypot(X[:,0],X[:,1]-YN); w=(abs(X[:,1]-YN)<.1)&(X[:,2]>PZ-3)&(X[:,2]<PZ-.02)&ok; o=(abs(X[:,2]-PZ)<.1)&ok; av=lambda k:(q[k]*A[k]).sum()/A[k].sum()/1e3
    k=(w&(X[:,0]<8))|(o&(r<8)); return [av(w&(X[:,0]<8)),av(w&(X[:,0]<3)&(X[:,2]>PZ-1)),av(w&(X[:,0]>4)&(X[:,0]<9.5)),av(o&(r<2)),av(o&(r<5)),av(o&(r<10)),(q[k]*A[k]).sum()]
if __name__=='__main__':
    print('%-9s'%'kW/m2'+''.join('%13s'%k for k in('Kante 0-3mm','Kante Duese','Kante aussen','Fl. r<2','Fl. r<5','Fl. r<10','Summe W')),flush=True)
    for a in sys.argv[1:]:
        n,f=a.split(':'); X,A,q,T,C,ch,inf,_=loese(n,float(f)); np.savez('/tmp/w/q_%s.npz'%n,X=X,A=A,q=q); print('%-9s'%n+''.join('%13.2f'%v for v in zahlen(X,A,q,n.endswith('h'))),'T %.0f..%.0f Rest %.2g inf %d Zellen %d'%(T.min(),T.max(),ch,inf,len(T)),flush=True)
