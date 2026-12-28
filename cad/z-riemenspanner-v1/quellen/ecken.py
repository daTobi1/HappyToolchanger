"""Umgebung: Halter in allen vier Ecken gegen alle Nachbarteile, Schlitten ueber den ganzen Weg"""
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from zspanner import *; from c import load
R=load(sys.argv[1]); g=gehaeuse().val(); s=schlitten().val()
W=g.fuse(*[s.translate(cq.Vector(0,0,h)) for h in (-AB,0,AUF)])
rol=[(b[0]+b[3])/2 for n,b,_ in R if '/Z Idlers/GT2 20T Idler 9mm' in n]
for n,b,_ in R:
    if '/Z Idlers/GT2 20T Idler 9mm' not in n: continue
    x,y,z=[(b[i]+b[i+3])/2 for i in range(3)]; re=x>sum(rol)/len(rol)
    k=W.translate(cq.Vector(-XA,-YA,-ZA)); k=k.rotate(cq.Vector(0,0,0),cq.Vector(0,0,1),180) if re else k; k=k.translate(cq.Vector(x,y,z))
    B=k.BoundingBox(); B=(B.xmin,B.ymin,B.zmin,B.xmax,B.ymax,B.zmax); hit=[];cnt=0
    for m,c,q in R:
        if '/Z Idlers/' in m or 'GT2 20T Idler' in m or 'Z Belt' in m or not all(c[j]<B[j+3]+.5 and c[j+3]>B[j]-.5 for j in range(3)): continue
        cnt+=1; v=k.intersect(cq.Shape.cast(q)).Volume()
        if v>.01: hit.append((m[25:],[round(t,1) for t in c],round(v,2)))
    print('rechts' if re else 'links',[round(t,2) for t in (x,y,z)],cnt,'Nachbarn, Ueberschneidung:',hit)
