# Cowl mit geschlossener Front fuer die HEUTIGEN Hotend-Mounts: Ringkanal um den Duesenversatz nach hinten geschoben
from glatt2 import *
DY={'0':.6,'1':1.1}
def ringalt(d): return dict(RING,yh=RING.get('yh',-49.5)+d,fang=RING['fang']+d)
if __name__=='__main__':
    for t in sys.argv[1:]:
        import glatt2; glatt2.bruecke3=bruecke   # gleiche Form wie v1
        c=cq.Shape.importBrep('kf_%s.brep'%t); k,S,voll=bau_glatt(c,ring=ringalt(DY['0' if t=='0' else '1'])); 
        for s in(1,-1): k=k.fuse(sp(bx(19.85,20.65,-49.3,-42.6,-26.4,-25.52),s))   # Druckhilfe: traegt die freien Enden der Leitstege, so werden sie zur Bruecke (kann drin bleiben)
        k=max(k.clean().Solids(),key=lambda q:q.Volume()); k.exportBrep('ka_%s.brep'%t); print(t,S,'Schalen',len(k.Shells()),BRepCheck_Analyzer(k.wrapped).IsValid(),flush=True)
