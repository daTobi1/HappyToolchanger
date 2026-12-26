# Leichter SHT36-Halter: Sehne bis auf einen Zugsteg und (optional) Innenrand des Bogens weg, Schraubaugen bleiben
import cadquery as cq,sys,numpy as np
from OCP.BRepCheck import BRepCheck_Analyzer
C=(-6.23,53.3); AUG=[(-25.3,42.2),(12.7,64.2)]; RA=4.6; a=np.array([-28.7,37.1]); e=np.array([.923,.384]); n=np.array([-.384,.923])
def bau(RI,d0,d1,out):
    s=cq.Shape.importBrep('n_tlA_2.brep')
    w=cq.Workplane('XZ').workplane(offset=-5.6).center(*C).circle(RI).extrude(5.6)
    for q in AUG: w=w.cut(cq.Workplane('XZ').workplane(offset=-6).center(*q).circle(RA).extrude(7))
    if d1>d0:
        P=[a+e*-5+n*d0,a+e*60+n*d0,a+e*60+n*d1,a+e*-5+n*d1]; w=w.cut(cq.Workplane('XZ').workplane(offset=-6).polyline([tuple(p) for p in P]).close().extrude(7))
    m=s.cut(w.val()); print(out,'Volumen %.2f -> %.2f cm3'%(s.Volume()/1000,m.Volume()/1000),'gueltig',BRepCheck_Analyzer(m.wrapped).IsValid(),'Solids',len(m.Solids())); m.exportBrep(out+'.brep')
if __name__=='__main__':
    bau(18.4,-1,3.2,'lh_e')
