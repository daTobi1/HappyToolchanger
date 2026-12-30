from PIL import Image,ImageDraw,ImageFont
a,b=[Image.open('kb%d.png'%i).convert('RGB') for i in(1,2)]; I=Image.new('RGB',(a.width+b.width+60,1060),'white'); I.paste(a,(10,105)); I.paste(b,(a.width+50,130)); D=ImageDraw.Draw(I)
f=lambda s,k=0:ImageFont.truetype('C:/Windows/Fonts/segoeui%s.ttf'%('b' if k else ''),s)
for x,t,u in((20,'1. Einlegen','Blick von hinten oben ins Cowl, Hotend noch nicht drin'),(a.width+60,'2. Eingebaut','Blick von vorne links, Cowl bis auf die Rinne ausgeblendet')): D.text((x,10),t,font=f(30,1),fill=(30,30,30)); D.text((x,52),u,font=f(21),fill=(90,90,90))
I.save('Kabel_v3.png')
