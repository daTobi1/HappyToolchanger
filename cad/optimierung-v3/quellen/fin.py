import json,subprocess,sys,os
from concurrent.futures import ThreadPoolExecutor
os.makedirs('f',exist_ok=True)
N={'Mount0':'Hotend_Mount_v3_T0','Mount1':'Hotend_Mount_v3_T1-T5','Orb0':'Orbiter_Mount_v3_T0','Orb1':'Orbiter_Mount_v3_T1-T5','Backplate':'Backplate_v3',**{f'Cowl{i}':f'Cowl_v3_T{i}' for i in range(6)}}
if len(sys.argv)>1: N={k:N[k] for k in sys.argv[1:]}
def go(a):
    k,n=a; t=open(f'n/{k}.step',encoding='latin1').read()
    import re
    b=re.search(r"MANIFOLD_SOLID_BREP\('([^']*)'",t)[1]; p=re.search(r"PRODUCT\('','([^']*)'",t)[1]
    t=t.replace(f"'{b}'",f"'{n}'").replace(f"'{p}'",f"'{n}'"); open(f'f/{n}_roh.step','w',encoding='latin1',newline='').write(t)
    S=[{'command':'appearance.assign','params':{'bodies':[n],'color':'#f28c1a'}},{'command':'inspect.check_body','params':{'body':n}},
       {'command':'file.export_step','params':{'path':os.path.abspath(f'f/{n}.step').replace('\\','/')}},
       {'command':'file.export_stl','params':{'path':os.path.abspath(f'f/{n}.stl').replace('\\','/'),'flat_faces':'compact','curved_faces':'chord'}}]
    json.dump(S,open(f'f/{n}.json','w')); r=subprocess.run(['solidcraft-cli','run',f'f/{n}.json','--in',f'f/{n}_roh.step','--validation','off'],capture_output=True,text=True,encoding='utf-8'); open(f'f/{n}.out','w',encoding='utf-8').write(r.stdout+r.stderr); return n,r.returncode,(r.stdout+r.stderr)[:900]
with ThreadPoolExecutor(3) as e:
    for x in e.map(go,N.items()): print(*x,'\n---')
