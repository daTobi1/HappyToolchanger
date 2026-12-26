# Montageweg des Luefters (30x30x10, um x gekippt) von hinten: Rastersuche in y,z,Winkel
import cadquery as cq,numpy as np,sys,vtk; from collections import deque
from vtk.util.numpy_support import vtk_to_numpy as N
from scipy.ndimage import distance_transform_edt
H=.2; Y0,Z0=-56.,-36.; NY,NZ=int(56/H),int(75/H)
def proj(s,xm=15.02):
    p=s.toVtkPolyData(.03,.2,False); t=vtk.vtkTriangleFilter(); t.SetInputData(p); t.PassLinesOff(); t.PassVertsOff(); t.Update(); c=vtk.vtkCleanPolyData(); c.SetInputData(t.GetOutput()); c.Update()
    nx=int(2*xm/.2); im=vtk.vtkImageData(); im.SetDimensions(nx,NY,NZ); im.SetSpacing(.2,H,H); im.SetOrigin(-xm+.1,Y0+H/2,Z0+H/2); im.AllocateScalars(vtk.VTK_UNSIGNED_CHAR,1); N(im.GetPointData().GetScalars())[:]=1
    q=vtk.vtkPolyDataToImageStencil(); q.SetInputData(c.GetOutput()); q.SetOutputSpacing(.2,H,H); q.SetOutputOrigin(*im.GetOrigin()); q.SetOutputWholeExtent(im.GetExtent()); w=vtk.vtkImageStencil(); w.SetInputData(im); w.SetStencilConnection(q.GetOutputPort()); w.SetBackgroundValue(0); w.Update()
    return (N(w.GetOutput().GetPointData().GetScalars()).reshape(NZ,NY,nx)>0).any(2).T   # [y,z]
def suche(O,ziel=(-49.2,-.5),b=(9.9,29.9),stufe=2,tol=0.):
    ob=np.argwhere(O)*H+np.array([Y0,Z0])+H/2; from scipy.signal import fftconvolve
    W=np.arange(-100,101,stufe); fr=[]
    for a in W:
        r=np.radians(a); c,s=np.cos(r),np.sin(r); m=int(17/H); g=np.arange(-m,m+1)*H; gy,gz=np.meshgrid(g,g,indexing='ij'); u=c*gy+s*gz; v=-s*gy+c*gz
        K=((np.abs(u)<b[0]/2-H/2+1e-9)&(np.abs(v)<b[1]/2-H/2+1e-9)).astype(np.float32); fr.append(fftconvolve(np.pad(O.astype(np.float32),m),K,mode='same')[m:-m,m:-m]<.5)
    fr=np.array(fr); i0=int(np.argmin(abs(W))); s=(i0,int((ziel[0]-Y0)/H),int((ziel[1]-Z0)/H))
    if not fr[s]:
        c=np.argwhere(fr[i0,s[1]-2:s[1]+3,s[2]-3:s[2]+4]); 
        if len(c)==0: return 'Ziel belegt',None
        s=(i0,s[1]-2+c[0][0],s[2]-3+c[0][1])
    P={s:None}; Q=deque([s])
    while Q:
        q=Q.popleft(); y=q[1]*H+Y0
        if y>-12:
            w=[];
            while q: w.append((int(W[q[0]]),round(q[1]*H+Y0,1),round(q[2]*H+Z0,1))); q=P[q]
            return 'frei',w[::-1]
        for d in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
            n=(q[0]+d[0],q[1]+d[1],q[2]+d[2])
            if 0<=n[0]<len(W) and 0<=n[1]<NY and 0<=n[2]<NZ and n not in P and fr[n]: P[n]=q; Q.append(n)
    return 'versperrt, erreichte Zustaende %d'%len(P),sorted({(int(W[p[0]])) for p in P})
