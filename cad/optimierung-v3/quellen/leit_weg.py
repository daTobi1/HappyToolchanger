"""Cowl v3 ohne Leitbleche und Leitstege, Schlitzkante im Ringkanal mit 45-Grad-Schraege (30.12.2026).
python leit_weg.py <Ordner mit Cowl_v3_T*.step>  -> n/Cowl0..5.step (danach fin.py und fertig.py). Koordinaten wie in bau.py"""
import json,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from bau import T
from kanalprofil import UNTEN,OBEN
def leit(i):
    t0=i==0; t=T(); yh=-49.5+(.6 if t0 else 1.1); w=yh-1.0
    t.pr('Leitbleche weg','cut','YZ',[(-52.9,-32.7),(w,-32.7),(w,-28.6),(-52.9,-28.6)],-9.95,9.95)
    t.pr('Schlitz frei','cut','YZ',[(yh-1.2,-32.15),(yh+.2,-32.5),(yh+.2,-29.7),(yh-1.2,-29.35)],-9.95,9.95)
    for s,n in((1,'rechts'),(-1,'links')):
        P=[(s*x,z) for x,z in UNTEN+OBEN]; t.pr('Leitstege weg '+n,'cut','XZ',P,-47.2,-37.6)
        t.pr('Rest vorderer Steg '+n,'cut','XY',[(s*14.85,-43.2),(s*15.3,-43.2),(s*15.3,-41.1),(s*14.85,-41.1)],-32.75,-30.0)
        t.pr('Pfosten weg '+n,'cut','YZ',[(-48.52,-26.5),(-47.1,-26.5),(-47.1,-25.4),(-48.69,-25.4)],*sorted((s*19.8,s*20.7)))
    t.pr('Schlitzkante 45 Grad','join','YZ',[(w+.5,-28.2),(w+.5,-29.2),(w,-29.3),(w-.8,-28.5),(w-.8,-28.2)],-10.3,10.3)
    t.S[-1]['params'].update(operation='new',body_name='Schraege')
    t.S.append({'command':'solid.combine','params':{'target':f'Cowl_v3_T{i}','tools':['Schraege'],'operation':'join'}})
    return t
if __name__=='__main__':
    os.makedirs('n',exist_ok=True)
    def go(i):
        leit(i).ab(f'n/Cowl{i}.json'); r=subprocess.run(['solidcraft-cli','run',f'n/Cowl{i}.json','--in',f'{sys.argv[1]}/Cowl_v3_T{i}.step','--out',f'n/Cowl{i}.step','--out',f'n/Cowl{i}.stl','--flat-faces','compact','--curved-faces','chord','--validation','off'],capture_output=True,text=True,encoding='utf-8'); return i,r.returncode,(r.stdout+r.stderr)[-700:]
    with ThreadPoolExecutor(3) as e:
        for x in e.map(go,[int(a) for a in sys.argv[2:]] or range(6)): print(*x,'\n---')
