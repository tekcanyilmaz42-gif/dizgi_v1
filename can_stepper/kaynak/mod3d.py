# USB-C modul 3B modeli: orijin = 1 numarali delik, z=0 ana kart ustu, +y yukari (KiCad y ters)
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_EDGE
from OCP.TopoDS import TopoDS
from OCP.BRep import BRep_Tool
from OCP.gp import gp_Pnt
from OCP.STEPCAFControl import STEPCAFControl_Writer
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool,XCAFDoc_ColorType
from OCP.Quantity import Quantity_Color,Quantity_TOC_RGB
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
def box(x0,y0,z0,x1,y1,z1): return BRepPrimAPI_MakeBox(gp_Pnt(x0,y0,z0),gp_Pnt(x1,y1,z1)).Shape()
def fil(s,r):
    m=BRepFilletAPI_MakeFillet(s); e=TopExp_Explorer(s,TopAbs_EDGE); seen=set()
    while e.More():
        ed=TopoDS.Edge(e.Current()); c=BRepAdaptor_Curve(ed); a=c.Value(c.FirstParameter()); b=c.Value(c.LastParameter()); k=tuple(round(v,3) for v in sorted([(a.X(),a.Y(),a.Z()),(b.X(),b.Y(),b.Z())])[0])
        if abs(a.X()-b.X())<1e-6 and abs(a.Z()-b.Z())<1e-6 and k not in seen: seen.add(k); m.Add(r,ed)
        e.Next()
    return m.Shape()
d=TDocStd_Document(TCollection_ExtendedString('d')); st=XCAFDoc_DocumentTool.ShapeTool_s(d.Main()); ct=XCAFDoc_DocumentTool.ColorTool_s(d.Main())
def add(s,r,g,b): ct.SetColor(st.AddShape(s,False),Quantity_Color(r,g,b,Quantity_TOC_RGB),XCAFDoc_ColorType.XCAFDoc_ColorSurf)
add(box(-2.19,-12.3,2.5,9.81,1.5,3.5),.02,.35,.2)
sh=fil(box(3.81-4.47,-13.5,3.5,3.81+4.47,-6.15,6.7),1.5); hol=fil(box(3.81-4.17,-13.6,3.8,3.81+4.17,-7.2,6.4),1.25)
add(BRepAlgoAPI_Cut(sh,hol).Shape(),.75,.75,.77); add(box(3.81-3.35,-12.9,4.75,3.81+3.35,-7.0,5.45),.05,.05,.05)
add(box(-1.27,-1.27,0,8.89,1.27,2.5),.05,.05,.05)
for i in range(4): add(box(2.54*i-.32,-.32,-2.5,2.54*i+.32,.32,5.0),.8,.65,.25)
w=STEPCAFControl_Writer(); w.SetColorMode(True); w.Transfer(d); print(w.Write('yardimci_kart/3d/USB_C_Modul_12x15.step'))
