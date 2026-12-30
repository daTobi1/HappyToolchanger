import numpy as np,sys,os
n=(112,144,72);dx=.25;lo=(0,-56,-38.4);X,Y,Z=[lo[k]+(np.arange(n[k])+.5)*dx for k in range(3)]
YN=-34.97;TIP=-35.2;xx,yy=np.meshgrid(X,Y);r=np.hypot(xx,yy-YN);ix=lambda v,k:int((v-lo[k])/dx)
print('Var  dp@1l/s  Q Betrieb  Schlitz%  Schlitz l/s  v Schlitz(max)  Verteilung x0-3.6/4.4-7.2/8-10  | |v| 0.4mm ueber Teil: r<5 vorn, hinten; r<8 vorn, hinten | quer')
for v in sys.argv[1:]:
    if not os.path.exists(f'r_{v}.f32'): continue
    t=np.fromfile(f'r_{v}.typ',np.uint8).reshape(n[::-1]); m=np.fromfile(f'r_{v}.f32','<f4').reshape((5,)+n[::-1]); fl=t==0
    us=.13/20; k=n[2]-3; g=fl[k]&(xx>18)&(xx<25)&(yy>-48)&(yy<-22); dp=(m[0,k][g].mean()-1)/3*1.05/us**2*4; m[1:]*=2
    dp+=.5*1.05*4.7**2*0
    Q=np.roots([dp,120/1.71,-120]);Q=Q[Q>0].real.min() # Luefterkennlinie 120 Pa / 1,71 l/s linear
    j=ix(-48.9,1); z=(Z>-32.9)&(Z<-28.6); S=m[2,:,j,:]*fl[:,j,:]; S=S[z]; q=S.sum(0)*dx*dx*1e-3; qs=q[X<10.4].sum()
    T=[q[(X>a)&(X<b)].sum()/qs*100 for a,b in((0,4),(4,7.6),(7.6,10.4))]; ku=ix(TIP+.2,2); P=[]
    kk=[ix(TIP-.2+h,2)+0 for h in(.15,.4)]; vv=np.mean([m[4,k_] for k_ in kk],0); F=np.all([fl[k_] for k_ in kk],0)
    for R in(5,8):
        for s in(-1,1): w=F&(r<R)&(r>.8)&(s*(yy-YN)>0); P.append(vv[w].mean()*Q)
    vx=S[:,X<10.4]; print(v,'   %.0f Pa   %.2f l/s   %.0f%%   %.3f   %.1f m/s   %.0f/%.0f/%.0f %%  | '%(dp,Q,qs*100,qs*Q,vx.max()*Q,*T),' '.join('%.1f'%p for p in P))
