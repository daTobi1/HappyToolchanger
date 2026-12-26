import sys,numpy as np,scipy.sparse.linalg as SL,schn2,kfe
from scipy import ndimage as ND
h=.8
for nm in sys.argv[1:]:
    schn2.O=np.array([-40.,-24.,34.]); schn2.L=np.array([66.,38.,66.]); A=schn2.teile([nm,'n_tlA_4'],h); m=kfe.modell(A,h,None,None); X=m['X']
    fx=m['big']&(X[:,1]<-18.5); fr=~np.repeat(fx|~m['big'],3); lu=SL.splu(m['K'][fr][:,fr].tocsc()); r=[]
    for name,k in(('Lasche',m['big']&(X[:,2]>88)),('Platinenaugen',m['big']&(X[:,1]>8)&(X[:,2]<70))):
        for d in range(3):
            F=np.zeros(3*len(X)); i=np.where(k)[0]; F[3*i+d]=10/len(i); u=np.zeros(3*len(X)); u[fr]=lu.solve(F[fr]); r.append('%s %s %.3f'%(name,'xyz'[d],u[3*i+d].mean()))
    print(nm,'Elem',len(m['I']),'g voll %.1f'%((A==1).sum()*h**3*1.05e-3),'| 10 N mm:',', '.join(r),flush=True)
