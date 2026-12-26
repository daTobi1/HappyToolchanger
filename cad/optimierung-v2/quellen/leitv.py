# Leitbleche im vorderen Ringkanal: drehen die Luft aus den Seiten zum Schlitz hin und stuetzen beim Druck Rueckwand und Schlitzkante
from glattalt import *
def bleche(d,X=(4.0,7.6),t=.8,hub=1.7,y0=-52.2):
    yh=-49.5+d; r=[]
    for x in X:
        P=[(x+hub-t/2,y0),(x+hub+t/2,y0),(x+t/2,y0+hub+.1),(x+t/2,yh-.02),(x-t/2,yh-.02),(x-t/2,y0+hub-.1)]
        for s in(1,-1): r.append(sp(pl(P,-32.95,-28.3),s))
    return r
if __name__=='__main__':
    for a in sys.argv[1:]:
        t,aus=a.split(':'); d=DY['0' if t=='0' else '1']; k=cq.Shape.importBrep('ka_%s.brep'%t); v0=k.Volume()
        for q in bleche(d): k=k.fuse(q)
        k=k.clean(); S=k.Solids(); k=max(S,key=lambda q:q.Volume()); k.exportBrep(aus+'.brep'); print(t,len(S),round(v0),round(k.Volume()),BRepCheck_Analyzer(k.wrapped).IsValid(),flush=True)
