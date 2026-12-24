# Uç konumlarda katı çakışma denetimi. Kullanım: python kontrol.py 0..4  (zincir ve kablolar o konuma göre yeniden çizilir)
import FreeCAD,sys,time,itertools,os
import makine as m, detay
P=m.P; TEST=[(0,0,0),(-P['TX'],P['TY0'],0),(P['TX'],P['TY0'],-38),(-P['TX'],P['TY1'],-38),(P['TX'],P['TY1'],0)]
TEST+=[(-160,-95,0),(160,150,0),(-160,150,0),(0,150,0)]; K=TEST[int(sys.argv[-1])]; P['KONUM']=tuple(float(v) for v in K); t0=time.time(); S=m.kur(); print('model',round(time.time()-t0),'s',flush=True)
def izin(a,b):
    A,B=a['ad'],b['ad']; k=A+'|'+B; T={a['tur'],b['tur']}; kay=lambda x:'kayış' in x.lower() and 'tutucu' not in x
    if 'V teker' in k and ('profili' in k or 'kirişi' in k): return True
    if (kay(A) and (kay(B) or 'kasnağ' in B or 'avara' in B)) or (kay(B) and ('kasnağ' in A or 'avara' in A)): return True
    if 'kılıf' in T and(T=={'kılıf'} or 'klips' in k or 'fiş' in T): return True
    if T&{'vida','pul'}: return 'kafa'
    if a['grup'][0]=='K' and b['grup'][0]=='K' and a['ad'][:2]==b['ad'][:2] and any(x in k for x in('pimleri','disk','eksantrik','rulman','kasnak','kayışı','kasnağı')): return True
    if ('fiş' in T and any(x in k for x in('soket','dilleri','HDMI'))) or 'GPIO pinleri' in k: return True
    return False
def al(q,bb): return [x for x in q if x.BoundBox.intersect(bb)]
M=[]
def ekle(s,q,h=None): v=m.konum(s,*K); q=q.copy(); q.translate(v); h=h and h.copy(); h and h.translate(v); M.append((s,q.Solids,q.BoundBox,h))
for s in S:
    if s['sh'].Solids and s['tur']!='kablo': ekle(s,s['duz'] if s['tur']=='kılıf' else s['sh'],s.get('kafa'))
for ad,gr,tur,pl in detay.KRT:
    q=m.box(-25,-25,.05,25,25,1.55) if tur=='yardimci_kart' else m.box(0,0,.05,100,80,1.55); q.Placement=pl; ekle(dict(ad=ad,grup=gr,tur='kart'),q)
R=[]
for (a,A,ba,ha),(b,B,bb,hb) in itertools.combinations(M,2):
    if not ba.intersect(bb): continue
    z=izin(a,b)
    if z is True: continue
    if z=='kafa':
        if a['tur'] in('vida','pul'): A=[ha] if ha else []
        if b['tur'] in('vida','pul'): B=[hb] if hb else []
    v=0
    for x in A:
        for y in al(B,x.BoundBox):
            try: v+=abs(x.common(y).Volume)
            except Exception: v+=99
    if v>.6: R.append((round(v,1),a['ad'],b['ad']))
for ad,gr,pts in detay.EKSEN:   # kablo merkez çizgisi başka katının içinde mi
    if 'şeridi' in ad: continue
    v=m.konum(dict(grup=gr),*K); L=0; G={}; top=sum((q-p).Length for p,q in zip(pts,pts[1:]))
    for k,p in enumerate(pts):
        if k: L+=(p-pts[k-1]).Length
        if L<13 or top-L<13: continue
        p=p+v
        for s,q,bb,h in M:
            if s['tur'] in('fiş','kılıf') or 'T bağlantı' in s['ad'] or not bb.isInside(p): continue
            if any(x.BoundBox.isInside(p) and x.isInside(p,.2,True) for x in q): G.setdefault(s['ad'],tuple(round(c) for c in p))
    for a,b in G.items(): R.append(('kablo',ad,a,b))
print(K,os.environ.get('KOL_DURUS','park'),len(S),'parça',len(R),'çakışma',round(time.time()-t0),'s'); [print('  ',*q) for q in R]; print('  silindir:',len(detay.BORU))
sys.stdout.flush(); os._exit(0)
