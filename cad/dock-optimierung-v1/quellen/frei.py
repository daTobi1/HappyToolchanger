# groesster Abstand jeder neuen Schicht-Flaeche zum Material der Schicht darunter (0,2 mm Schichten); Bruecke, wenn beidseitig Halt
import cadquery as cq,numpy as np,sys
from scipy import ndimage as nd
from vtk.util.numpy_support import vtk_to_numpy as N, numpy_to_vtk
import vtk
s=cq.Shape.importBrep(sys.argv[1]+'.brep'); H=.1; LY=.2
if len(sys.argv)>2 and sys.argv[2]=='z': s=s.rotate(cq.Vector(0,0,0),cq.Vector(1,0,0),90)
SYM=len(sys.argv)<4
p=s.toVtkPolyData(.02,.2,False); t=vtk.vtkTriangleFilter(); t.SetInputData(p); t.PassLinesOff(); t.PassVertsOff(); c=vtk.vtkCleanPolyData(); c.SetInputConnection(t.GetOutputPort()); c.Update()
b=s.BoundingBox(); nx,nz=int(b.xlen/(2 if SYM else 1)/H)+3,int(b.zlen/H)+4; ny=int(round(b.ylen/LY))
im=vtk.vtkImageData(); im.SetSpacing(H,LY,H); im.SetOrigin(b.xmin-.1+.013,b.ymin+LY/2,b.zmin-.15+.017); im.SetDimensions(nx,ny,nz); im.AllocateScalars(vtk.VTK_UNSIGNED_CHAR,1); N(im.GetPointData().GetScalars())[:]=1
st=vtk.vtkPolyDataToImageStencil(); st.SetInputData(c.GetOutput()); st.SetOutputOrigin(im.GetOrigin()); st.SetOutputSpacing(im.GetSpacing()); st.SetOutputWholeExtent(im.GetExtent()); q=vtk.vtkImageStencil(); q.SetInputData(im); q.SetStencilConnection(st.GetOutputPort()); q.SetBackgroundValue(0); q.Update()
M=N(q.GetOutput().GetPointData().GetScalars()).reshape(nz,ny,nx).astype(bool); R=[]
for j in range(1,ny):
    a,u=M[:,j],M[:,j-1]; n=a&~u
    if not n.any(): continue
    d=nd.distance_transform_edt(~u)*H; l,k=nd.label(a&(d>.35))
    for i in range(1,k+1):
        g=l==i
        if g.sum()*H*H<.6: continue
        z,x=np.where(g); gg=nd.binary_dilation(g,iterations=5)&u&a; _,tr=nd.label(nd.binary_dilation(gg,iterations=1)); R.append((d[g].max(),j*LY,g.sum()*H*H,x.min()*H+im.GetOrigin()[0],x.max()*H+im.GetOrigin()[0],z.min()*H+im.GetOrigin()[2],z.max()*H+im.GetOrigin()[2],tr))
for r in sorted(R,reverse=True)[:22]: print('Abstand zum Halt %.1f mm  Hoehe %.1f  Flaeche %.1f mm2  x %.1f..%.1f z %.1f..%.1f  Haltestellen %d'%r)
