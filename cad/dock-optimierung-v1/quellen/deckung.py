"""Fehlende Bahnen finden: Querschnitt des STL je Schicht gegen die gemalten Bahnen. python deckung.py <stl> <name> [z0 z1] -> Stellen ueber 0,3 mm2 ohne Bahn in den je zwei Deckschichten oben und unten"""
import sys,numpy as np,cv2; from bild import lies
from scipy import ndimage as nd
S,n=sys.argv[1:3]; z0,z1=map(float,sys.argv[3:5]) if len(sys.argv)>4 else (.3,99); s=20
b=open(S,'rb').read(); N=int(np.frombuffer(b,'<u4',1,80)[0]); T=np.frombuffer(b,np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]),N,84)['v'].astype(float)
L=lies('o_%s/plate_1.gcode'%n); D={}
for a in L: D.setdefault(round(a[0],2),[]).append(a)
l0,h0=T.reshape(-1,3).min(0),T.reshape(-1,3).max(0); A=[a for z,q in D.items() if .5<z<40 for a in q if a[5]=='Outer wall']; A=np.array([(a[1],a[2]) for a in A]+[(a[3],a[4]) for a in A])
O=(A.min(0)+A.max(0))/2-(l0[:2]+h0[:2])/2; W,H=[int((h0[i]-l0[i]+4)*s) for i in(0,1)]; px=lambda p:np.round((p-l0[:2]+2)*s*16).astype(np.int32); aus=0
def quer(q):   # Querschnitt des STL als Bild
    m=(T[:,:,2].min(1)<q)&(T[:,:,2].max(1)>q); E=[]
    for t in T[m]:
        P=[t[i,:2]+(t[(i+1)%3,:2]-t[i,:2])*(q-t[i,2])/(t[(i+1)%3,2]-t[i,2]) for i in range(3) if (t[i,2]>q)!=(t[(i+1)%3,2]>q)]; E.append(P)
    # gerade/ungerade fuellen: je Bildzeile die Schnittpunkte zaehlen
    if not E: return np.zeros((H,W),bool)
    E=(np.array(E)-l0[:2]+2)*s; X=np.zeros((H,W+1),np.int32)
    for (x1,y1),(x2,y2) in E:
        if y1>y2: x1,y1,x2,y2=x2,y2,x1,y1
        r=np.arange(int(np.ceil(y1-.5)),int(np.ceil(y2-.5)))
        if len(r): X[r,np.clip(np.ceil(x1+(r+.5-y1)*(x2-x1)/(y2-y1)-.5).astype(int),0,W)]+=1
    return np.cumsum(X,1)[:,:W]%2>0
for z in sorted(D):
    if not z0<=z<=z1: continue
    M=quer(z-.1003); G=np.zeros((H,W),np.uint8)
    for a in D[z]: cv2.line(G,tuple(map(int,px(np.array(a[1:3])-O))),tuple(map(int,px(np.array(a[3:5])-O))),255,int(.42*s),cv2.LINE_AA,4)
    F=M&(G<100)&~(quer(z+.0997)&quer(z+.2997)&quer(z-.3003)&quer(z-.5003)); F=nd.binary_opening(F,iterations=3); k,c=nd.label(F)
    for i,o in enumerate(nd.find_objects(k)):
        f=(k[o]==i+1).sum()/s/s
        if f>.3: aus+=1; print(n,'z %.1f: %.1f mm2 ohne Bahn, x %.1f..%.1f y %.1f..%.1f'%(z,f,o[1].start/s-2+l0[0],o[1].stop/s-2+l0[0],o[0].start/s-2+l0[1],o[0].stop/s-2+l0[1]),flush=True)
print(n,'fertig,',aus,'Stellen',flush=True)
