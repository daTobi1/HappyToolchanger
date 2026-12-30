import sys
src=open('pruef.py').read(); exec(src[:src.index("t=sys.argv[1]")])
t=sys.argv[1]
fs=dict(cowl=f'n/Cowl{t}',mount=f'n/Mount{t}',back='n/Backplate',fan=f't{t}/Luefter_3010',hot=f't{t}/Hotend_X1C',dist='t1/Distanzplatte_5_mm',scr='t1/Schrauben')
alt=dict(cowl=f't{t}/Cowl_v2',mount=f't{t}/Hotend_Mount_heute',back='t1/Backplate_eddy')
h=.15; X0,Y0,Z0=-25.,-46.,8.; NX,NY,NZ=int(23/h),int(37/h),int(11/h)
G={k:vox(f) for k,f in fs.items()}; A={k:vox(f) for k,f in alt.items()}
v=lambda a:round(float(a.sum()*h**3),2)
print('T'+t,'Positivkontrolle: alter Mount im neuen Cowl',v(G['cowl']&A['mount']),'mm3, neuer Mount',v(G['cowl']&G['mount']))
def weg(D,sperr=None):
    V=np.zeros((NY,NZ,NX),bool)
    for q in {**G,**D}.values(): V|=q
    if sperr: V[int((-34-Y0)/h),:int((sperr-Z0)/h)]=True
    E=nd.distance_transform_edt(np.pad(~V,1,constant_values=True))[1:-1,1:-1,1:-1]*2*h; E[V]=0
    reg=lambda x0,x1,y0,y1,z0,z1:(slice(int((y0-Y0)/h),int((y1-Y0)/h)),slice(int((z0-Z0)/h),int((z1-Z0)/h)),slice(int((x0-X0)/h),int((x1-X0)/h)))
    a,b,c=reg(-15,-12,-44,-42,8.2,11),reg(-12,-6,-21.5,-20.3,12.3,15),reg(-22,-19,-14.5,-11,9.5,13.5); r=[0,0,0]
    for d in np.arange(.9,5,.1):
        L,_=nd.label(E>=d); z=lambda q:set(np.unique(L[q]))-{0}
        for i,(p,q) in enumerate(((a,b),(b,c),(a,c))):
            if z(p)&z(q): r[i]=round(float(d),1)
    return r
print('  Durchmesser [Luefter->Mountausgang, Mountausgang->Backplate, gesamt]: alt',weg(A),'neu',weg({}),'neu, nur ueber der Rinne',weg({},14.4))
