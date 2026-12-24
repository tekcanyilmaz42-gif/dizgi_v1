import pcbnew
from board import *
libs(); b=new(); place(b); outline(b)
ok=True; F=list(b.GetFootprints())
def cy(f):
    l=pcbnew.B_CrtYd if f.IsFlipped() else pcbnew.F_CrtYd
    return f.GetCourtyard(l)
for i,f in enumerate(F):
    if cy(f).OutlineCount()==0: print('courtyard yok',f.GetReference())
    for g in F[i+1:]:
        if f.IsFlipped()!=g.IsFlipped(): continue
        s=pcbnew.SHAPE_POLY_SET(cy(f)); s.BooleanIntersection(cy(g),pcbnew.SHAPE_POLY_SET.PM_FAST)
        if s.Area()>1e8: 
            bb=s.BBox(); print('CAKISMA',f.GetReference(),g.GetReference(),round(bb.GetWidth()/1e6,2),'x',round(bb.GetHeight()/1e6,2)); ok=False
for f in F:
    for p in f.Pads():
        bb=p.GetBoundingBox(); 
        if bb.GetLeft()<mm(OX+.3) or bb.GetTop()<mm(OY+.3) or bb.GetRight()>mm(OX+W-.3) or bb.GetBottom()>mm(OY+H-.3): print('KENAR',f.GetReference(),p.GetNumber())
for f in F:
    if f.GetReference()[0]=='H': continue
    for (hx,hy) in HOLES:
        c=pcbnew.SHAPE_POLY_SET(); 
        pcbnew.PCB_SHAPE  # daire
        pts=[(hx+3.2*math.cos(k*math.pi/24),hy+3.2*math.sin(k*math.pi/24)) for k in range(48)]
        c.NewOutline(); [c.Append(P(*q)) for q in pts]
        c.BooleanIntersection(cy(f),pcbnew.SHAPE_POLY_SET.PM_FAST)
        if c.Area()>1e8: print('DELIK',f.GetReference(),hx,hy,round(c.Area()/1e12,2)); ok=False
b.Save('build/place.kicad_pcb'); print('OK' if ok else 'sorun var')
# dolgu denetimi: 45 derece kenar, baska agin pedi dolgu icinde mi
for n,p in POUR+[('Z3',Z3),('Z12',Z12)]:
    for i in range(len(p)):
        a,c=p[i-1],p[i]; dx,dy=abs(a[0]-c[0]),abs(a[1]-c[1])
        if min(dx,dy)>1e-6 and abs(dx-dy)>1e-6: print('DOLGU ACI',n,a,c)
for n,p in POUR:
    inn=[]
    for f in F:
        for q in f.Pads():
            if not q.IsOnLayer(pcbnew.F_Cu): continue
            x,y=q.GetPosition().x/1e6-OX,q.GetPosition().y/1e6-OY
            if inpoly(p,x,y):
                if q.GetNetname()!=n: print('DOLGUDA YABANCI PED',n,f.GetReference(),q.GetNumber(),q.GetNetname())
                else: inn.append(f'{f.GetReference()}.{q.GetNumber()}')
    print(n,sorted(set(inn)))
