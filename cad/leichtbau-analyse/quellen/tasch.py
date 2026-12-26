# Wo darf im Hotend-Mount von oben eine Tasche hin? Karte: tiefste erlaubte Taschensohle je (x,y) bei WAND mm Restwand ueberall
import cadquery as cq,numpy as np,sys,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy import ndimage as ND
from gew import vox
h=.25; WAND=2.0
s=cq.Shape.importBrep('n_spacerA.brep').Solids()[0]; b=s.BoundingBox(); M=vox(s,h); o=np.array([b.xmin,b.ymin,b.zmin])-2*h
zt=int(round((27.0-o[2])/h)); print('Deckflaeche-Anteil bei z=26.9:',M[:,:,zt-1].mean(), 'bei 27.1:',M[:,:,zt+1].mean())
Mp=M.copy(); Mp[:,:,zt:]=True   # oben offen: Deckflaeche zaehlt nicht als Wand
d=ND.distance_transform_edt(Mp)*h; ok=d>=WAND
# von oben nach unten: wie tief bleibt ok durchgehend
tief=np.zeros(M.shape[:2]); run=np.ones(M.shape[:2],bool)
for k in range(zt-1,-1,-1):
    run&=ok[:,:,k]&M[:,:,k]; tief[run]+=h
np.save('tasch_tief.npy',tief); np.save('tasch_o.npy',o)
ext=[o[0],o[0]+M.shape[0]*h,o[1],o[1]+M.shape[1]*h]
plt.figure(figsize=(11,5.5)); plt.imshow(tief.T,origin='lower',extent=ext,cmap='viridis'); plt.colorbar(label='moegliche Taschentiefe mm'); plt.grid(alpha=.3); plt.xticks(range(-28,29,4)); plt.yticks(range(-44,-19,2)); plt.savefig('tasch.png',dpi=80)
print('moegliches Taschenvolumen cm3: %.2f'%(tief.sum()*h*h/1000),'davon Tiefe>3mm: %.2f'%(tief[tief>3].sum()*h*h/1000))
