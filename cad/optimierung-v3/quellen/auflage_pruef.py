# misst an den fertigen STL: Lage der Auflageflaeche, Ebenheit links/rechts, Haut vor dem Magneten, Abweichung ausserhalb der Auflage
import numpy as np,trimesh
def lade(f):
    m=trimesh.load(f); v=m.vertices.copy(); m.vertices=np.c_[v[:,0],v[:,2]-15.194,-v[:,1]]; return m   # zurueck in Kopf-Koordinaten
n=np.array([0,3**.5/2,-.5]); t=np.array([0,.5,3**.5/2]); 
for k in range(5):
    m=lade('Backplate_v3_Magnetauflage_%d_Punkte.stl'%k); c=m.triangles_center; N=m.face_normals; d=c@n; T=c@t; r=[]
    for s in(-1,1):
        z=(s*c[:,0]>12.2)&(s*c[:,0]<22.6)&(T>-24)&(T<-12.9)&(d>4.5); g=z&(N@n>.9999); D=np.unique(d[g].round(3)); A=[round(float(m.area_faces[g&(abs(d-q)<.003)].sum()),1) for q in D]
        P=m.vertices; w=(s*P[:,0]>12.2)&(s*P[:,0]<22.6)&(P@t>-24)&(P@t<-12.9)&(P[:,1]>-7.4); r.append((dict(zip(D.tolist(),A)),'hoechster Punkt',round(float((P[w]@n).max()),3)))
    print(k,'Punkte dicht',m.is_watertight,'Vol',round(m.volume,1),r)
