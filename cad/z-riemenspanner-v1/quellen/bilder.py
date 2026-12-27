import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from zspanner import *; from c import load; from ren import *
R=load(); S=lambda i:cq.Shape.cast(R[i][2]); O='/tmp/w/'
g,s=gehaeuse().val(),schlitten().val(); N=normteile()
box=cq.Workplane().box(80,75,90).translate((-108,-52,440)).val()
al=(.7,.7,.73); st=(.55,.57,.62)
E=[(g,(.2,.5,.8)),(s,(.92,.45,.15)),(S(216),(.85,.83,.6)),(S(272).intersect(box),(.15,.15,.15))]+[(S(i).intersect(box),al) for i in (310,316,409)]+[(w.val(),(.15,.6,.3) if 'mutter' in k else st) for k,w in N.items()]
sch=lambda c:[x for k,f in E for x in actor(k.intersect(c),f)]
hx=cq.Workplane().box(100,100,200).translate((XA-50,-52,440)).val(); hy=cq.Workplane().box(200,100,200).translate((-100,YA+50,440)).val()
A=[x for k,c in E for x in actor(k,c)]
f=(-100,-46,450)
shot(O+'Spanner_Einbau.png',[(A,(.75,.55,.5),f,34,'Einbau, Blick von innen'),(A,(.45,.3,1.1),f,34,'von oben: Mutter M4, SW 7')],(1800,1000))
shot(O+'Spanner_Schnitt.png',[(sch(hx),(1,0,0),f,34,'Schnitt durch die Rollenachse'),(sch(hy),(0,-1,0),f,34,'Schnitt quer zur Rolle')],(1800,1000))
T=cq.Vector
ex=[(g,(0,0,14),(.2,.5,.8)),(s,(0,0,-26),(.92,.45,.15)),(S(216),(0,0,-66),(.85,.83,.6)),(N['Stift_5x28'].val(),(0,38,-26),st),(N['Stoppmutter_M4'].val(),(0,0,38),(.15,.6,.3)),(N['M4'].val(),(0,0,-42),st),(N['Scheibe_M4'].val(),(0,0,30),st),(N['M5x16'].val(),(26,0,14),st)]
X=[x for k,v,c in ex for x in actor(k.translate(T(*v)),c)]
shot(O+'Spanner_Explosion.png',[(X,(.8,.45,.35),(-100,-42,433),76,'Teile'),(X,(.8,.45,-.55),(-100,-42,433),76,'von unten')],(1700,1100))
