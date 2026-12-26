# Ueberhaenge in Drucklage (Vorderseite auf dem Bett, +y nach oben): Flaechen steiler als GRENZ Grad ueberhaengend, nach Ort gruppiert
import cadquery as cq,numpy as np,sys
from scipy.cluster.hierarchy import fcluster,linkage
from vtk.util.numpy_support import vtk_to_numpy as N
import vtk
up=np.array([float(v) for v in sys.argv[2].split(',')]); GR=45.
s=cq.Shape.importBrep(sys.argv[1]+'.brep'); p=s.toVtkPolyData(.01,.1,True); t=vtk.vtkTriangleFilter(); t.SetInputData(p); t.PassLinesOff(); t.PassVertsOff(); t.Update(); o=t.GetOutput()
P=N(o.GetPoints().GetData()).astype(float); T=N(o.GetPolys().GetConnectivityArray()).reshape(-1,3); a,b,c=P[T[:,0]],P[T[:,1]],P[T[:,2]]; n=np.cross(b-a,c-a); A=np.linalg.norm(n,axis=1)/2; ok=A>1e-9; n=n[ok]/(2*A[ok,None]); A=A[ok]; C=((a+b+c)/3)[ok]
# Normalen nach aussen? pruefen ueber Volumenvorzeichen
if (np.einsum('ij,ij->i',C,n)*A).sum()<0: n=-n
h=C@up; d=-(n@up); bett=h<h.min()+.25
w=np.degrees(np.arcsin(np.clip(d,-1,1)))   # 90 = waagerechte Decke, 45 = 45-Grad-Ueberhang
schr=(w>GR+1)&(w<89)&~bett; flach=(w>=89)&~bett
print(sys.argv[1],'schraege Ueberhaenge ueber %g Grad: %.1f mm2, flache Decken (Bruecken): %.1f mm2'%(GR,A[schr].sum(),A[flach].sum()))
for nm,q in(('schraeg',schr),('flach',flach)):
    if q.sum()<2: continue
    L=fcluster(linkage(C[q],'single'),1.5,'distance') if q.sum()<6000 else np.zeros(q.sum(),int); R=[]
    for i in np.unique(L):
        k=L==i; cc=C[q][k]; R.append((A[q][k].sum(),cc.min(0),cc.max(0),w[q][k].max()))
    for r in sorted(R,key=lambda r:-r[0])[:14]:
        if r[0]>.8: print('  %s %.1f mm2  x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f  bis %.0f Grad'%(nm,r[0],r[1][0],r[2][0],r[1][1],r[2][1],r[1][2],r[2][2],r[3]))
