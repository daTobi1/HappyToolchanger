import sys,numpy as np,kfe2
from scipy import ndimage as ND
# je Teil eigene Einstellung: Monkeypatch ueber Listen
def lauf(namen,sets):
    src=open('kfe2.py').read().split("if __name__")[0]
    src=src.replace("def rechne(namen,wand,fuell,h=1.25,exp=2.):","def rechne(namen,WA,FU,h=1.25,exp=2.):").replace("kf=fuell**exp; fac","fac").replace("P=Af==i; d=","wand,fuell=WA[i-1],FU[i-1]; kf=fuell**exp; P=Af==i; d=").replace("print('Waende %.2f mm Fuellung %2.0f%% |","print(str(namen[1])[:10],'W',WA,'F',FU,'|").replace("%(wand,100*fuell,np.round(masse,1)","%(np.round(masse,1)")
    g={}; exec(src,g); g['rechne'](namen,[s[0] for s in sets],[s[1] for s in sets])
if __name__=='__main__':
    for a in sys.argv[1:]:
        mnt,s=a.split('='); lauf(['backeddy2',mnt,'n_dist','kl_1'],[tuple(float(x) for x in q.split(',')) for q in s.split(';')])
