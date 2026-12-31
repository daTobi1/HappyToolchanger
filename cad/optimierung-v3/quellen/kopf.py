"""Baut je Werkzeug eine STEP-Baugruppe aus den v3-Teilen (Lage wie Druckkopf-Modell): kopf.py T   ->  e/Kopf_T.json, e/Kopf_T.step"""
import json,sys,os,re
t=int(sys.argv[1]); S=os.getcwd().replace('\\','/')+'/e/'; m='T0' if t==0 else 'T1-T5'; I=[1,0,0,0,0,1,0,0,0,0,1,0]; A=[]
def ins(f,n,x=0): A.append({'command':'component.activate','params':{'component':0}}); A.append({'command':'file.insert_step','params':{'path':f if ':' in f else S+f+'.step','link':False,'flatten':True,'name':n,'matrix':[1,0,0,x,0,1,0,0,0,0,1,0]}})
ins(f'Cowl_v3_T{t}',f'Cowl T{t} optimiert (v3)'); ins(f'Hotend_Mount_v3_{m}',f'Hotend-Mount T{t} optimiert (v3)'); ins(f'Orbiter_Mount_v3_{m}',f'Orbiter-Mount T{t} optimiert (v3)'); ins('Backplate_v3_Magnetauflage',f'Backplate T{t} optimiert (v3, Magnetauflage)')
ins('Magnet_Stopfen_Auflage',f'Stopfen Auflage rechts T{t}'); ins('Magnet_Stopfen_Auflage',f'Stopfen Auflage links T{t}',-35.0)
ins('D:/Claude Code/HappyToolchanger/cad/optimiert/Eddysensor.step',f'Eddy-Sensor T{t}')
A.append({'command':'component.activate','params':{'component':0}})
for x,s in((17.51,'rechts'),(-17.49,'links')): A.append({'command':'solid.cylinder','params':{'radius':3,'height':3,'base':[x,-6.613,-15.703],'axis':[0,3**.5/2,-.5],'operation':'new','name':f'Magnet 6x3 Auflage {s}'}})
A.append({'command':'solid.cylinder','params':{'radius':3,'height':3,'base':[0,-5.45,15.1],'axis':'Z','operation':'new','name':'Magnet 6x3 Mitte'}})
for b,s in(('Body1','rechts'),('Body2','links'),('Body3','Mitte')): A.append({'command':'body.rename','params':{'body':b,'name':f'Magnet_6x3_{s}'}})
A+=[{'command':'appearance.assign','params':{'bodies':[f'Cowl_v3_T{t}',f'Hotend_Mount_v3_{m}',f'Orbiter_Mount_v3_{m}','Backplate_v3_Magnetauflage','Magnet_Stopfen_Auflage','Magnet_Stopfen_Auflage (2)'],'color':'#f28c1a'}},{'command':'appearance.assign','params':{'components':[f'Eddy-Sensor T{t}'],'color':'#3a3f46'}},
 {'command':'document.inspect','params':{'timeline':'summary','joints':'summary','sketches':False}},{'command':'inspect.interference','params':{'bodies':['Backplate_v3_Magnetauflage'],'against':'*','budget_s':240}},{'command':'file.export_step','params':{'path':S+f'Kopf_T{t}.step'}}]
json.dump(A,open(f'e/Kopf_T{t}.json','w'),indent=1)
