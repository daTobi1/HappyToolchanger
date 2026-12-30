import cadquery as cq
from OCP.BRepCheck import BRepCheck_Analyzer
s=cq.importers.importStep('Backplate_v3.step').val(); print(s.ShapeType(),len(s.Solids()),round(s.Volume(),2),BRepCheck_Analyzer(s.wrapped).IsValid())
# Kanal selbst ins gueltige Original schneiden (Masse aus optimierung-v3/quellen/bau.py)
o=cq.Shape.importBrep('../Backplate_eddy.brep'); k=cq.Workplane('XZ',origin=(0,-10.55,0)).polyline([(-25.5,8.2),(-24.39,8.2),(-23.29,9.3),(-9.36,9.3),(-8.36,8.3),(-7.5,8.3),(-7.5,14.3),(-23.59,14.3),(-24.39,15.1),(-25.5,15.1)]).close().extrude(5.45).val(); print(k.BoundingBox().ymin,k.BoundingBox().ymax)
n=o.cut(k); n=max(n.Solids(),key=lambda q:q.Volume()); print('eigener Schnitt',round(n.Volume(),2),BRepCheck_Analyzer(n.wrapped).IsValid()); cq.exporters.export(cq.Workplane(obj=n),'BPv3_basis.step')
