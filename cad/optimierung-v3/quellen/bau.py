"""Druckkopf v3: Kabelkanal fuer den Frontluefter (Cowl, Hotend-Mount), breiterer Backplate-Kanal, Orbiter-Mount fuer kuerzere Schrauben.
Erzeugt je Teil ein SolidCraft-Skript.  python bau.py <Arbeitsordner>   Aufruf danach: solidcraft-cli run n/X.json --in <alt>.step --out n/X.step
Koordinaten wie im Druckkopf-Modell: x quer, y nach hinten, z nach oben, Laengen in mm."""
import json,sys
class T:
    def __init__(s): s.S=[]; s.n=0
    def pr(s,name,op,ebene,pts,a,b):
        """Prisma: Vieleck in der Ebene, von a bis b entlang der dritten Achse"""
        s.n+=1; o,x,y={'XY':([0,0,a],[1,0,0],[0,1,0]),'YZ':([a,0,0],[0,1,0],[0,0,1]),'XZ':([0,b,0],[1,0,0],[0,0,1])}[ebene]
        s.S+=[{'command':'sketch.create','params':{'plane':{'origin':o,'x_dir':x,'y_dir':y},'name':'Skizze '+name}},{'command':'sketch.line','params':{'points':[list(p) for p in pts],'closed':True}},{'command':'sketch.finish','params':{}},
              {'command':'solid.extrude','params':{'sketch':'Skizze '+name,'distance':round(b-a,4),'operation':op,'name':name}}]
    def zy(s,name,op,r,x,z,y0,y1): s.S.append({'command':'solid.cylinder','params':{'radius':r,'height':round(y1-y0,4),'base':[x,y0,z],'axis':'Y','operation':op,'name':name}})
    def ab(s,f): json.dump(s.S,open(f,'w'),indent=1)
YH=-27.0                                     # Ende der Rinne; dahinter faellt das Kabel im Mount auf Hoehe des Backplate-Kanals
def cowl():
    t=T()
    t.pr('Rinne Schiene','join','XY',[(-13.5,-43.19),(-12.5,-44.19),(-10.6,-42.29),(-10.6,YH),(-13.5,YH)],14.28,15.51)
    t.pr('Rinne Boden','join','XY',[(-11.0,-42.69),(-6.2,-37.89),(-6.2,YH),(-11.0,YH)],14.28,15.18)
    t.pr('Rinne Wand aussen','join','YZ',[(-42.2,15.0),(-40.5,16.7),(YH,16.7),(YH,15.0)],-11.4,-10.6)
    t.pr('Rinne Wand innen','join','YZ',[(-37.8,15.0),(-36.1,16.7),(YH,16.7),(YH,15.0)],-7.0,-6.2)
    for i,y in enumerate((-36.0,-30.6)):     # Nasen, die das Kabel in der Rinne halten
        t.pr('Nase aussen %d'%i,'join','XY',[(-10.8,y),(-10.6,y),(-10.1,y+.5),(-10.1,y+2.5),(-10.6,y+3),(-10.8,y+3)],16.1,16.7)
        t.pr('Nase innen %d'%i,'join','XY',[(-6.8,y),(-7.0,y),(-7.5,y+.5),(-7.5,y+2.5),(-7.0,y+3),(-6.8,y+3)],16.1,16.7)
    for x in(-12.5,12.5): t.zy('Freibohrung Orbiter-Schraube %g'%x,'cut',1.7,x,30.43,-53.19,-48.0)
    return t
def mount():
    t=T()
    t.pr('Kabelkanal','cut','XZ',[(-13.0,12.28),(-5.7,12.28),(-5.7,17.4),(-11.1,17.4),(-11.9,16.6),(-11.9,15.68),(-13.0,15.68)],-45,-19)
    # Boden ueber den Senkungen der Hotend-Schrauben (z bis 12,05) von 0,2 auf 1,25 mm verstaerkt; 1 mm Luft bleibt unter der Rinne
    t.pr('Kanalboden verstaerkt','join','YZ',[(-41.9,12.0),(-41.9,12.9),(-41.5,13.3),(-28.0,13.3),(-26.7,12.0)],-11.9,-5.5)
    t.pr('Kabeleinlauf vorn','cut','XZ',[(-13.0,11.0),(-9.4,11.0),(-7.5,12.9),(-13.0,12.9)],-45,-41.9)
    t.pr('Kabelauslauf hinten','cut','YZ',[(-21.67,12.9),(-21.67,12.28),(-20.17,10.78),(-19.5,10.78),(-19.5,12.9)],-11.9,-5.7)
    return t
def orbiter():
    t=T()
    for x in(-12.5,12.5): t.zy('Senkung %g'%x,'cut',2.95,x,30.43,-33.0,-20.5)
    return t
def back():
    t=T()                                    # vorher z 10,72 bis 13,22 = 2,5 mm
    t.pr('Kabelkanal breiter','cut','XZ',[(-25.5,8.2),(-24.39,8.2),(-23.29,9.3),(-9.36,9.3),(-8.36,8.3),(-7.5,8.3),(-7.5,14.3),(-23.59,14.3),(-24.39,15.1),(-25.5,15.1)],-16,-10.55)
    return t
if __name__=='__main__':
    for n,f in(('cowl',cowl),('mount',mount),('orbiter',orbiter),('back',back)): f().ab(sys.argv[1]+'/%s.json'%n)
