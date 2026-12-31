import re,cv2,numpy as np,sys
C={'Bridge':(200,80,0),'Internal Bridge':(200,0,200),'Overhang wall':(0,0,230),'Top surface':(0,150,0),'Outer wall':(0,130,255),'Inner wall':(120,190,255),'Internal solid infill':(150,150,150)}
def lies(f):
    L=[];x=y=z=0;ty=''
    for l in open(f,encoding='utf-8',errors='ignore'):
        if l.startswith(';TYPE:'): ty=l[6:].strip()
        elif l.startswith(';Z:'): z=float(l[3:])
        elif l.startswith('G1 '):
            d={c[0]:float(c[1:]) for c in l.split(';')[0].split()[1:] if c[0] in 'XYE' and len(c)>1}; a,b=d.get('X',x),d.get('Y',y)
            if d.get('E',0)>0 and('X' in d or 'Y' in d): L.append((z,x,y,a,b,ty))
            x,y=a,b
    return L
def karte(L,Z,box,sc=11):
    X0,X1,Y0,Y1=box; o=[]
    for z in Z:
        I=np.full((int((Y1-Y0)*sc),int((X1-X0)*sc),3),255,np.uint8); p=lambda x,y:(int((x-X0)*sc),int((Y1-y)*sc))
        for a in L:
            if abs(a[0]-z)<.01 and Y0-9<a[2]<Y1+9: cv2.line(I,p(a[1],a[2]),p(a[3],a[4]),C.get(a[5],(200,200,200)),2,cv2.LINE_AA)
        cv2.putText(I,'z=%.1f'%z,(8,25),0,.9,(0,0,0),2); o+=[I,np.zeros((I.shape[0],4,3),np.uint8)]
    return np.hstack(o)
if __name__=='__main__':
    L={n:lies('o_%s/plate_1.gcode'%n) for n in('alt350','neu350','neu250','probe')}
    for n in L:
        B={}
        for a in L[n]:
            if a[5]=='Bridge' and 12.9<a[0]<13.9 or n=='probe' and a[5]=='Bridge':
                d=np.degrees(np.arctan2(a[4]-a[2],a[3]-a[1]))%180; l=np.hypot(a[3]-a[1],a[4]-a[2])
                if l>1: q=B.setdefault(a[0],{}); k=int(round(d/5)*5)%180; q[k]=q.get(k,0)+round(l)
        P=[a for a in L[n]]; print(n,'x',min(a[1] for a in P[200:]),max(a[1] for a in P),'Bruecken je Hoehe und Winkel (mm)',B)
    b=(138,212,144,228); cv2.imwrite('b_neu.png',karte(L['neu350'],(13.2,13.4,13.6),b)); cv2.imwrite('b_alt.png',karte(L['alt350'],(13.6,),b,8)); cv2.imwrite('b_250.png',karte(L['neu250'],(13.4,),b,8)); cv2.imwrite('b_probe.png',karte(L['probe'],(5.2,5.4,5.6,5.8),(148,202,168,203),11))
