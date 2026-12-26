import sys,strahl as st
from strahl import *
from hbild0 import temp
f=sys.argv[1]; base=[pd(max(H,key=lambda s:s.BoundingBox().xlen))]
s=L(f+'.brep'); st.TR=baum(base+[pd(s)]); P,Nn,A=flaechen(s,1.); g=(P[:,2]<-12)&(P[:,2]>-34)&(P[:,0]>5)&(P[:,0]<15.6)&(P[:,1]<-22)&(P[:,1]>-48); P,Nn,A=P[g],Nn[g],A[g]
if len(P)>5000: k=rng.choice(len(P),5000,replace=False); P,Nn=P[k],Nn[k]
F=sicht(P,Nn); d=np.maximum(P[:,0]-7.45,2.5); w=np.clip(.66-.05*(d-2.9),0,1)*(F>0); T=temp(F,w)
m=(P[:,2]<-20)&(P[:,1]<-27)&(P[:,1]>-45)&(Nn[:,0]<-.2)
np.savez('hp_%s.npz'%f,P=P,N=Nn,F=F,w=w); print(f,len(P),'xmin %.1f'%P[:,0].min(),'max %.0f 99.5%% %.0f'%(T.max(),np.quantile(T,.995)),'Lippenbereich 99.5%% %.0f'%np.quantile(T[m],.995))
