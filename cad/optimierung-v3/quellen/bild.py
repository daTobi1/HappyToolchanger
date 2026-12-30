import cv2,numpy as np
from v import *
F=lambda n:stl(S+'f/'+n+'.stl')
O,G=(20,120,240),(150,150,150)
def T(I,t):
    I=np.pad(I,((46,8),(8,8),(0,0)),constant_values=255); cv2.putText(I,t,(8,32),0,.75,(30,30,30),2,16); return I
def ts(Q,b):
    c=Q.mean(1); m=np.all((c>=np.array(b)[::2])&(c<=np.array(b)[1::2]),1); return [Q[~m],Q[m]]
def fein(Q,h=1.):
    while 1:
        e=np.linalg.norm(Q-np.roll(Q,1,1),axis=2).max(1); b=e>h
        if not b.any(): return Q
        X=Q[b]; m=(X+np.roll(X,-1,1))/2; Q=np.concatenate([Q[~b],np.stack([X[:,0],m[:,0],m[:,2]],1),np.stack([X[:,1],m[:,1],m[:,0]],1),np.stack([X[:,2],m[:,2],m[:,1]],1),m])
def cl(Q,b): c=Q.mean(1); return Q[np.all((c>=np.array(b)[::2])&(c<=np.array(b)[1::2]),1)]
C,M,Or,B,B0=F('Cowl_v3_T1'),F('Hotend_Mount_v3_T1-T5'),F('Orbiter_Mount_v3_T1-T5'),F('Backplate_v3'),stl('t1/Backplate_eddy')
A=T(ren(ts(cl(fein(C),(-28,28,-56,-26,0,18)),(-11.6,-6,-44,-26.9,14.2,16.8)),(-.35,.55,1),sc=11,cols=[G,O]),'Cowl von hinten oben (oben abgeschnitten)')
H=T(ren(ts(fein(M),(-11.95,-5.6,-45,-20.2,12.2,17.45)),(-1,.45,-.1),sc=13,cols=[G,O]),'Hotend-Mount, Seite')
cr=(-28,0,-16,16,-2,26)
a=T(ren(ts(cl(fein(B0),cr),(-24.4,-7.4,-15.18,-10.5,10.6,13.3)),(-.35,-1,.2),sc=11,cols=[G,O]),'Backplate vorher: 2,5 mm'); b=T(ren(ts(cl(fein(B),cr),(-25.6,-7.4,-15.18,-10.5,8.2,15.15)),(-.35,-1,.2),sc=11,cols=[G,O]),'Backplate v3: 5 mm')
row([A,H],'z1.png'); row([a,b],'z2.png')
x,y=cv2.imread('z1.png'),cv2.imread('z2.png'); w=max(x.shape[1],y.shape[1]); cv2.imwrite('Bild_v3.png',np.concatenate([np.pad(i,((0,0),(0,w-i.shape[1]),(0,0)),constant_values=255) for i in(x,y)]))
