r(){ echo $3 > v_$1.fahrt; ./voll.exe $2 A 0.25 2500 3000 v_$1 8 $3 2>/dev/null || echo Fehler $1; }
r neu_steht neu_T1.stl 0,0; r neu_vor neu_T1.stl 0,-1.04; r neu_rueck neu_T1.stl 0,1.04; r neu_rechts neu_T1.stl 1.04,0; r alt_steht Cowl_v3_T1.stl 0,0; r alt_vor Cowl_v3_T1.stl 0,-1.04; r alt_rueck Cowl_v3_T1.stl 0,1.04; r alt_rechts Cowl_v3_T1.stl 1.04,0
py -3.14 ausv.py
