# Zugang fuer den Schluessel am ganzen Drucker pruefen: Linie vom Schraubenkopf schraeg nach hinten oben gegen alle Teile (Huellquader)
import json,math,sys
for sz in(350,250):
    P=json.load(open('out/parts%d.json'%sz))
    R=[(g,b) for g,n,b in P if n=='Dock Rahmen']
    for w in(0,10,15,20,25):
        tr={}
        for g,b in R:
            ox,oy,oz=b[0]+25.46,b[1]+70.03,b[2]+36.45
            for sx in(-19.5,19.5):
                for i in range(0,150):   # 150 mm Schluessel
                    p=(ox+sx,oy-63.2+math.sin(math.radians(w))*i,oz-23.4+math.cos(math.radians(w))*i)
                    for g2,n2,b2 in P:
                        if g2==g: continue
                        if all(b2[k]-3<=p[k]<=b2[k+3]+3 for k in range(3)):
                            key=(g2[:22],n2[:28]); tr.setdefault(key,[i,set()]); tr[key][1].add(g)
        print(sz,'Winkel',w,'Grad:',[(k,v[0],len(v[1])) for k,v in sorted(tr.items(),key=lambda q:q[1][0])][:7])
