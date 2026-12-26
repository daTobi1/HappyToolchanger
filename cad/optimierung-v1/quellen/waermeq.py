# Waermeabfuhr am seitlichen Ueberhang (Bauteil liegt bei x<0, Kante bei x=0): waermeq.py FALL:FAKTOR
from waerme import *
def zq(X,A,q):
    w=(abs(X[:,0])<.1)&(X[:,2]>PZ-3)&(X[:,2]<PZ-.02); d=abs(X[:,1]-YN); r=np.hypot(X[:,0],d); o=(abs(X[:,2]-PZ)<.1); av=lambda k:(q[k]*A[k]).sum()/A[k].sum()/1e3
    return [av(w&(d<8)),av(w&(d<3)&(X[:,2]>PZ-1)),av(o&(r<5))]
if __name__=='__main__':
    for a in sys.argv[1:]:
        n,f=a.split(':'); X,A,q,T,C,ch,inf,_=loese(n,float(f)); print('%-8s Kante Seite 0-8 %.2f | direkt an der Duese %.2f | Flaeche r<5 %.2f  T %.0f..%.0f Rest %.2g'%((n,)+tuple(zq(X,A,q))+(T.min(),T.max(),ch)),flush=True)
