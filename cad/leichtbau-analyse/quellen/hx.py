import cadquery as cq,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from gew import vox
D='/home/user/happytoolchanger/cad/leichtbau-analyse/'
m=cq.Shape.importBrep('lh_e.brep'); cq.exporters.export(cq.Workplane(obj=m),D+'SHT36_Halter_leicht.step'); cq.exporters.export(cq.Workplane(obj=m),D+'SHT36_Halter_leicht.stl',tolerance=.02,angularTolerance=.2)
f,a=plt.subplots(1,2,figsize=(10,5.6))
for k,(n,t) in enumerate((('n_tlA_2','heute: 6,9 g gedruckt'),('lh_e','leicht: 5,9 g gedruckt'))):
    s=cq.Shape.importBrep(n+'.brep'); b=s.BoundingBox(); M=vox(s,.2); S=M.sum(1)*.2; a[k].imshow(np.ma.masked_equal(S,0).T,origin='lower',extent=[b.xmin-.4,b.xmin-.4+M.shape[0]*.2,b.zmin-.4,b.zmin-.4+M.shape[2]*.2],cmap='viridis',vmin=0,vmax=10); a[k].set_title(t); a[k].set_xlabel('x mm'); a[k].set_ylabel('z mm')
f.suptitle('SHT36-Halter von hinten gesehen, Farbe = Dicke'); f.tight_layout(); f.savefig(D+'SHT36_Halter_leicht.png',dpi=90)
