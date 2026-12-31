"""Tauscht in einem optimierten Drucker-Modell (…_Z-Spanner.sc) Cowls, Mounts, Backplates und Eddy-Sensoren gegen die v3-Koepfe (kopf.py)
und entfernt die alten Stellschrauben der Backplate.
python einbau.py 350|250 <document.json des Modells> <Ausgabe.json>   danach: solidcraft-cli run <Ausgabe.json> --in <Modell.sc> --validation off"""
import json,sys,os
p,doc,out=sys.argv[1:4]; R='D:/Claude Code/HappyToolchanger/cad/'; H=os.getcwd().replace('\\','/')+'/e/'
d=json.load(open(doc,encoding='utf-8')); C={c['id']:c['name'] for c in d['components']}; O=d['occurrences']
weg=sorted({c for c,n in C.items() if n in('Backplate mit Eddy','Eddy-Sensor mit Platine') or n.startswith(('Bambumount','Dock einteilig optimiert')) or (n.startswith('Cowl T') and 'optimiert' in n)})
S=[{'command':'component.delete','params':{'components':weg}},{'command':'component.activate','params':{'component':0}},
   {'command':'solid.remove','params':{'bodies':['Pins, Magnete, Schrauben, Sensor (3)','Pins, Magnete, Schrauben, Sensor (4)','Pins, Magnete, Schrauben, Sensor (6)'],'name':'Alte Stellschrauben und alter Mittelmagnet entfernt'}}]
for o in [o for o in O if C.get(o['component'],'').startswith('Werkzeug T')]:
    k=o['component']; n=int(C[k][-1]); t=next(x for x in O if x['parent']==k and x['component'] in weg)['transform'][3][:3]
    S+=[{'command':'component.activate','params':{'component':k}},{'command':'file.insert_step','params':{'path':H+f'Kopf_T{n}.step','link':False,'name':f'Druckkopf T{n} optimiert (v3)','matrix':[1,0,0,t[0],0,1,0,t[1],0,0,1,t[2]]}}]
N=[]
for o in [o for o in O if C.get(o['component'],'').startswith('Dock T')]:
    k=o['component']; q=C[k].split()[1]; t=next(x for x in O if x['parent']==k and x['component'] in weg)['transform'][3][:3]; f='Dock_einteilig_mit_hinterer_Platte' if p=='350' else 'Dock_einteilig'; N.append(f'Dock {q} einteilig (mit Rastnasen)')
    S+=[{'command':'component.activate','params':{'component':k}},{'command':'file.insert_step','params':{'path':H+f+'.step','link':False,'flatten':True,'name':N[-1],'matrix':[1,0,0,t[0],0,1,0,t[1],0,0,1,t[2]]}}]
S.append({'command':'appearance.assign','params':{'components':N,'color':'#f28c1a'}})
T=R+f'optimiert/Voron{p}_Optimiert_v3'
M=[f'Magnete 6x3 ({8*i+j})' for i in range(len(N)) for j in(5,6,7,8)]   # die vier Magnete im Dockrahmen sitzen seit 4d9ad021 0,2 mm tiefer
S+=[{'command':'component.activate','params':{'component':0}},{'command':'solid.move','params':{'bodies':M,'translate':[0,-.2,0],'name':'Magnete im Dockrahmen 0,2 mm tiefer'}}]
S+=[{'command':'component.activate','params':{'component':0}},{'command':'file.save_as','params':{'path':T+'.sc','overwrite':True}},{'command':'document.inspect','params':{'bodies':'names','timeline':'summary','joints':'summary','sketches':False}},{'command':'file.export_step','params':{'path':T+'.step'}}]
json.dump(S,open(out,'w',encoding='utf-8'),indent=1); print(p,len(weg),len(S))
