# Druckkopf als Ganzes (verklebt gerechnet): Backplate an den Zapfen fest, Kraft an Duese bzw. Extruder-Schwerpunkt. Voxel-FE.
import sys,time,numpy as np,scipy.sparse as S,scipy.sparse.linalg as SL,cadquery as cq
from steif import ke
import schn2
from scipy import ndimage as ND
E_ABS=2000.; RHO=1.05e-9
DUESE=np.array([0.,-35.,-35.]); EXT=np.array([0.,-30.,55.]); M_EXT=135e-6+25e-6; M_HOT=40e-6   # t (Orbiter 2.0 mit SHT36, Hotend)
def maske(namen,h):
    schn2.O=np.array([-29.,-56.,-36.]); schn2.L=np.array([58.,74.,72.]); return schn2.teile(namen,h)
def modell(A,h,hot,pins):
    M=A>0; I=np.argwhere(M); n=np.array(M.shape)+1; idf=lambda a:(a[:,0]*n[1]+a[:,1])*n[2]+a[:,2]; c=np.array([[0,0,0],[1,0,0],[1,1,0],[0,1,0],[0,0,1],[1,0,1],[1,1,1],[0,1,1]])
    G=np.stack([idf(I+k) for k in c],1); u,inv=np.unique(G,return_inverse=True); G=inv.reshape(G.shape); X=np.stack(np.unravel_index(u,n),1)*h+schn2.O
    e=(G[:,:,None]*3+np.arange(3)).reshape(len(G),24); K=ke((h,h,h),E_ABS); Km=S.csr_matrix((np.tile(K.ravel(),len(G)),(np.repeat(e,24,1).ravel(),np.tile(e,(1,24)).ravel())),(3*len(u),)*2)
    nc,lb=S.csgraph.connected_components(Km); big=(lb==np.bincount(lb).argmax())[::3]
    def knoten(Q):  # Knoten der Elemente in Maske Q
        k=np.zeros(len(u),bool); k[np.unique(G[Q[I[:,0],I[:,1],I[:,2]]])]=True; return k&big
    return dict(M=M,I=I,G=G,X=X,K=Km,big=big,knoten=knoten,h=h,e=e)
def starr(X,k,p):   # R (3 x 3n): Verschiebung des Punktes p aus Starrkoerper-Ausgleich der Knoten k
    r=X[k]; c=r.mean(0); n=len(r); B=np.zeros((3*n,6))
    for i in range(3): B[i::3,i]=1
    d=r-c; B[0::3,4]=d[:,2]; B[0::3,5]=-d[:,1]; B[1::3,3]=-d[:,2]; B[1::3,5]=d[:,0]; B[2::3,3]=d[:,1]; B[2::3,4]=-d[:,0]
    P=np.linalg.pinv(B); q=p-c; T=np.zeros((3,6)); T[:,:3]=np.eye(3); T[0,4]=q[2]; T[0,5]=-q[1]; T[1,3]=-q[2]; T[1,5]=q[0]; T[2,3]=q[1]; T[2,4]=-q[0]
    R=np.zeros((3,3*len(X))); idx=(np.where(k)[0][:,None]*3+np.arange(3)).ravel(); R[:,idx]=T@P; return R
def rechne(namen,h=1.,sed=None,verb=True):
    t0=time.time(); A=maske(namen,h); hot=maske(['n_hotA'],h)>0; pin=maske(['t_hw'],h)>0
    m=modell(A,h,hot,pin); X=m['X']; bp=A==1
    # fest: Backplate-Knoten an den oberen zwei Zapfen und am unteren Zapfen
    fx=m['knoten'](bp&ND.binary_dilation(pin,iterations=max(1,round(1.5/h))))&(((X[:,1]>9)&(X[:,2]>24))|((np.abs(X[:,0])<4)&(X[:,2]<-8)&(X[:,2]>-23)))
    kh=m['knoten']((A==2)&ND.binary_dilation(hot,iterations=max(1,round(1.2/h))))
    ke_=m['knoten'](A==2)&(X[:,2]>33.2)
    fr=~np.repeat(fx|~m['big'],3); lu=SL.splu(m['K'][fr][:,fr].tocsc(),permc_spec='MMD_AT_PLUS_A',diag_pivot_thresh=0,options=dict(SymmetricMode=True))
    Rn=starr(X,kh,DUESE); Re=starr(X,ke_,EXT); out={}
    def nachg(R):
        U=np.zeros((R.shape[1],3)); U[fr]=lu.solve(np.ascontiguousarray(R.T[fr])*10.); return R@U,U
    Cn,Un=nachg(Rn); Ce,Ue=nachg(Re)
    mk=np.bincount(m['G'].ravel(),minlength=len(X))*h**3*RHO/8; mm=np.repeat(mk,3)
    Mv=lambda V:(mm[:,None]*V+M_HOT*Rn.T@(Rn@V)+M_EXT*Re.T@(Re@V))
    rng=np.random.default_rng(1); V=np.zeros((len(mm),6)); V[fr]=rng.normal(size=(fr.sum(),6))
    import scipy.linalg as LA
    for it in range(12):
        W=np.zeros_like(V); W[fr]=lu.solve(Mv(V)[fr]); w,Q=LA.eigh(W.T@Mv(V),W.T@Mv(W)); V=W@Q
    fq=np.sort(np.sqrt(np.abs(w))/2/np.pi)
    masse=[(A==i+1).sum()*h**3*1.05e-3 for i in range(len(namen))]
    if verb: print('%-40s Elem %d fest %d Duese-Kn %d Ext-Kn %d | Duese 10N x/y/z mm %s | Extruder 10N x/y mm %s | f Hz %s | voll g %s | %.0fs'%(','.join(namen)[:40],len(m['I']),fx.sum(),kh.sum(),ke_.sum(),np.round(np.diag(Cn),4),np.round(np.diag(Ce)[:2],4),np.round(fq[:3]),np.round(masse,1),time.time()-t0),flush=True)
    if sed:
        # Dehnungsenergie je Element, Summe ueber Lastfaelle (Duese x,y,z; Extruder x,y)
        Kq=ke((h,h,h),E_ABS); W=np.zeros(len(m['I']))
        for U in list(Un.T)+list(Ue.T[:2]): ue=U[m['e']]; w_=np.einsum('ij,jk,ik->i',ue,Kq,ue)/2; W+=w_/w_.sum()
        np.savez_compressed(sed,W=W,I=m['I'],A=A,h=h,O=schn2.O)
    return dict(Cn=np.diag(Cn),Ce=np.diag(Ce),f=fq,masse=masse)
if __name__=='__main__':
    h=float(sys.argv[1]); rechne(sys.argv[2].split(','),h,sed=sys.argv[3] if len(sys.argv)>3 else None)
