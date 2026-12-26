import cadquery as cq
L=lambda n:cq.Shape.importBrep(n+'.brep')
d=L('df_einsS'); w=L('df_winkel'); print('Dock gueltig',d.isValid(),'Solids',len(d.Solids()),'Winkel',w.isValid())
for i in range(6):
    k=L('kl_%d'%i); a=d.intersect(k).Volume(); b=w.intersect(k).Volume(); print('Cowl v2 T%d: Ueberschneidung mit Dock %.3f mm3, mit Haltewinkel %.3f mm3, Abstand Dock %.2f mm'%(i,a,b,d.distToShape(k)[0] if hasattr(d,'distToShape') else -1),flush=True)
for n in('backeddy2','n_hotA','n_hotB','eddy2','t_hw','n_luefterA','n_spacerA','n_spacerB'):
    try: s=L(n); print(n,'mit Dock %.3f, mit Winkel %.3f'%(d.intersect(s).Volume(),w.intersect(s).Volume()),flush=True)
    except Exception as e: print(n,'Fehler',str(e)[:60])
