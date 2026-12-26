# Schersteifigkeit der Cowl-Seitenwaende: Voxel-FE, oben fest, Kraft seitlich an den unteren Beinen
import sys,numpy as np,vtk,scipy.sparse as S,scipy.sparse.linalg as SL,cadquery as cq
from vtk.util.numpy_support import vtk_to_numpy as N
def vox(f,h):
    s=cq.Shape.importBrep(f); p=s.toVtkPolyData(.05,.3,False); t=vtk.vtkTriangleFilter(); t.SetInputData(p); t.PassLinesOff(); t.PassVertsOff(); t.Update(); c=vtk.vtkCleanPolyData(); c.SetInputData(t.GetOutput()); c.SetTolerance(1e-5); c.Update()
    o=np.array([-28.,-55.5,-34.]); n=np.array([int(56/h[0]),int(40.5/h[1]),int(54/h[2])]); im=vtk.vtkImageData(); im.SetDimensions(*n); im.SetSpacing(*h); im.SetOrigin(*(o+np.array(h)/2)); im.AllocateScalars(vtk.VTK_UNSIGNED_CHAR,1); N(im.GetPointData().GetScalars())[:]=1
    q=vtk.vtkPolyDataToImageStencil(); q.SetInputData(c.GetOutput()); q.SetOutputSpacing(*h); q.SetOutputOrigin(*im.GetOrigin()); q.SetOutputWholeExtent(im.GetExtent()); w=vtk.vtkImageStencil(); w.SetInputData(im); w.SetStencilConnection(q.GetOutputPort()); w.SetBackgroundValue(0); w.Update()
    return N(w.GetOutput().GetPointData().GetScalars()).reshape(n[::-1]).transpose(2,1,0)>0,o
def ke(h,E=2000.,nu=.35):
    l=E*nu/(1+nu)/(1-2*nu); g=E/2/(1+nu); D=np.diag([2*g]*3+[g]*3).astype(float); D[:3,:3]+=l; c=np.array([[0,0,0],[1,0,0],[1,1,0],[0,1,0],[0,0,1],[1,0,1],[1,1,1],[0,1,1]])*2-1; K=np.zeros((24,24)); a=1/3**.5; Bs=[]
    for q in np.array(np.meshgrid([-a,a],[-a,a],[-a,a])).reshape(3,-1).T:
        d=np.stack([c[:,i]*np.prod([1+c[:,j]*q[j] for j in range(3) if j!=i],0)/8*2/h[i] for i in range(3)]); B=np.zeros((6,33))
        for i in range(3): B[i,i:24:3]=d[i]
        B[3,0:24:3]=d[1];B[3,1:24:3]=d[0];B[4,1:24:3]=d[2];B[4,2:24:3]=d[1];B[5,0:24:3]=d[2];B[5,2:24:3]=d[0]
        for i in range(3): B[i,24+i]=-2*q[i]*2/h[i]
        B[3,24]=-2*q[1]*2/h[1];B[3,28]=0;B[3,25]=-2*q[0]*2/h[0];B[4,25]=-2*q[2]*2/h[2];B[4,26]=-2*q[1]*2/h[1];B[5,24]=-2*q[2]*2/h[2];B[5,26]=-2*q[0]*2/h[0]; Bs.append(B)
    # inkompatible Moden (Wilson): gleiche Eigenfunktionen je Richtung
    KK=np.zeros((33,33)); v=np.prod(h)/8
    for q,B in zip(np.array(np.meshgrid([-a,a],[-a,a],[-a,a])).reshape(3,-1).T,Bs):
        C=np.zeros((6,9))
        for m in range(3):
            g_=-2*q[m]*2/h[m]; 
            for i in range(3):
                if m==i: C[i,3*m+i]=g_
            if m==0: C[3,3*m+1]=g_;C[5,3*m+2]=g_
            if m==1: C[3,3*m+0]=g_;C[4,3*m+2]=g_
            if m==2: C[4,3*m+1]=g_;C[5,3*m+0]=g_
        B=np.c_[B[:,:24],C]; KK+=B.T@D@B*v
    return KK[:24,:24]-KK[:24,24:]@np.linalg.solve(KK[24:,24:],KK[24:,:24])
def lauf(f,h=(.5,1.,1.)):
    M,o=vox(f,h); I=np.argwhere(M); n=np.array(M.shape)+1; id=lambda a:(a[:,0]*n[1]+a[:,1])*n[2]+a[:,2]; c=np.array([[0,0,0],[1,0,0],[1,1,0],[0,1,0],[0,0,1],[1,0,1],[1,1,1],[0,1,1]]); G=np.stack([id(I+k) for k in c],1); u,inv=np.unique(G,return_inverse=True); G=inv.reshape(G.shape); X=np.stack([u//(n[1]*n[2]),u//n[2]%n[1],u%n[2]],1)*np.array(h)+o
    e=(G[:,:,None]*3+np.arange(3)).reshape(len(G),24); K=ke(h); A=S.csr_matrix((np.tile(K.ravel(),len(G)),(np.repeat(e,24,1).ravel(),np.tile(e,(1,24)).ravel())),(3*len(u),)*2)
    nc,lb=S.csgraph.connected_components(A); big=lb==np.bincount(lb).argmax(); fest=np.repeat((X[:,2]>17)&(X[:,1]>-45),3)|~big; fr=~fest; F=np.zeros(3*len(u)); b=np.where((X[:,2]<-32)&(np.abs(X[:,0])>16)&big[::3])[0]; F[3*b]=10/len(b)
    J=1/A.diagonal()[fr]; x=np.zeros(3*len(u)); B_=A[fr][:,fr]; lu=SL.splu(B_.tocsc(),permc_spec='MMD_AT_PLUS_A',diag_pivot_thresh=0,options=dict(SymmetricMode=True)); y=lu.solve(F[fr]); inf=0; x[fr]=y; print(f,'Elemente',len(I),'Verschiebung unten bei 10 N seitlich: %.3f mm'%x[3*b].mean(),'inf',inf,flush=True)
if __name__=="__main__":
    for f in sys.argv[1:]: lauf(f)
