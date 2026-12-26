# Gewicht der Druckkopf-Teile: Volumen und Abschaetzung wie gedruckt (4 Waende 1,8 mm, Boden/Deckel, 40 % Fuellung) ueber Voxel-Erosion
import cadquery as cq,numpy as np,vtk,sys
from vtk.util.numpy_support import vtk_to_numpy as N
from scipy import ndimage as ND
def vox(s,h=.3):
    p=s.toVtkPolyData(.05,.3,False); t=vtk.vtkTriangleFilter(); t.SetInputData(p); t.PassLinesOff(); t.PassVertsOff(); t.Update(); c=vtk.vtkCleanPolyData(); c.SetInputData(t.GetOutput()); c.SetTolerance(1e-5); c.Update()
    b=s.BoundingBox(); o=np.array([b.xmin,b.ymin,b.zmin])-2*h; n=(np.array([b.xlen,b.ylen,b.zlen])/h).astype(int)+5; im=vtk.vtkImageData(); im.SetDimensions(*n); im.SetSpacing(h,h,h); im.SetOrigin(*o); im.AllocateScalars(vtk.VTK_UNSIGNED_CHAR,1); N(im.GetPointData().GetScalars())[:]=1
    q=vtk.vtkPolyDataToImageStencil(); q.SetInputData(c.GetOutput()); q.SetOutputSpacing(h,h,h); q.SetOutputOrigin(*o); q.SetOutputWholeExtent(im.GetExtent()); w=vtk.vtkImageStencil(); w.SetInputData(im); w.SetStencilConnection(q.GetOutputPort()); w.SetBackgroundValue(0); w.Update()
    return N(w.GetOutput().GetPointData().GetScalars()).reshape(n[::-1]).transpose(2,1,0)>0
def gedruckt(s,wand=1.8,fuell=.4,rho=1.05,h=.3):
    M=vox(s,h); d=ND.distance_transform_edt(M)*h; kern=(d>wand).sum()*h**3; v=M.sum()*h**3; return v, (v-kern+fuell*kern)*rho/1000, kern/v
if __name__=='__main__':
    tot=0
    for n,t in [l.split('|') for l in open(sys.argv[1]).read().strip().split('\n')]:
        try: s=cq.Shape.importBrep(n+'.brep')
        except Exception as e: print(t,'fehlt'); continue
        v,g,k=gedruckt(s); print('%-34s Volumen %6.1f cm3  voll %5.1f g  gedruckt etwa %5.1f g  Kernanteil %2.0f%%'%(t,s.Volume()/1000,s.Volume()*1.05/1000,g,100*k),flush=True); tot+=g
    print('Summe gedruckt etwa %.1f g'%tot)
