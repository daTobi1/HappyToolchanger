import sys; A_=sys.argv[1:]; sys.argv=[sys.argv[0]]
import strahl as st
from strahl import *
from hbild0 import temp
from scipy.spatial import cKDTree
HB=[pd(max(H,key=lambda s:s.BoundingBox().xlen))]; HP=cKDTree(flaechen(max(H,key=lambda s:s.BoundingBox().xlen),.5)[0])
for f in A_:
    s=L(f+'.brep'); st.TR=baum(HB+[pd(s)]); P,Nn,A=flaechen(s,1.); g=(P[:,0]>0)&(P[:,2]>-34)&(P[:,2]<-12)&(P[:,0]<15.6)&(P[:,1]<-22); P,Nn=P[g],Nn[g]
    if len(P)>4000: k=rng.choice(len(P),4000,replace=False); P,Nn=P[k],Nn[k]
    F=sicht(P,Nn); d=np.maximum(HP.query(P)[0],2.5); w=np.clip(.66-.05*(d-2.9),0,1)*(F>0); T=temp(F,w); i=T.argmax(); print(f,len(P),'max %.0f 99.5%% %.0f  95%% %.0f'%(T.max(),np.quantile(T,.995),np.quantile(T,.95)),P[i].round(1),'Abstand %.1f'%d[i],flush=True)
