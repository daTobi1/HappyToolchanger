# Zapfen am Haltewinkel in Drucklage (y nach oben): groesster freier Ueberstand je 0,2-mm-Schicht
import cadquery as cq,numpy as np,sys
from scipy import ndimage as nd
from dock1 import bx,PT
for n in sys.argv[1:]:
    s=cq.Shape.importBrep(n+'.brep').intersect(bx(14.5,23.5,-45,-33.5,PT-2.5,PT+3)); h=.05; xs=np.arange(14.5,23.5,h); zs=np.arange(PT-2.5,PT+3,h); r=[]; prev=None
    for y in np.arange(-44.9,-33.6,.2):
        f=s.intersect(bx(14,24,y-.01,y+.01,PT-3,PT+4))
        M=np.zeros((len(xs),len(zs)),bool)
        if f.Volume()>1e-6:
            from OCP.BRepClass3d import BRepClass3d_SolidClassifier
            from OCP.gp import gp_Pnt
            from OCP.TopAbs import TopAbs_IN
            b=f.BoundingBox(); i0,i1=np.searchsorted(xs,[b.xmin-h,b.xmax+h]); j0,j1=np.searchsorted(zs,[b.zmin-h,b.zmax+h])
            for sol in f.Solids():
                c=BRepClass3d_SolidClassifier(sol.wrapped)
                for i in range(i0,min(i1,len(xs))):
                    for j in range(j0,min(j1,len(zs))):
                        c.Perform(gp_Pnt(float(xs[i]),float(y),float(zs[j])),1e-6); M[i,j]|=c.State()==TopAbs_IN
        if prev is not None and M.any():
            d=nd.distance_transform_edt(~prev)*h if prev.any() else np.full(M.shape,9.); new=M&~prev
            if new.any(): r.append((d[new].max(),y,new.sum()*h*h))
        prev=M
    r.sort(reverse=True); print(n,'groesster Ueberstand je Schicht:',['%.2f mm bei y %.1f (%.2f mm2)'%q for q in r[:4]])
