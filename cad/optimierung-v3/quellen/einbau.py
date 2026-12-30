"""Tauscht in einem optimierten Drucker-Modell (…_Z-Spanner.sc) Cowls, Mounts und Backplates gegen die v3-Teile.
python einbau.py 350|250 <document.json des Modells> <Ausgabe.json> [test]   danach: solidcraft-cli run <Ausgabe.json> --in <Modell.sc>"""
import json,sys
p,doc,out=sys.argv[1:4]; test=len(sys.argv)>4; R='D:/Claude Code/HappyToolchanger/cad/'
d=json.load(open(doc,encoding='utf-8')); C={c['id']:c['name'] for c in d['components']}; O=d['occurrences']
weg=sorted({c for c,n in C.items() if n in('Backplate mit Eddy','Eddy-Sensor mit Platine') or n.startswith('Bambumount') or (n.startswith('Cowl T') and 'optimiert' in n)})
S=[{'command':'component.delete','params':{'components':weg}}]; E=[]
W=[o for o in O if C.get(o['component'],'').startswith('Werkzeug T')]
if test: W=W[:1]
for o in W:
    k=o['component']; n=int(C[k][-1]); K=[x for x in O if x['parent']==k]; t=next(x for x in K if x['component'] in weg)['transform'][3][:3]
    S.append({'command':'component.activate','params':{'component':k}})
    m='T0' if n==0 else 'T1-T5'
    for f,name in((f'Cowl_v3_T{n}',f'Cowl T{n} optimiert (v3)'),(f'Hotend_Mount_v3_{m}',f'Hotend-Mount T{n} optimiert (v3)'),(f'Orbiter_Mount_v3_{m}',f'Orbiter-Mount T{n} optimiert (v3)'),('Backplate_v3',f'Backplate T{n} optimiert (v3)')):
        S.append({'command':'file.insert_step','params':{'path':R+f'optimierung-v3/{f}.step','link':False,'name':name,'matrix':[1,0,0,t[0],0,1,0,t[1],0,0,1,t[2]]}})
    # Eddy-Sensor sass im Modell 1,5 mm zu tief; Verschieben sperrt die starre Gruppe des Imports, deshalb neu eingesetzt
    S.append({'command':'file.insert_step','params':{'path':R+'optimiert/Eddysensor.step','link':False,'name':f'Eddy-Sensor T{n}','matrix':[1,0,0,t[0],0,1,0,t[1],0,0,1,t[2]]}}); E.append(f'Eddy-Sensor T{n}')
S.append({'command':'appearance.assign','params':{'components':E,'color':'#3a3f46'}})
S.append({'command':'component.activate','params':{'component':0}})
T=R+f'optimiert/Voron{p}_Optimiert_v3'
if not test: S.append({'command':'file.save_as','params':{'path':T+'.sc','overwrite':False}})
S.append({'command':'document.inspect','params':{'bodies':'names','timeline':'summary','joints':'summary','sketches':False}})
if not test: S.append({'command':'file.export_step','params':{'path':T+'.step'}})
json.dump(S,open(out,'w',encoding='utf-8'),indent=1); print(p,'weg',[(i,C[i]) for i in weg],len(S))
