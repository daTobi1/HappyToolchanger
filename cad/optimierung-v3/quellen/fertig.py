import glob,os,json,re
from netz import *
os.makedirs('g',exist_ok=True)
for f in sorted(glob.glob('f/*.stl')):
    n=os.path.basename(f)[:-4]; T,a,b,k=dicht(stl(f[:-4])); v=vol(T)
    if n.startswith('Hotend'): U=np.stack([T[...,0],-T[...,1],-T[...,2]],-1)
    else: U=np.stack([T[...,0],-T[...,2],T[...,1]],-1)
    m,M=U.reshape(-1,3).min(0),U.reshape(-1,3).max(0); U=U-[(m[0]+M[0])/2,(m[1]+M[1])/2,m[2]]; schreib(U,f'g/{n}.stl')
    o=open(f'f/{n}.out',encoding='utf-8').read(); c=re.findall(r'"(closed|valid|ok|exact|status)": ([^,\n]*)',o); v0=re.search(r'"volume_mm3": ([\d.]+)',o)
    print(n,'offen',a,'->',b,'Vol Netz %.1f'%v,'CAD',v0 and v0[1],'gedreht %.1f'%vol(U),(M-m).round(1),len(T),set(c),re.findall(r'"kind": "(\w+)"',o))
