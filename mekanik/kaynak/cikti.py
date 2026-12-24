import makine as m, Part, json, os, math, csv, re, Mesh, MeshPart
from FreeCAD import Vector as V, Rotation
S=m.kur(); B='/home/claude/mek/build/'; [os.makedirs(B+d,exist_ok=True) for d in('brep','stl')]
import detay, kol
VEK=[]
for a_,g_,t_,pl_ in detay.KRT:
    q=(m.box(-25,-25,0,25,25,1.6) if t_=='yardimci_kart' else m.box(0,0,0,100,80,1.6)); q.Placement=pl_; VEK.append((g_,q))
CIZ=lambda s:s['sh'].Solids and s['tur'] not in('kablo','fiş','kılıf') and s['grup'][0]!='K' and 'bağı' not in s['ad'] and 'etiket' not in s['ad'] and 'Şerit' not in s['ad'] and 'Bileşen' not in s['ad'] and 'PCB ' not in s['ad']
Part.makeCompound([s['sh'] for s in S if CIZ(s)]+[q for g_,q in VEK if g_[0]!='K']).exportBrep(B+'brep/tum.brep')
KK=[s['sh'] for s in S if s['grup'] in kol.GRK and s['tur'] not in('kablo','fiş','kılıf')]+[q for g_,q in VEK if g_ in kol.GRK]; Part.makeCompound(KK).exportBrep(B+'brep/kol.brep')
Part.makeCompound(KK+[s['sh'] for s in S if CIZ(s)]+[q for g_,q in VEK if g_[0]!='K']).exportBrep(B+'brep/tum_kol.brep')
json.dump(detay.kablo_listesi(),open(B+'kablo.json','w'),ensure_ascii=False)
tr=str.maketrans('çğıöşüÇĞİÖŞÜ()','cgiosuCGIOSU  ')
ad=lambda x:re.sub(r'[^A-Za-z0-9]+','_',x.translate(tr)).strip('_')
for s in S:
  if s['ad']=='Z-C kızak gövdesi': s['sh'].exportBrep(B+'brep/'+ad(s['ad'])+'.brep')
json.dump([dict(ad=s['ad'],f=ad(s['ad']),grup=s['grup'],tur=s['tur'],key=s['key'],nt=s['nt'],renk=s['renk']) for s in S],open(B+'parca.json','w'),ensure_ascii=False)
Part.makeCompound([s['sh'] for s in S if s['grup'][0] in'456' and CIZ(s)]+[q for g_,q in VEK if g_[0] in'456']).exportBrep(B+'brep/kafa.brep')
# STL: aynı olan baskı parçaları tek dosya
G=[]
for s in S:
    if s['tur']!='baskı': continue
    a=kol.baski_yonu(s); a.translate(a.BoundBox.Center*-1)
    for g in G:
        if s['grup'][0]=='K' and g['key']==s['key']: g['n']+=1; break
        if g['key']!=s['key'] or abs(g['sh'].Volume-a.Volume)>1: continue
        if any(abs(g['sh'].common(q).Volume-a.Volume)<.5 for q in (lambda:[(lambda c:(c.rotate(V(0,0,0),V(0,0,1),k),c)[1])(a.copy()) for k in(0,90,180,270)])()): g['n']+=1; break
    else: G.append(dict(key=s['key'],ad=s['ad'],sh=a,n=1,kol=s['grup'][0]=='K'))
for g in G:
    es=[h for h in G if h['key']==g['key']]; n=ad(g['key']) if g['kol'] else ad(re.sub(r' \d+$','',g['key'].split('(')[0].strip()))+(f'_{es.index(g)+1}' if len(es)>1 else '')
    if 'limit' in g['key'] and 'tutucu' in g['key'] and '(' in g['key']: n+='_limitli'
    q=g['sh']; q.translate(V(0,0,-q.BoundBox.ZMin)); MeshPart.meshFromShape(Shape=q,LinearDeflection=.05,AngularDeflection=.35).write(B+'stl/'+n+'_x%d.stl'%g['n']); b=q.BoundBox; g['dosya']=n+'_x%d.stl'%g['n']; print(g['dosya'],'%.0fx%.0fx%.0f'%(b.XLength,b.YLength,b.ZLength),'%.0f cm3'%(q.Volume/1000))
json.dump([dict(dosya=g['dosya'],n=g['n'],hac=g['sh'].Volume/1000) for g in G],open(B+'stl.json','w'))
# plakalar: düz kontur
PLK={'yan_plaka':(m.plaka_yan(),(1,2),2),'on_plaka':(m.plaka_on(),(0,2),1),'arka_plaka':(m.plaka_arka(),(0,2),1),'zincir_tepsisi':(next(s['sh'] for s in S if s['ad']=='Zincir tepsisi'),(0,1),1)}; o={}
for n,(sh,ax,ad_) in PLK.items():
    f=max(sh.Faces,key=lambda f:f.Area); w=f.OuterWire; pts=[tuple(round(v.Point[a],3) for a in ax) for v in w.OrderedVertexes]; d=[]
    for q in f.Wires:
        if q.isSame(w): continue
        c=q.Edges[0].Curve; d.append((round(c.Center[ax[0]],3),round(c.Center[ax[1]],3),round(2*c.Radius,2)))
    o[n]=dict(kontur=pts,delik=sorted(d,key=lambda t:(-t[2],t[1],t[0])),adet=ad_)
    print(n,len(pts),len(d))
json.dump(o,open(B+'plaka.json','w'))
os._exit(0)
