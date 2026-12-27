# STEP -> flache Liste, nur Teile in den oberen Rahmenecken und Z-Joints, als BREP gecacht
import sys,json,time
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool,XCAFDoc_ShapeTool
from OCP.TDF import TDF_LabelSequence,TDF_Label
from OCP.TDataStd import TDataStd_Name
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS_Compound
from OCP.BRep import BRep_Builder
from OCP.BinTools import BinTools
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
t=time.time()
d=TDocStd_Document(TCollection_ExtendedString("x")); r=STEPCAFControl_Reader(); r.SetNameMode(True); r.SetColorMode(False)
print(r.ReadFile(sys.argv[1]),time.time()-t,flush=True); r.Transfer(d); print(time.time()-t,flush=True)
T=XCAFDoc_DocumentTool.ShapeTool_s(d.Main()); L=TDF_LabelSequence(); T.GetFreeShapes(L)
B=BRep_Builder(); C=TopoDS_Compound(); B.MakeCompound(C); M=[]
def nm(l):
    a=TDataStd_Name(); return a.Get().ToExtString() if l.FindAttribute(TDataStd_Name.GetID_s(),a) else ''
def walk(l,loc,path):
    n=nm(l); ref=TDF_Label(); q=l
    if XCAFDoc_ShapeTool.IsReference_s(l):
        loc=loc.Multiplied(XCAFDoc_ShapeTool.GetLocation_s(l)); XCAFDoc_ShapeTool.GetReferredShape_s(l,ref); q=ref; n=nm(q) or n
    if XCAFDoc_ShapeTool.IsAssembly_s(q):
        s=TDF_LabelSequence(); XCAFDoc_ShapeTool.GetComponents_s(q,s,False)
        for i in range(1,s.Length()+1): walk(s.Value(i),loc,path+'/'+n)
    else:
        sh=XCAFDoc_ShapeTool.GetShape_s(q)
        if sh.IsNull(): return
        sh=sh.Moved(loc); b=Bnd_Box(); BRepBndLib.Add_s(sh,b,False)
        if b.IsVoid(): return
        B.Add(C,sh); M.append([path+'/'+n,[round(x,2) for x in b.Get()]])
for i in range(1,L.Length()+1): walk(L.Value(i),TopLoc_Location(),'')
BinTools.Write_s(C,sys.argv[2]+'.bin'); json.dump(M,open(sys.argv[2]+'.json','w')); print(len(M),time.time()-t)
