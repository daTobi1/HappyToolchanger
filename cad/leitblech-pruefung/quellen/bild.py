import numpy as np
from PIL import Image,ImageDraw,ImageFont
n=(112,144,72);K=int((-30.6+38.4)/.25);B=[]
def img(a,mx): a=np.clip(a/mx,0,1); return np.stack([255*np.clip(1.5-abs(4*a-c),0,1) for c in(3,2,1)],-1).astype(np.uint8)
for v,s in(('A','wie gebaut'),('E','ohne vordere Bleche, Kante 45°'),('F','zusätzlich ohne vorderen Leitsteg'),('C','vordere Bleche, ohne Leitstege')):
    t=np.fromfile(f'r_{v}.typ',np.uint8).reshape(n[::-1])[K]; m=np.fromfile(f'r_{v}.f32','<f4').reshape((5,)+n[::-1])[4,K]
    b=img(m,30); b[t!=0]=(225,228,232); b=b[:,:104]; b=np.hstack([b[:,::-1],b]); I=Image.fromarray(b).resize((208*5,144*5),0); W=Image.new('RGB',(1040,770),'white'); W.paste(I,(0,50)); ImageDraw.Draw(W).text((12,8),s,fill=(20,20,20),font=ImageFont.truetype('arial.ttf',30)); B.append(np.array(W))
g=np.full((770,12,3),255,np.uint8); A=np.vstack([np.hstack([B[0],g,B[1]]),np.hstack([B[2],g,B[3]])]); Image.fromarray(A).save('Leitbleche_Vergleich.png')
