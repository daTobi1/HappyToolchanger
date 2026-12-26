# Eigenfrequenz-Schaetzung (Rayleigh) des Cowls mit beiden 4010-Geblaesen: oben am Mount und hinten unten an der Backplate verschraubt
import sys; sys.argv,A=sys.argv[:1],sys.argv[1:]
from steif import *
RHO=1.05e-9; MG=22e-6   # t/mm3 ABS, 22 g je Geblaese (Annahme), Laengen mm, Kraft N
def lauf2(f,h=(1.,1.,1.)):
    M,o=vox(f,h); I=np.argwhere(M); n=np.array(M.shape)+1; id=lambda a:(a[:,0]*n[1]+a[:,1])*n[2]+a[:,2]; c=np.array([[0,0,0],[1,0,0],[1,1,0],[0,1,0],[0,0,1],[1,0,1],[1,1,1],[0,1,1]]); G=np.stack([id(I+k) for k in c],1); u,inv=np.unique(G,return_inverse=True); G=inv.reshape(G.shape); X=np.stack([u//(n[1]*n[2]),u//n[2]%n[1],u%n[2]],1)*np.array(h)+o
    e=(G[:,:,None]*3+np.arange(3)).reshape(len(G),24); K=ke(h); S_=S.csr_matrix((np.tile(K.ravel(),len(G)),(np.repeat(e,24,1).ravel(),np.tile(e,(1,24)).ravel())),(3*len(u),)*2)
    nc,lb=S.csgraph.connected_components(S_); big=(lb==np.bincount(lb).argmax())[::3]
    fx=((X[:,2]>17)&(X[:,1]>-45.5))|((np.hypot(np.abs(X[:,0])-20.93,X[:,2]+26.1)<3.6)&(X[:,1]>-19.5)); print('  unten hinten fest: %d Knoten'%((fx&(X[:,2]<0)).sum())); fr=~np.repeat(fx|~big,3)
    m=np.bincount(G.ravel(),minlength=len(u))*np.prod(h)*RHO/8
    ob=big&(np.abs(X[:,0])>17)&(np.abs(X[:,2]-18.9)<1.1)&(X[:,1]>-54.5)&(X[:,1]<-15.5); un=big&(np.abs(X[:,0])>17)&(np.abs(X[:,2]+21)<1.1)
    for s in(1,-1):
        for q in(ob,un): k=q&(X[:,0]*s>0); m[k]+=MG/2/max(k.sum(),1)
    lu=SL.splu(S_[fr][:,fr].tocsc(),permc_spec='MMD_AT_PLUS_A',diag_pivot_thresh=0,options=dict(SymmetricMode=True)); mm=np.repeat(m,3)[fr]; r=[]
    # inverse Iteration auf 3 Vektoren
    rng=np.random.default_rng(1); V=rng.normal(size=(fr.sum(),6)); V[:,:3]=np.tile(np.eye(3),(len(u),1))[fr]
    for it in range(14):
        W=lu.solve(mm[:,None]*V); a=V.T@(mm[:,None]*W); b=W.T@(mm[:,None]*W); w,Q=__import__('scipy.linalg',fromlist=['eigh']).eigh(W.T@(mm[:,None]*V),b); V=W@Q
    V/=np.sqrt((V*V*mm[:,None]).sum(0)); fq=np.sqrt(w)/2/np.pi
    fu=np.zeros(3*len(u)); p=np.where((X[:,2]<-30)&(X[:,1]<-50)&big)[0]; out=[]
    for d in range(3): F=np.zeros(3*len(u)); F[3*p+d]=10/len(p); y=np.zeros(3*len(u)); y[fr]=lu.solve(F[fr]); out.append(y[3*p+d].mean())
    print(f,'Masse Cowl %.1f g'%(M.sum()*np.prod(h)*RHO*1e6),'Eigenfrequenzen Hz',np.round(fq[:4]),'10 N vorne unten x/y/z mm',np.round(out,3),flush=True)
for f in A: lauf2(f)
