from PIL import Image,ImageDraw,ImageFont
e=Image.open('e.png').convert('RGB'); z=Image.open('z.png').convert('RGB'); W=max(e.width,1500); I=Image.new('RGB',(W,e.height+150),'white'); I.paste(e,(0,110)); z.thumbnail((380,400)); I.paste(z,(1060,40)); D=ImageDraw.Draw(I)
f=lambda s,b=0:ImageFont.truetype('C:/Windows/Fonts/segoeui%s.ttf'%('b' if b else ''),s)
D.text((24,14),'Druckkopf v3 (T1 bis T5), auseinandergezogen',font=f(34,1),fill=(30,30,30)); D.text((24,60),'Orange und gelb: neu gezeichnete Teile. Grau und grün: unverändert.',font=f(22),fill=(90,90,90)); D.text((1130,10),'Zusammengebaut',font=f(22,1),fill=(60,60,60))
for x,y,t,u in((20,1000,'Backplate v3','oberer Kabelkanal 5 mm'),(365,510,'Spacer 5 mm',''),(790,265,'Orbiter-Mount v3','für 15 mm Gewinde'),(560,640,'Hotend-Mount v3','mit Kabelkanal'),(350,900,'Eddy-Sensor',''),(840,1010,'Hotend',''),(840,770,'Frontlüfter',''),(1120,1055,'Cowl v3','mit Kabelrinne (innen)')):
    D.text((x,y),t,font=f(24,1),fill=(30,30,30)); D.text((x,y+29),u,font=f(20),fill=(90,90,90))
I.save('Explosion_v3.png')
