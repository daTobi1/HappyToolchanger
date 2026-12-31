import re
V='D:/Claude Code/HappyToolchanger/cad/optimierung-v3/magnet-auflage/'; n='Backplate_v3_Magnetauflage'
t=open(V+'Backplate_v3_Magnetauflage_2_Punkte.step',encoding='latin1').read(); print(len(re.findall('SOLID_BREP',t))); t=re.sub(r"(MANIFOLD_SOLID_BREP\s*\(\s*)'[^']*'",r"\1'%s'"%n,t); t=re.sub(r"(PRODUCT\s*\(\s*)'[^']*',\s*'[^']*'",r"\1'%s','%s'"%(n,n),t); open(f'e/{n}.step','w',encoding='latin1',newline='').write(t)
