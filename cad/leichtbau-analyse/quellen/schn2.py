import cadquery as cq,numpy as np,vtk,sys,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from vtk.util.numpy_support import vtk_to_numpy as N
O=np.array([-29.,-56.,-36.]); L=np.array([58.,74.,72.])
def vox(s,h):
    p=s.toVtkPolyData(.05,.3,False); t=vtk.vtkTriangleFilter(); t.SetInputData(p); t.PassLinesOff(); t.PassVertsOff(); t.Update(); c=vtk.vtkCleanPolyData(); c.SetInputData(t.GetOutput()); c.SetTolerance(1e-5); c.Update()
    n=(L/h).astype(int); im=vtk.vtkImageData(); im.SetDimensions(*n); im.SetSpacing(h,h,h); im.SetOrigin(*(O+h/2)); im.AllocateScalars(vtk.VTK_UNSIGNED_CHAR,1); N(im.GetPointData().GetScalars())[:]=1
    q=vtk.vtkPolyDataToImageStencil(); q.SetInputData(c.GetOutput()); q.SetOutputSpacing(h,h,h); q.SetOutputOrigin(*im.GetOrigin()); q.SetOutputWholeExtent(im.GetExtent()); w=vtk.vtkImageStencil(); w.SetInputData(im); w.SetStencilConnection(q.GetOutputPort()); w.SetBackgroundValue(0); w.Update()
    return N(w.GetOutput().GetPointData().GetScalars()).reshape(n[::-1]).transpose(2,1,0)>0
def teile(namen,h):
    A=None
    for i,nm in enumerate(namen):
        s=cq.Shape.importBrep(nm+'.brep'); M=np.zeros((L/h).astype(int),bool)
        for q in s.Solids(): M|=vox(q,h)
        A=np.zeros(M.shape,np.uint8) if A is None else A; A[M&(A==0)]=i+1
    return A
if __name__=='__main__':
    h=.4; nm=sys.argv[2].split(','); A=teile(nm,h); ax=int(sys.argv[3]); pos=[float(x) for x in sys.argv[4].split(',')]
    f,a=plt.subplots(1,len(pos),figsize=(5*len(pos),5.5)); a=np.atleast_1d(a); o=[i for i in range(3) if i!=ax]; cm=plt.get_cmap('tab10',10)
    for k,p in enumerate(pos):
        i=int((p-O[ax])/h); S=np.take(A,i,ax); a[k].imshow(np.ma.masked_equal(S,0).T,origin='lower',extent=[O[o[0]],O[o[0]]+L[o[0]],O[o[1]],O[o[1]]+L[o[1]]],cmap=cm,vmin=0,vmax=10,interpolation='nearest'); a[k].set_title('%s=%.1f'%('xyz'[ax],p)); a[k].set_xlabel('xyz'[o[0]]); a[k].set_ylabel('xyz'[o[1]]); a[k].grid(alpha=.3)
    f.suptitle(' '.join('%d=%s'%(i+1,n) for i,n in enumerate(nm))); f.tight_layout(); f.savefig(sys.argv[1],dpi=70)
