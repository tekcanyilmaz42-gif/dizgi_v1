import makine as m, kol, Part, os, json, sys
from FreeCAD import Vector as V
S=m.kur(); y=kol.BY+.01; hs=Part.makeBox(300,300,300,V(kol.BX-150,y,0)); L=[]
for s in S:
    if s['grup'] not in kol.GRK[:2] or s['tur'] in('fiş','kablo') or s['sh'].BoundBox.ZMin>141 or not s['sh'].BoundBox.YMin<y<s['sh'].BoundBox.YMax: continue
    q=s['sh'].cut(hs); F=[f for f in q.Faces if abs(f.CenterOfMass.y-y)<1e-4 and f.BoundBox.YLength<1e-4]
    if F: L.append((s['ad'],s['renk'],[[[(p.x,p.z) for p in w.discretize(QuasiDeflection=.05)] for w in f.Wires] for f in F]))
o={'baskı':0}; json.dump(L,open('/home/claude/mek/build/kesit_a.json','w')); print(len(L)); sys.stdout.flush(); os._exit(0)
