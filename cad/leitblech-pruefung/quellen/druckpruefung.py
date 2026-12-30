# Schichtweise: welche Flaeche im Ringkanal liegt nicht auf der Schicht darunter (Druckrichtung +y, 0,2 mm)?
import numpy as np
from collections import deque
import subprocess
n=(280,420,180);dx=.1;lo=(0,-56,-38.4)
import sys
from collections import Counter
def lab(M):
    L=np.zeros(M.shape,int);c=0
    for s in zip(*np.nonzero(M)):
        if L[s]: continue
        c+=1;q=deque([s]);L[s]=c
        while q:
            a,b=q.popleft()
            for u,v in((a+1,b),(a-1,b),(a,b+1),(a,b-1)):
                if 0<=u<M.shape[0] and 0<=v<M.shape[1] and M[u,v] and not L[u,v]: L[u,v]=c;q.append((u,v))
    return L,c
for v in 'ABE':
    T=(np.fromfile(f'h_{v}.typ',np.uint8).reshape(n[::-1])==1)
    # nur Cowl-Vorderteil: y<-47.6, z -33.6..-27.6, x<11
    zi=slice(int(4.8/dx),int(10.8/dx)); G=T[zi][:,:,:115]
    print('Variante',v)
    for j in range(2,int(8.4/dx),2):
        a=G[:,j,:];b=G[:,j-2,:]; neu=a&~b
        # 0,2 mm Versatz (45 Grad) gilt als getragen
        d=b.copy()
        for _ in range(2):
            e=d.copy();e[1:]|=d[:-1];e[:-1]|=d[1:];e[:,1:]|=d[:,:-1];e[:,:-1]|=d[:,1:];d=e
        frei=a&~d
        if frei.sum()*dx*dx>.05:
            L,c=lab(frei); out=[]
            for i in range(1,c+1):
                zz,xx=np.nonzero(L==i)
                if len(zz)*dx*dx<.05: continue
                out.append('x %.1f..%.1f z %.1f..%.1f (%.2f mm2)'%(xx.min()*dx,(xx.max()+1)*dx,-33.6+zz.min()*dx,-33.6+(zz.max()+1)*dx,len(zz)*dx*dx))
            print('  Hoehe %.1f mm:'%(-56+j*dx+55.2),'; '.join(out))
