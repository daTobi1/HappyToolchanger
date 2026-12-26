import cadquery as cq,numpy as np,sys
from gew import vox,gedruckt
from scipy import ndimage as ND
for f in sys.argv[1:]:
    for i,s in enumerate(cq.Shape.importBrep(f+'.brep').Solids()):
        r=[gedruckt(s,fuell=q)[1] for q in(.4,.25,.15)]; print(f,i,'voll %.1f g, gedruckt 40%%/25%%/15%% Fuellung: %.1f / %.1f / %.1f g'%(s.Volume()*1.05e-3,*r),flush=True)
