# Wie kfe.py, aber gedruckt gerechnet: Waende voll, Kern mit Fuellung (Steifigkeit Kern = E * Fuellgrad^2, Annahme fuer Gyroid)
import sys,time,numpy as np,scipy.sparse as S,scipy.sparse.linalg as SL,scipy.linalg as LA
from scipy import ndimage as ND
import schn2,kfe
from steif import ke
def rechne(namen,wand,fuell,h=1.25,exp=2.):
    t0=time.time(); A=kfe.maske(namen,h); n=np.array(A.shape); Af=kfe.maske(namen,h/4)[:4*n[0],:4*n[1],:4*n[2]]
    kf=fuell**exp; fac=np.zeros(Af.shape,np.float32); dic=np.zeros(Af.shape,np.float32); masse=[]
    for i in range(1,len(namen)+1):
        P=Af==i; d=ND.distance_transform_edt(P)*h/4; w=P&(d<=wand); c=P&~w; fac[w]=1; fac[c]=kf; dic[w]=1; dic[c]=fuell; masse.append((w.sum()+fuell*c.sum())*(h/4)**3*1.05e-3)
    blk=lambda F:F.reshape(n[0],4,n[1],4,n[2],4).mean((1,3,5)); mat=blk((Af>0).astype(np.float32)); Ef=np.where(mat>0,blk(fac)/np.maximum(mat,1e-6),1.); Df=np.where(mat>0,blk(dic)/np.maximum(mat,1e-6),1.)
    hot=kfe.maske(['n_hotA'],h)>0; pin=kfe.maske(['t_hw'],h)>0; M=A>0; I=np.argwhere(M); nn=n+1; idf=lambda a:(a[:,0]*nn[1]+a[:,1])*nn[2]+a[:,2]; c8=np.array([[0,0,0],[1,0,0],[1,1,0],[0,1,0],[0,0,1],[1,0,1],[1,1,1],[0,1,1]])
    G=np.stack([idf(I+k) for k in c8],1); u,inv=np.unique(G,return_inverse=True); G=inv.reshape(G.shape); X=np.stack(np.unravel_index(u,nn),1)*h+schn2.O
    e=(G[:,:,None]*3+np.arange(3)).reshape(len(G),24); K0=ke((h,h,h),kfe.E_ABS); ef=Ef[I[:,0],I[:,1],I[:,2]]; df=Df[I[:,0],I[:,1],I[:,2]]
    Km=S.csr_matrix(((ef[:,None]*K0.ravel()[None,:]).ravel(),(np.repeat(e,24,1).ravel(),np.tile(e,(1,24)).ravel())),(3*len(u),)*2)
    nc,lb=S.csgraph.connected_components(Km); big=(lb==np.bincount(lb).argmax())[::3]
    def kn(Q): k=np.zeros(len(u),bool); k[np.unique(G[Q[I[:,0],I[:,1],I[:,2]]])]=True; return k&big
    fx=kn((A==1)&ND.binary_dilation(pin,iterations=1))&(((X[:,1]>9)&(X[:,2]>24))|((np.abs(X[:,0])<4)&(X[:,2]<-8)&(X[:,2]>-23)))
    kh=kn((A==2)&ND.binary_dilation(hot,iterations=1)); kx=kn(A==2)&(X[:,2]>33.2)
    fr=~np.repeat(fx|~big,3); lu=SL.splu(Km[fr][:,fr].tocsc(),permc_spec='MMD_AT_PLUS_A',diag_pivot_thresh=0,options=dict(SymmetricMode=True))
    Rn=kfe.starr(X,kh,kfe.DUESE); Re=kfe.starr(X,kx,kfe.EXT)
    def nachg(R): U=np.zeros((R.shape[1],3)); U[fr]=lu.solve(np.ascontiguousarray(R.T[fr])*10.); return np.diag(R@U)
    Cn=nachg(Rn); Ce=nachg(Re); mk=np.bincount(G.ravel(),weights=np.repeat(df,8),minlength=len(X))*h**3*kfe.RHO/8; mm=np.repeat(mk,3)
    Mv=lambda V:(mm[:,None]*V+kfe.M_HOT*Rn.T@(Rn@V)+kfe.M_EXT*Re.T@(Re@V)); rng=np.random.default_rng(1); V=np.zeros((len(mm),4)); V[fr]=rng.normal(size=(fr.sum(),4))
    for it in range(8):
        W=np.zeros_like(V); W[fr]=lu.solve(Mv(V)[fr]); w,Q=LA.eigh(W.T@Mv(V),W.T@Mv(W)); V=W@Q
    fq=np.sort(np.sqrt(np.abs(w))/2/np.pi)
    print('Waende %.2f mm Fuellung %2.0f%% | Gewicht g %s Summe %.1f | Duese 10N x/y/z %s | Extruder x/y %s | f Hz %s | %.0fs'%(wand,100*fuell,np.round(masse,1),sum(masse),np.round(Cn,4),np.round(Ce[:2],4),np.round(fq[:3]),time.time()-t0),flush=True)
if __name__=='__main__':
    for a in sys.argv[1:]: w,f=a.split(','); rechne(['backeddy2','n_spacerA','n_dist','kl_1'],float(w),float(f))
