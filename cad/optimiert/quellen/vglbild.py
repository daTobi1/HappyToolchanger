import sys; from post import *; from ana0 import bp
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
R=eval(sys.argv[1]); fig,ax=plt.subplots(2,3,figsize=(22,13))
for r in(0,1):
    for c,(n,ti,k) in enumerate(R[r]):
        m,i,T=lade(n); s=bp(i)
        if k=='auf': A_,B_=a(.05,26,.12),a(-50,-17,.12); P=np.array([(u,v,-33.2) for v in B_ for u in A_]); ij=(0,1)
        else: A_,B_=a(-52,-20,.12),a(-41,-26,.12); P=np.array([(.3,u,v) for v in B_ for u in A_]); ij=(1,2)
        U,v=probe(m,P); g=np.where(v&(np.abs(U).sum(1)>0),np.linalg.norm(U,axis=1)*s,np.nan).reshape(len(B_),len(A_)); q=ax[r,c]; im=q.pcolormesh(A_,B_,g,cmap='turbo',vmin=0,vmax=13); q.set_facecolor('#999'); q.set_aspect('equal'); q.set_title(ti,fontsize=17); S=8
        X=P[:,ij[0]].reshape(g.shape)[::S,::S];Y=P[:,ij[1]].reshape(g.shape)[::S,::S]; q.quiver(X,Y,(U[:,ij[0]]*s).reshape(g.shape)[::S,::S],(U[:,ij[1]]*s).reshape(g.shape)[::S,::S],color='w',scale=230,width=.0018); q.set_xticks([]); q.set_yticks([])
fig.subplots_adjust(left=.01,right=.92,top=.95,bottom=.01,wspace=.04,hspace=.08); cb=fig.colorbar(im,cax=fig.add_axes([.94,.15,.015,.7])); cb.set_label('Luftgeschwindigkeit m/s',fontsize=15); plt.savefig(sys.argv[2],dpi=100)
