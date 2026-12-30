# frei haengende Flaechen je 0,2-mm-Schicht, alt gegen neu, plus Stuetzweite der Bruecken in x/y
import sys,numpy as np,cv2; from v import *; from scipy import ndimage as nd
h=.1; X0,Y0=-28.,-34.5; W,H=560,690
def lag(f):
    T=stl(f); o=[]
    for z in np.arange(.1,30.4,.2):
        s=seg(T,2,z)[:,:,[0,1]]; o.append(fillmask(s,X0,Y0,1/h,W,H) if len(s) else np.zeros((H,W),bool))
    return o
R={}
N=['Backplate_v3']+['Backplate_v3_Magnetauflage_%s_Punkte'%k for k in sys.argv[1:]]
for n in N:
    G=lag(n); e=[]
    for j in range(1,len(G)):
        u=G[j]&~nd.binary_dilation(G[j-1],iterations=2)
        l,k=nd.label(u)
        for i,sl in enumerate(nd.find_objects(l)):
            a=(l[sl]==i+1).sum()*h*h
            if a>.8: e.append((j,round(a,1),round((sl[1].stop-sl[1].start)*h,1),round((sl[0].stop-sl[0].start)*h,1),round(X0+sl[1].start*h,1),round(Y0+sl[0].start*h,1)))
    R[n]=e; print(n,'Summe',round(sum(q[1] for q in e),1))
al=R['Backplate_v3']
for n in N[1:]:
  print(n)
  for q in R[n]:
    if q[4]>0 and not any(abs(q[0]-p[0])<=1 and abs(q[4]-p[4])<1 and abs(q[5]-p[5])<1 and abs(q[1]-p[1])<1 for p in al): print('neu: Hoehe %.1f Flaeche %.1f mm2, x %.1f mal %.1f mm bei x=%.1f Bild-y=%.1f'%(q[0]*.2,*q[1:]))
for p in al:
    if p[4]>0 and p[1]>3: print('schon heute:',p[0]*.2,p[1:])
