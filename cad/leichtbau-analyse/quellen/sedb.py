import numpy as np,sys,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
d=np.load(sys.argv[1]); W=d['W']; I=d['I']; A=d['A']; h=float(d['h']); O=d['O']; F=np.full(A.shape,np.nan); F[I[:,0],I[:,1],I[:,2]]=np.log10(W/W.mean()+1e-9)
ax=int(sys.argv[3]); pos=[float(x) for x in sys.argv[4].split(',')]; o=[i for i in range(3) if i!=ax]; L=np.array(A.shape)*h
f,a=plt.subplots(1,len(pos),figsize=(5*len(pos),5.5)); a=np.atleast_1d(a)
for k,p in enumerate(pos):
    S=np.take(F,int((p-O[ax])/h),ax); im=a[k].imshow(S.T,origin='lower',extent=[O[o[0]],O[o[0]]+L[o[0]],O[o[1]],O[o[1]]+L[o[1]]],cmap='turbo',vmin=-3,vmax=1,interpolation='nearest'); a[k].set_title('%s=%.1f'%('xyz'[ax],p)); a[k].grid(alpha=.3)
f.colorbar(im,ax=a,shrink=.7,label='log10 Dehnungsenergie / Mittel'); f.savefig(sys.argv[2],dpi=65)
# Anteil wenig belasteten Materials je Teil
for i in range(1,A.max()+1):
    q=A[I[:,0],I[:,1],I[:,2]]==i; w=W[q]; print('Teil',i,'Elemente',q.sum(),'Anteil der Energie %.0f%%'%(100*w.sum()/W.sum()),'Elemente unter 5%% des Mittels: %.0f%%'%(100*(w<.05*W.mean()).mean()))
