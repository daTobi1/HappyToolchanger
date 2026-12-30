# Voller Kopf: Luft 0,15 bis 0,4 mm ueber dem Bauteil, je Seite der Duese, hochgerechnet auf den Betriebspunkt des Luefters
import numpy as np,sys,os,glob
n=(224,144,68);dx=.25;lo=(-28,-56,-37.4);X,Y,Z=[lo[k]+(np.arange(n[k])+.5)*dx for k in range(3)]
YN=-34.97;TIP=-35.2;xx,yy=np.meshgrid(X,Y);r=np.hypot(xx,yy-YN);w=np.degrees(np.arctan2(yy-YN,xx));ix=lambda v,k:int((v-lo[k])/dx);us=.13/20
S={'vorne':abs(w+90)<45,'hinten':abs(w-90)<45,'rechts':abs(w)<45,'links':abs(w)>135}
for f in sorted(glob.glob('v_*.f32')):
    v=f[2:-4]; t=np.fromfile(f'v_{v}.typ',np.uint8).reshape(n[::-1]); m=np.fromfile(f,'<f4').reshape((5,)+n[::-1]); fl=t==0
    k=n[2]-3; g=fl[k]&(abs(xx)>18)&(abs(xx)<25)&(yy>-48)&(yy<-22); dp=(m[0,k][g].mean()-1)/3*1.05/us**2*4
    Q=np.roots([dp,120/1.71,-120]);Q=Q[Q>0].real.min(); q=2*Q # Rechnung lief mit 0,5 l/s
    vk=[float(a) for a in open(f'v_{v}.fahrt').read().split(',')] # Kopf-Geschwindigkeit in der Rechnung
    kk=[ix(TIP-.2+h,2) for h in(.15,.4)]; F=np.all([fl[a] for a in kk],0)
    # Geschwindigkeit relativ zum bewegten Bauteil (mittlere Stroemung) 
    u=np.mean([np.sqrt((m[1,a]+vk[0])**2+(m[2,a]+vk[1])**2+m[3,a]**2) for a in kk],0); b=np.mean([m[4,a] for a in kk],0)
    j=ix(-48.95 if v[0]!='0' else -49.45,1); s=(m[2,:,j]*fl[:,j]); s=s[(Z>-32.9)&(Z<-28.6)][:,abs(X)<10.4].sum()*dx*dx*1e-3/2
    print('%-10s dp@1l/s %.0f Pa  Q %.2f l/s  Schlitz je Seite %.3f l/s  Fahrt %s m/s |'%(v,dp,Q,s*q,[round(a*q,2) for a in vk]),'  '.join('%s %.1f'%(a,(u[F&c&(r<5)&(r>.8)]).mean()*q) for a,c in S.items()),' gesamt r<5 %.1f'%(u[F&(r<5)&(r>.8)].mean()*q),' Heizblock seitlich %.1f'%(np.mean([m[4,ix(-28,2)][(abs(abs(xx)-7.4)<.5)&(abs(yy-YN)<5)].mean()])*q))
