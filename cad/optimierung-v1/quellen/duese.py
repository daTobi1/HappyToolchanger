import sys
from flp import *
Y=-36.07; r=np.array
def ring(ds,zs):
    P=[]
    for d in ds:
        for z in zs:
            for x in a(-7.4,7.5,.6): P+=[('vorn',x,-42.85-d,z),('hinten',x,-29.25+d,z)]
            for y in a(-42.5,-29.4,.6): P+=[('seite',7.45+d,y,z),('seite',-7.45-d,y,z)]
    return P
H=ring((.5,1.),a(-30,-18,1.)); D=[(q*np.cos(w),Y+q*np.sin(w),z) for q in a(1.5,6.1,.75) for w in a(0,6.28,.2) for z in a(-36,-33.4,.5)]
for n in sys.argv[1:]:
    o,T=lade(n); P=np.array([p[1:] for p in H]); k=np.array([p[0] for p in H]); U,v=probe(o,P); g=np.linalg.norm(U,axis=1); U2,v2=probe(o,np.array(D)); g2=np.linalg.norm(U2,axis=1)
    print(n,{s:round(g[v&(k==s)].mean(),2) for s in('vorn','hinten','seite')},'gesamt',round(g[v].mean(),2),'| Duesenspitze',round(g2[v2].mean(),2),'max',round(g2[v2].max(),2))
