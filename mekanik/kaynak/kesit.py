import makine as m, Part, os
from FreeCAD import Vector as V
S=m.kur(); hs=Part.makeBox(300,400,400,V(0,-300,0)); L=[]
import json
for s in S:
    if s['grup'][0]=='6' or s['ad'] in('Z-C kızak gövdesi','Rulman 688ZZ alt','Rulman 688ZZ üst','MGN12H araba','MGN12 ray 100 mm','Ön plaka','C kayışı'):
        q=s['sh'].cut(hs); 
        if s['ad']=='C kayışı': continue
        q.exportBrep('/home/claude/mek/build/brep/kesit_%d.brep'%len(L)); L.append((s['ad'],s['renk']))
        # x=0 düzlemindeki kesit yüzleri
        F=[f for f in q.Faces if abs(f.CenterOfMass.x)<1e-4 and abs(f.BoundBox.XLength)<1e-4]
        L[-1]=(*L[-1],[[[(p.y,p.z) for p in w.discretize(QuasiDeflection=.05)] for w in f.Wires] for f in F])
json.dump(L,open('/home/claude/mek/build/kesit.json','w')); print(len(L),m.YM); os._exit(0)
