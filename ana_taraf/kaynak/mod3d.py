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
add(box(-9.56,-20.65,2.5,1.94,1.35,4.1),.05,.2,.45)
for x0,y0,x1,y1 in((-8.89,-1.27,1.27,1.27),(-6.35,-20.32,-1.27,-17.78)): add(box(x0,y0,0,x1,y1,2.5),.05,.05,.05)
for x,y in((0,0),(-2.54,0),(-5.08,0),(-7.62,0),(-2.54,-19.05),(-5.08,-19.05)): add(box(x-.32,y-.32,-2.5,x+.32,y+.32,5.6),.8,.65,.25)
add(box(-8.6,-9.0,4.2,-3.7,-5.1,5.8),.05,.05,.05)
for i in range(4): add(box(-8.05+1.27*i,-10.1,4.1,-7.65+1.27*i,-4.0,4.4),.75,.75,.77)
for x in(-2.2,-.2): add(box(x-.62,-9.4,4.1,x+.62,-6.2,4.9),.7,.6,.45)
for x in(-8.3,-5.9,-3.7,-.6): add(box(x-.62,-15.6,4.1,x+.62,-12.4,4.7),.08,.08,.08)
w=STEPCAFControl_Writer(); w.SetColorMode(True); w.Transfer(d); print(w.Write('ana_taraf/3d/TJA1050_Modul.step'))
