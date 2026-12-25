import cadquery as cq,sys
L=lambda n:cq.Shape.importBrep(n+'.brep'); V=cq.Vector; t,v=sys.argv[1:3]
for c in('kf_','kh_'):
    k=L(c+t)
    for n in('o_hot','p_mount'): q=L(n+v); print(c+t,n+v,[(d,round(q.translate(V(0,d,0)).intersect(k).Volume(),2)) for d in(0,.5,2,5,10,16,24,32)],flush=True)
