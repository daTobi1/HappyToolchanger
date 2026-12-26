import strahl as st
from strahl import *
def temp(F,w,Th,Ta,h):
    T=np.full(len(F),Ta+20.)
    for _ in range(60): T=T-(h*(T-Ta-w*(Th-Ta))+EPS*SIG*((T+273.15)**4-F*(Th+273.15)**4-(1-F)*(Ta+273.15)**4))/(h+4*EPS*SIG*(T+273.15)**3)
    return T
base=[pd(max(H,key=lambda s:s.BoundingBox().xlen))]
for nm,f in(('heute','cm350_1'),('neu 10,4','mg_1'),('12','xo_12.0'),('13','xo_13.0'),('13 offen','xp_1')):
    s=L(f+'.brep'); st.TR=baum(base+[pd(s)]); P,Nn,A=flaechen(s,1.5); g=(P[:,2]<-20)&(P[:,0]>5)&(P[:,0]<15.6)&(P[:,1]<-27)&(P[:,1]>-45)&(Nn[:,0]<-.2); P,Nn,A=P[g],Nn[g],A[g]; p=A/A.sum(); k=rng.choice(len(P),1500,p=p); P,Nn=P[k],Nn[k]
    F=sicht(P,Nn); d=np.maximum(P[:,0]-7.45,2.5); w=np.clip(.66-.05*(d-2.9),0,1)*np.clip((F>0).astype(float),0,1)
    r=[]
    for t,Th,Ta in(('Socke 60',225,60),('ohne 60',270,60),('Socke 30',225,30)): T=temp(F,w,Th,Ta,35); r.append('%s: max %.0f, 95%% %.0f, Mittel %.0f'%(t,np.quantile(T,.995),np.quantile(T,.95),T.mean()))
    print(nm,'x min %.1f F max %.2f'%(P[:,0].min(),F.max()),r,flush=True)
