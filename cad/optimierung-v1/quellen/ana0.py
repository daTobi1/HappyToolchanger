from post import *
def bp(i):
    q=vtk.vtkCellSizeFilter(); q.SetInputData(i); q.Update(); A=N(q.GetOutput().GetCellData().GetArray('Area')); p=N(i.GetCellData().GetArray('p')); Q=-(N(i.GetCellData().GetArray('U'))[:,2]*A).sum()*1e3; k=1.2*(p*A).sum()/A.sum()/Q**2; return (-P0/QM+np.sqrt((P0/QM)**2+4*k*P0))/(2*k)/Q
