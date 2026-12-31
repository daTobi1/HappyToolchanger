import sys; a=sys.argv[1:]; sys.argv=['x','nix']
src=open('rast_aus.py',encoding='utf-8').read(); exec(src[:src.index("S=lambda n:")])
"""Probestueck: linke Haelfte des Rahmens mit beiden Taschen, Drucklage ab z=9 (gleiches Schichtraster wie im Dock)"""
k=cq.Shape.importBrep('mit.brep'); X=float(a[0]); b=cq.Solid.makeBox(X+38,-55.03+61.03,88,V(-38,-61.03,-48))
q=k.intersect(b).cut(cq.Solid.makeCylinder(2,9,V(-19.7,-62,0),V(0,1,0))); # Loch: nur mit Loch in der Schicht legt Orca die Decke wie im ganzen Dock
T=q.Solids(); print([round(t.Volume(),1) for t in T]); s=max(T,key=lambda t:t.Volume()); U=zu(bett(kipp(netz(s))),'Probe'); schreib(U,'neu/%s.stl'%a[1]); q=U.reshape(-1,3); print((q.max(0)-q.min(0)).round(2))
