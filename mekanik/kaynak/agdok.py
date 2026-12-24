import FreeCAD,sys,os,pickle,time
import makine as m, detay
K=tuple(float(x) for x in sys.argv[1:4]); m.P['KONUM']=K; S=m.kur(); O=[]
def ekle(ad,tur,rk,sh,v,pl=None):
    q=sh.copy(); 
    if pl: q.Placement=pl.multiply(q.Placement)
    q.translate(v); p,t=q.tessellate(.12 if tur!='kart' else .08); O.append((ad,tur,rk,[tuple(x) for x in p],t))
for s in S: ekle(s['ad'],s['tur'],s['renk'],s['sh'],m.konum(s,*K))
for tur in('yardimci_kart','ana_taraf'):
    M=detay.kart_modeli(tur); print(tur,len(M or []),flush=True)
    for ad,gr,t,pl in detay.KRT:
        if t==tur:
            for rk,sh in M: ekle(ad,'kart',rk,sh,m.konum(dict(grup=gr),*K),pl)
pickle.dump(O,open('build/'+sys.argv[4],'wb')); print(sum(len(o[4]) for o in O)); sys.stdout.flush(); os._exit(0)
