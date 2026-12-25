import numpy as np
S=5.67e-8;E=.9
def temp(F,w,Th=225,Ta=60,h=35):
    T=np.full(len(F),Ta+20.)
    for _ in range(60): T=T-(h*(T-Ta-w*(Th-Ta))+E*S*((T+273.15)**4-F*(Th+273.15)**4-(1-F)*(Ta+273.15)**4))/(h+4*E*S*(T+273.15)**3)
    return T
