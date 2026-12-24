# Kol tork hesabı: kütleler modelden (katı hacim x yoğunluk x doluluk), en kötü duruş kol yatay ve tam açık. Çıktı: build/tork.json
import os,sys,json,math
os.environ.setdefault('KOL_DURUS','yatay')
import makine as m,detay,kol
S=m.kur(); F=kol.F; G=kol.GRK; rho={'baskı':1.27e-3*.60,'vida':7.85e-3,'pul':7.85e-3}   # PETG, 5 duvar + %30-40 dolgu ~ %60
def kutle(s):
    a,v=s['ad'],s['sh'].Volume
    if a.endswith('motoru gövde'): return 280.
    if 'motoru' in a and s['tur'] in('satın','alt'): return 12. if 'ara parça' in a else 0.
    if s['tur'] in rho: return v*rho[s['tur']]
    if s['tur'] in('alt','iş parçası'): return 0. if 'soketi' in a else v*2e-3
    if 'rulman' in a: return v*7.85e-3*.62
    if 'kasnağı' in a: return v*2.7e-3
    if 'kayışı' in a: return v*1.2e-3
    if 'Valf' in a: return 45.
    if 'pim' in a or 'mili' in a: return v*7.85e-3
    return v*1.5e-3
M=[(s['grup'],kutle(s),s['sh'].CenterOfMass if hasattr(s['sh'],'CenterOfMass') else s['sh'].BoundBox.Center) for s in S if s['grup'] in G]
M+=[(g,18.,pl.Base) for ad,g,t,pl in detay.KRT if g in G]            # yardımcı kart
M+=[(G[2],70.,F[2].multVec(kol.V(110,90,0))),(G[3],50.,F[3].Base),(G[4],50.,F[4].multVec(kol.V(90,-50,0))),(G[6],40.,F[6].multVec(kol.V(70,0,0)))]   # kablo, hortum, kart (40 g)
gt={g:sum(a for h,a,_ in M if h==g) for g in G}; ax=lambda i:(F[i].Base,F[i].Rotation.multVec(kol.V(0,-1,0) if i in(2,3,5) else kol.V(1,0,0) if i in(4,6) else kol.V(0,0,1)))
def statik(i):   # eksen i çevresindeki yerçekimi momenti, N.m
    p,a=ax(i); T=0
    for g,w,c in M:
        if G.index(g)>=i: r=c-p; T+=(r.cross(kol.V(0,0,-w*1e-3*9.81))).dot(a)*1e-3
    return abs(T)
def atalet(i):
    p,a=ax(i); return sum(w*1e-3*((c-p).cross(a).Length*1e-3)**2 for g,w,c in M if G.index(g)>=i)
TM=.42*1.0/1.7*1.0; TR=.42; DYN=.75   # 1,0 A sınırında tutma torku ~ oranlı; hareketliyken %75'i
ORAN={1:(20,.75,'sikloid 1:20'),2:(80,.71,'GT2 1:4 + sikloid 1:20'),3:(20,.75,'sikloid 1:20'),4:(15,.75,'sikloid 1:15'),5:(3,.95,'GT2 1:3'),6:(1,1.,'doğrudan')}
HIZ={1:60,2:20,3:60,4:90,5:90,6:180}; IVME={1:120,2:40,3:120,4:180,5:180,6:360}   # derece/s, derece/s2
R=[]
for i in range(1,7):
    n,e,ad=ORAN[i]; st=statik(i); 
    if i in(4,6): st=9.81e-3*sum(w for g,w,c in M if G.index(g)>=i)*{4:.0,6:.003}[i]
    if i==4: st=9.81e-3*sum(w*abs((c-F[5].Base).x)*1e-3 for g,w,c in M if G.index(g)>=5)   # bilek 90 derece yana kırık, ön kol yatay
    J=atalet(i)+(54e-7*n*n); 
    if i==4: J=sum(w*1e-3*((c-F[5].Base).x*1e-3)**2 for g,w,c in M if G.index(g)>=5)+atalet(4)+54e-7*n*n
    dy=J*math.radians(IVME[i]); ger=st+dy; mot=ger/(n*e); kap=TM*DYN*n*e; R.append(dict(ad=f'A{i}',oran=n,tip=ad,verim=e,statik=round(st,2),dinamik=round(dy,2),gerek=round(ger,2),motor=round(mot,3),kapasite=round(kap,2),emniyet=round(kap/ger,1),hiz=HIZ[i],dev=round(HIZ[i]*n/6),coz=round(1.8/16/n,4)))
F2=[4*R[i]['gerek']*.55/((c['e']*c['N']/c['R'])*(c['N']-1)*c['R']*1e-3) for i,c in((1,kol.MA),(2,kol.MA),(3,kol.MB))]
p=[]
for f,c in zip(F2,(kol.MA,kol.MA,kol.MB)): p.append(round(.418*math.sqrt(f*2*2000*200000/(202000)/(c['t']*c['rp'])),1))
out=dict(kutle={k:round(v) for k,v in gt.items()},toplam=round(sum(gt.values())),TM=round(TM,3),eksen=R,pim_kuvveti=[round(f,1) for f in F2],pim_gerilme=p)
json.dump(out,open('build/tork%s.json'%('' if kol.DUR=='yatay' else '_'+kol.DUR),'w'),ensure_ascii=False); print(json.dumps(out,ensure_ascii=False,indent=0)); sys.stdout.flush(); os._exit(0)
