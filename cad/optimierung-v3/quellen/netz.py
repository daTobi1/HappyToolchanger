from v import *
from collections import Counter
def dicht(T,tol=1e-4):
    """verschweisst, fuellt kleine Loecher; gibt (T, offene Kanten vorher, nachher, groesste Lochweite)"""
    q=np.round(T.reshape(-1,3)/tol).astype(np.int64); u,f,i=np.unique(q,axis=0,return_index=True,return_inverse=True); P=T.reshape(-1,3)[f]; i=i.reshape(-1,3); i=i[(i[:,0]!=i[:,1])&(i[:,1]!=i[:,2])&(i[:,0]!=i[:,2])]
    def off(i):
        e=np.concatenate([i[:,[0,1]],i[:,[1,2]],i[:,[2,0]]]); n=len(P)+1; c=Counter((e[:,0]*n+e[:,1]).tolist()); r=[]
        for x,m in c.items():
            a,b=divmod(x,n); r+=[(b,a)]*max(0,m-c.get(b*n+a,0))
        return r
    o=off(i); o0=len(o); nx={}; [nx.setdefault(a,[]).append(b) for a,b in o]; neu=[]; w=0
    while any(nx.values()):
        a=next(k for k,v in nx.items() if v); L=[a]
        while nx.get(L[-1]):
            b=nx[L[-1]].pop()
            if b in L: j=L.index(b); Z=L[j:]; L=L[:j+1]; Q=P[Z]; w=max(w,float(min(np.ptp(Q@d) for d in np.eye(3)))); 
            else: L.append(b); continue
            Z=list(Z)
            while len(Z)>3: # kuerzeste Diagonale zuerst
                k=min(range(len(Z)),key=lambda k:np.linalg.norm(P[Z[k-1]]-P[Z[(k+1)%len(Z)]])); neu.append((Z[k-1],Z[k],Z[(k+1)%len(Z)])); Z.pop(k)
            if len(Z)==3: neu.append(tuple(Z))
            if not nx.get(L[-1]): break
    if neu: i=np.r_[i,np.array(neu)]
    return P[i],o0,len(off(i)),len(neu)
vol=lambda T:float(np.einsum('ij,ij->i',T[:,0],np.cross(T[:,1],T[:,2])).sum()/6)
def schreib(T,f):
    a=np.zeros(len(T),np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')])); n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); a['n']=n/(np.linalg.norm(n,axis=1)[:,None]+1e-30); a['v']=T; open(f,'wb').write(b'\0'*80+np.uint32(len(T)).tobytes()+a.tobytes())
if __name__=='__main__':
    for f in('n/Cowl0','n/Cowl1','n/Mount1','n/Backplate'):
        T,a,b,n=dicht(stl(f)); print(f,'offen',a,'->',b,'Dreiecke dazu',n,'Volumen',round(vol(stl(f)),2),round(vol(T),2))
