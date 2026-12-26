import sys; from kanal import *
for t in sys.argv[1:]:
    c=cq.Shape.importBrep('ms_%s.brep'%t); k,S,ok=bau(c,**VAR['z5']); k,S2,ok=bau(k.mirror('YZ'),**VAR['z5']); S+=S2; k=k.mirror('YZ'); k.exportBrep('kf_%s.brep'%t); print(t,round(c.Volume()),S,ok,len(k.Shells()),flush=True)
