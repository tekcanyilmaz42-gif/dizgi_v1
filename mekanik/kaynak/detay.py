# -*- coding: utf-8 -*-
"""dizgi_v1 mekanik: vidalar, gerçek kart modelleri, kablo zincirleri, kablolar ve hortum. makine.py tarafından çağrılır."""
import Part, math, os
from FreeCAD import Vector as V, Placement, Rotation
import makine as m
from makine import box,cyl,ring,fuse,cut,poly,add,P,X_,Y_,Z_
KAB=[]; EKSEN=[]; VID={}
SARI,YES,KIR,SIY,BEY,MAV,GRI,TUR=(.95,.8,.1),(.1,.6,.2),(.8,.05,.05),(.05,.05,.06),(.92,.92,.9),(.1,.3,.8),(.45,.46,.48),(.95,.5,.1)
CELIK=(.17,.17,.19); PASL=(.75,.76,.78)
# ================= VİDALAR (DIN 912 alyan) =================
BAS={2:(3.8,2,1.5),2.5:(4.5,2.5,2),3:(5.5,3,2.5),4:(7,4,3),5:(8.5,5,4)}; SOM={2:(4,1.6),2.5:(5,2),3:(5.5,2.4),4:(7,3.2),5:(8,4.7)}
_vc={}
def _alti(s,h): return Part.Face(Part.makePolygon([V(s/math.sqrt(3)*math.cos(math.radians(60*i+30)),s/math.sqrt(3)*math.sin(math.radians(60*i+30)),0) for i in range(7)])).extrude(V(0,0,h))
def _vida(M,L):   # baş altı z=0, gövde -Z
    if (M,L) not in _vc:
        d,k,s=BAS[M]; b=cyl(0,0,0,d/2,k); b=b.makeChamfer(.25,[e for e in b.Edges if abs(e.CenterOfMass.z-k)<1e-6 and len(e.Vertexes)==1])
        a=_alti(s,k); a.translate(V(0,0,k*.42)); g=cyl(0,0,-L,M/2,L); g=g.makeChamfer(M*.1,[e for e in g.Edges if abs(e.CenterOfMass.z+L)<1e-6 and len(e.Vertexes)==1]); _vc[M,L]=b.cut(a).fuse(g).removeSplitter()
    return _vc[M,L]
def _somun(M):
    if M not in _vc: s,h=SOM[M]; _vc[M]=_alti(s,h).cut(cyl(0,0,-1,M/2,h+2)).fuse(ring(0,0,h,s*.42,M/2,.8))
    return _vc[M]
def _koy(sh,p,d): s=sh.copy(); s.Placement=Placement(V(*p),Rotation(Z_,V(*d))); return s
def vida(grup,M,L,p,d,somun=None,pul=False,yer=''):
    """p: baş altı noktası, d: gövdenin gittiği yön; somun: baş altından somuna uzaklık"""
    u=V(*d).normalize(); t=V(*p)
    if pul: r=BAS[M][0]/2+1; w=ring(0,0,0,r,M/2+.15,.8); add(f'Pul M{M:g}',grup,'pul',PASL,_koy(w,t-u*.8,u),f'Pul M{M:g}'); t=t-u*.8
    ad=f'M{M:g}x{L:g} alyan'; add(f'{ad} ({yer})',grup,'vida',CELIK,_koy(_vida(M,L),t,u*-1),f'{ad} (DIN 912)')
    b=S_son(); b['duz']=_koy(cyl(0,0,-L,M/2,L).fuse(cyl(0,0,0,BAS[M][0]/2,BAS[M][1])),t,u*-1); b['kafa']=_koy(cyl(0,0,.02,BAS[M][0]/2-.02,BAS[M][1]-.04),t,u*-1)
    if somun is not None: add(f'M{M:g} somun ({yer})',grup,'vida',PASL,_koy(_somun(M),V(*p)+u*somun,u),f'M{M:g} fiberli somun')
def tsomun(grup,p,d,yer='',M=5):   # T somun: profil kanalında; p profil yüzü, d içeri
    add(f'M{M} T somun ({yer})',grup,'vida',PASL,_koy(fuse(box(-4,-3.9,2.3,4,3.9,3.9),box(-4,-5,3.9,4,5,5.4)).cut(cyl(0,0,2,M/2,5)),p,d),f'M{M} T somun (2020)')
def S_son(): return m.S[-1]
def vidalar():
    WX,WY,H,XP,PL,BA,BU=m.WX,m.WY,m.H,m.XP,m.PL,m.BA,m.BU; W=m.WO
    # tabla
    g='1 Tabla'; x0,y0,x1,y1,t=P['TABLA']
    for x,y in((x0+30,y0+30),(x1-30,y0+30),(x0+30,y1-30),(x1-30,y1-30),(x0+30,55),(x1-30,55)): vida(g,5,16,(x,y,-t-9),(0,0,1),yer='tabla ayağı, rampa somun')
    px,py,pw,ph=P['PCB']
    for sx in(-1,1):
        for sy in(-1,1): vida(g,4,20,(px+sx*60,py+sy*40,6),(0,0,-1),somun=16,pul=True,yer='PCB kelepçesi')
    for x in(-150.,-50.):
        for q in(12,84):
            for y in(-145.,-45.): vida(g,4,20,(x+q,y,6),(0,0,-1),somun=16,yer='şerit besleyici')
    kx,ky=P['KAM_ALT']
    for i in(-34,34):
        for j in(-34,34): vida(g,3,12,(kx+i,ky+j,-t-4),(0,0,1),yer='alt kamera gövdesi')
    zc=-t-41
    for i in(-10.5,10.5):
        for j in(-2.5,10): vida(g,2,5,(kx+i,ky+j,zc+2.6),(0,0,-1),yer='Pi kamera')
    for q in(-10,10):
        for s in(-1,1): vida(g,2.5,8,(kx+q,ky+s*19,zc-1.5),(0,-s,0),yer='kamera tepsisi, odak ayarı')
    # şasi
    g='2 Şasi'; n=0
    for sx in(-1,1):
        for sy in(-1,1):
            xi=sx*(WX-41)
            for k in(-13,13): vida(g,5,25,(xi+k,sy*(WY+18),7),(0,0,-1),somun=17,yer='ayak - tabla')
            for k in(-11,11): vida(g,5,12,(xi+k,sy*(WY+8),H+10),(0,-sy,0),yer='ayak - traversi'); tsomun(g,(xi+k,sy*WY,H+10),(0,-sy,0),'ayak')
            for zz in(H+10,H+30):
                if zz>H+20 and sx<0 and sy<0: continue
                xa,ya=sx*(WX-20),sy*(WY-20)
                vida(g,5,8,(xa-sx*14,ya-sy*4,zz),(0,sy,0),yer='köşe'); tsomun(g,(xa-sx*14,ya,zz),(0,sy,0),'köşe'); vida(g,5,8,(xa-sx*4,ya-sy*14,zz),(sx,0,0),yer='köşe'); tsomun(g,(xa,ya-sy*14,zz),(sx,0,0),'köşe')
            vida(g,4,16,(sx*(WX+11),sy*(WY-7),H+10.6),(-sx,0,0),yer='Y kayış tutucu'); tsomun(g,(sx*WX,sy*(WY-7),H+10.6),(-sx,0,0),'Y kayış tutucu',4)
    # köprü
    g='3 Köprü (Y)'
    for s in(-1,1):
        for b in(10,30): vida(g,5,20,(s*(XP+PL),0,BA+b),(-s,0,0),yer='yan plaka - X kirişi, profil içi diş')
        for a in(-34,34):
            for z in(H+40+W,H-W): vida(g,5,45,(s*(XP+PL),a,z),(-s,0,0),somun=39.2,yer='Y tekeri')
        for a in(-m.YI,m.YI): vida(g,5,25,(s*(XP+PL),a,m.YZ0+7.25),(-s,0,0),somun=19.8,yer='Y avara')
        for a in(-15.5,15.5):
            for b in(-15.5,15.5): vida(g,3,10,(s*XP,a,m.YZP+b),(s,0,0),yer='Y motoru')
        for a in(29.3,38.8): vida(g,2,14,(s*(XP+PL),a,95),(-s,0,0),yer='Y limit anahtarı')
        vida(g,5,20,(s*(XP-10),22,BA+10),(0,-1,0),yer='X kayış tutucu'); tsomun(g,(s*(XP-10),10,BA+10),(0,-1,0),'X kayış tutucu')
        for a in(-9,9): vida(g,4,16,(s*(XP+PL+6),a,177),(-s,0,0),somun=12,yer='tepsi braketi')
        for y in(48,66): vida(g,4,12,(s*(XP-6),y,TZ1),(0,0,-1),somun=7,yer='zincir tepsisi')
    for a in(-12,12): vida(g,4,12,(-(XP+PL+1.7),a,62),(1,0,0),somun=7.7,yer='Y zincir kolu')
    # araba
    g='4 Araba (X)'; PF,YF,YB=m.PF,m.YF,m.YB
    for sx in(-1,1):
        for z in(BU+W,BA-W): vida(g,5,65,(sx*m.TW,PF,z),(0,1,0),somun=54,yer='X tekeri')
    for a in(-m.YI,m.YI): vida(g,5,25,(a,YB+PL,m.XZ0+7.25),(0,-1,0),somun=19.8,yer='X avara')
    for a in(-15.5,15.5):
        for b in(-15.5,15.5): vida(g,3,10,(a,YB,m.XZP+b),(0,1,0),yer='X motoru'); vida(g,3,12,(36+a,-42+b,219),(0,0,1),yer='Z motoru')
    for x in(-56.8,-47.3): vida(g,2,14,(x,YB+PL,163),(0,-1,0),yer='X limit anahtarı')
    for z in m.ZR: vida(g,3,12,(0,PF-3.5,z),(0,1,0),somun=9.5,yer='MGN12 ray')
    for x in(22,50):
        for z in(197,211): vida(g,4,16,(x,PF-6,z),(0,1,0),somun=12,yer='Z motor braketi')
    for z in(149.2,156.5): vida(g,3,16,(57,PF-6,z),(0,1,0),somun=12,yer='üst kamera braketi')
    cx,cy=P['KAM_UST']
    for i in(-17,17):
        for j in(-17,17): vida(g,2,10,(cx+i,cy+j,130.4),(0,0,1),somun=7.6,yer='USB kamera')
    for j in(-22,22): vida(g,3,12,(cx,cy+j,138),(0,0,-1),yer='üst LED tutucu')
    for x in(-30,-19): vida(g,3,16,(x,PF-6,208.4),(0,1,0),somun=12,yer='Z limit tutucu')
    for x in(-27,-17): vida(g,2,10,(x,PF-11,220.7),(0,0,-1),somun=8.9,yer='Z limit anahtarı')
    for x in(28,36): vida(g,3,20,(x,41,188),(0,-1,0),somun=13,yer='X zincir kolu')
    # kızak
    g='5 Kızak (Z)'; z=m.ZT; YS=m.YS
    for x in(-10,10):
        for k in(-10,10): vida(g,3,8,(x,YS-4.5,z+k),(0,1,0),yer='kızak - MGN12H')
    for a in(-15.5,15.5):
        for b in(-15.5,15.5): vida(g,3,12,(-m.CC+a,m.YM+b,z-45),(0,0,1),yer='C motoru')
    for i in(1,3,5,7): q=i*math.pi/4; vida(g,3,16,(36+8*math.cos(q),-42+8*math.sin(q),z-6.5),(0,0,-1),somun=11.5,yer='T8 somun')
    # elektronik
    g='7 Elektronik'
    for lx in(4.5,95.5):
        for ly in(4.5,75.5): x,y,_=ana(lx,ly); vida(g,3,6,(x,y,ZA+1.6),(0,0,-1),yer='ana kart'); vida(g,3,16,(x,y,-10),(0,0,1),yer='ana kart ayağı')
    for a in(3.5,61.5):
        for b in(3.5,52.5): x,y=pi(a,b); vida(g,2.5,6,(x,y,9.4),(0,0,-1),yer='Pi 4'); vida(g,2.5,16,(x,y,-10),(0,0,1),yer='Pi 4 ayağı')
    for x,y in POMPA_V: vida(g,3,20,(x,y,6),(0,0,-1),somun=16,yer='pompa')
    for x,y in ADAP_V: vida(g,3,14,(x,y,-10),(0,0,1),yer='adaptör kapakları')
    for x,y in STOP_V: vida(g,3,14,(x,y,-10),(0,0,1),yer='acil stop kutusu')
# ================= KARTLAR =================
KRT=[]   # (ad, grup, kart türü, Placement)
YK=lambda lx,ly:(lx-25.,25.-ly)
def kart_poz(c,n,up): n,up=V(*n),V(*up); ex=up.cross(n); return Placement(V(*c),Rotation(ex,up,n,'ZXY'))
B={}
def kart(ad,grup,c,n,up):
    pl=kart_poz(c,n,up); B[ad]=(pl,grup); KRT.append((ad+' yardımcı kart',grup,'yardimci_kart',pl))
def bw(ad,lx,ly,h=0): a,b=YK(lx,ly); return B[ad][0].multVec(V(a,b,1.6+h))
def bd(ad,v): return B[ad][0].Rotation.multVec(V(*v))
AX0,AY0,ZA=-158.,224.,40.      # ana kart sol ön köşesi ve alt yüzü (Pi 4'ün üstünde ikinci kat)
def ana(lx,ly,h=0): return V(AX0+lx,AY0+80-ly,ZA+1.6+h)
PX0,PY0=-151.,239.
def pi(a,b): return (PX0+a,PY0+b)
STOP=(-285.,318.); STOP_V=[(STOP[0]+a,STOP[1]+b) for a in(-23,23) for b in(-23,23)]
POMPA_V=[(-231.,271.2),(-231.,298.8)]; ADAP_V=[(x,y) for x in(-241.,-32.5) for y in(312.,342.)]
RENK=[(('PCB',),(.03,.22,.12)),(('C_0','CP_Elec'),(.72,.58,.42)),(('CP_Radial',),(.1,.12,.35)),(('R_0','SOT','D_','TO-','QFN','VQFN','L_','SOIC','TI_','HTSOP','Fuse','PinHeader','MSOP'),(.06,.06,.07)),(('JST',),(.93,.91,.82)),(('Terminal','Phoenix'),(.1,.5,.2)),(('LED',),(.9,.95,.8)),(('USB',),(.7,.71,.73)),(('ESP','SW_'),(.75,.76,.78)),(('TJA',),(.1,.25,.55))]
def kart_modeli(tur):
    """STEP kartını renk gruplarına ayrılmış gövdeler olarak döndürür; dosya yoksa None"""
    import FreeCAD as App, Import
    for k in(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'),'/mnt/user-data/uploads/dizgi_v1'):
        f=os.path.join(k,tur,tur+'.step')
        if os.path.isfile(f): break
    else: return None
    akt=App.ActiveDocument; d=App.newDocument('gecici',hidden=True); Import.insert(f,d.Name); G={}
    def gez(o,pl):
        q=pl.multiply(o.Placement)
        if o.TypeId=='App::Part':
            for c in o.Group: gez(c,q)
        elif o.TypeId.startswith('Part::') and o.Shape.Faces:
            l=o.Label+' '+' '.join(p.Label for p in o.InList); r=(.03,.22,.12) if 'PCB' in l.upper() and 'MODUL' not in l.upper() else next((c for ks,c in RENK if any(x in l for x in ks)),(.55,.56,.58))
            s=o.Shape.copy(); s.Placement=q; G.setdefault(r,[]).append(s)
    for o in d.RootObjects:
        if o.TypeId in('App::Part','Part::Feature'): gez(o,Placement())
    t=V(-125,85,0) if tur=='yardimci_kart' else V(-60,130,0); R=[]
    for r,L in G.items(): c=Part.makeCompound(L); c.translate(t); R.append((r,c))
    App.closeDocument(d.Name)
    if akt: App.setActiveDocument(akt.Name)
    return R
# ================= KABLO GEOMETRİSİ =================
def yuvarla(pts,r0):   # köşeleri yaylı yol -> sık nokta listesi
    p=[V(*q[:3]) for q in pts]; r=[q[3] if len(q)>3 else r0 for q in pts]; n=len(p); T=[0]*n; A=[0]*n
    for i in range(1,n-1):
        a=(p[i-1]-p[i]).normalize(); b=(p[i+1]-p[i]).normalize(); A[i]=math.pi-a.getAngle(b); T[i]=r[i]*math.tan(A[i]/2) if A[i]>1e-3 else 0
    for i in range(1,n-1):   # sığmazsa küçült
        for j,k in((i-1,i),(i,i+1)):
            L=(p[k]-p[j]).Length; s=T[j]+T[k]
            if s>L: f=L/s*.999; T[j]*=f; T[k]*=f
    o=[p[0]]
    def duz(b):
        a=o[-1]; L=(b-a).Length; k=max(1,int(L/14))
        for i in range(1,k+1):
            if L>1e-6: o.append(a+(b-a)*(i/k))
    for i in range(1,n-1):
        if A[i]<1e-3 or T[i]<1e-3: duz(p[i]); continue
        a=(p[i-1]-p[i]).normalize(); b=(p[i+1]-p[i]).normalize(); R=T[i]/math.tan(A[i]/2); s=p[i]+a*T[i]; duz(s)
        c=p[i]+(a+b).normalize()*(R/math.cos(A[i]/2)); u=(s-c); w=(p[i]+b*T[i]-c); k=max(2,int(A[i]/.3)); om=u.getAngle(w)
        for j in range(1,k+1): f=j/k; o.append(c+u*(math.sin((1-f)*om)/math.sin(om))+w*(math.sin(f*om)/math.sin(om)))
    duz(p[-1]); q=[o[0]]
    for a in o[1:]:
        if (a-q[-1]).Length>.8: q.append(a)
    return q
def yumusat_yol(q,ad=5.,tur=4):   # eşit aralıkla örnekle, köşeleri yumuşat (kablonun doğal esnekliği); uçlar sabit
    s=[0]
    for a,b in zip(q,q[1:]): s.append(s[-1]+(b-a).Length)
    n=max(6,int(s[-1]/ad)); o=[]; j=0
    for i in range(n+1):
        t=s[-1]*i/n
        while j<len(s)-2 and s[j+1]<t: j+=1
        o.append(q[j]+(q[j+1]-q[j])*((t-s[j])/(s[j+1]-s[j])))
    for _ in range(tur): o=[o[0],o[1]]+[(o[i-1]+o[i+1])*.25+o[i]*.5 for i in range(2,n-1)]+[o[-2],o[-1]]
    r=[o[0]]   # düz bölümlerde nokta seyrelt
    for i in range(1,n):
        if (o[i]-r[-1]).Length>13 or (o[i]-r[-1]).getAngle(o[i+1]-o[i])>.035 or i in(1,n-1): r.append(o[i])
    return r+[o[-1]]
def boru(pts,d,ic=0):   # noktalar -> boru: burulmasız çerçeveli çemberler arasında düz geçişli tek katı
    n=len(pts); t=(pts[1]-pts[0]).normalize(); a=t.cross(Z_ if abs(t.z)<.8 else X_).normalize(); W=[]
    for i in range(n):
        t=(pts[min(i+1,n-1)]-pts[max(i-1,0)]).normalize(); a=(a-t*a.dot(t)).normalize(); c=Part.makeCircle(d/2); c.Placement=Placement(pts[i],Rotation(a,t.cross(a),t,'ZXY')); W.append(Part.Wire(c))
    try: s=Part.makeLoft(W,True,True)
    except Exception: s=None
    if s is None or not s.Solids: BORU.append('silindir'); return Part.makeCompound([Part.makeCylinder(d/2,(q-p).Length,p,q-p) for p,q in zip(pts,pts[1:])])
    if s.Volume<0: s.reverse()
    return s
BORU=[]
def ara(q,s,t):
    for i in range(1,len(q)):
        if s[i]>=t: return q[i-1]+(q[i]-q[i-1])*((t-s[i-1])/(s[i]-s[i-1]))
    return q[-1]
SPI=[]
def spiral(ad,grup,pts,D,r=16):   # oluklu (spiral) kablo borusu; 'duz' denetim ve STEP için sade hali
    q=yumusat_yol(yuvarla(pts,r)); c=Part.BSplineCurve(); c.interpolate(q); L=c.length(); n=int(L/6); W=[]
    for i in range(n):
        for a,k in((0,0),(2.6,0),(3.2,1),(5.4,1)): W.append((i*6+a,k))
    W.append((L,0)); pr=[c.parameterAtDistance(min(a,L)) for a,_ in W]; ps=[c.value(p) for p in pr]; t0=c.tangent(pr[0])[0]; a=t0.cross(Z_ if abs(t0.z)<.8 else X_).normalize(); ws=[]
    for p,(u,k),pt in zip(pr,W,ps):
        t=c.tangent(p)[0]; a=(a-t*a.dot(t)).normalize(); ci=Part.makeCircle(D/2-k*.9); ci.Placement=Placement(pt,Rotation(a,t.cross(a),t,'ZXY')); ws.append(Part.Wire(ci))
    s=Part.makeLoft(ws,True,True); s.reverse() if s.Volume<0 else None
    add(ad,grup,'kılıf',(.09,.09,.1),s,f'Spiral kablo borusu {D:g} mm'); m.S[-1]['duz']=boru(q,D); SPI.append((ad,D,L))
def kablo(ad,grup,pts,renk,d=1.7,r=12,u0=None,u1=None,burgu=0,kilif=None,tip='',nereden='',kes=None,yay=16,sar=True):
    """u0/u1: uçtaki pin konumları (damar sırasıyla). burgu: burulma adımı mm. kilif: (çap, renk) tek kılıf"""
    q=yumusat_yol(yuvarla(pts,r)); s=[0]
    for i in range(1,len(q)): s.append(s[-1]+(q[i]-q[i-1]).Length)
    L=s[-1]; EKSEN.append((ad,grup,q))
    if kilif: add(ad,grup,'kablo',kilif[1],boru(q,kilif[0]),ad)
    n=len(renk) if renk else 0
    if not kilif:
        t=(q[1]-q[0]).normalize(); a=t.cross(Z_ if abs(t.z)<.8 else X_).normalize(); fr=[]
        for i in range(len(q)):
            t2=(q[min(i+1,len(q)-1)]-q[max(i-1,0)]).normalize(); a=(a-t2*a.dot(t2)).normalize(); fr.append((a,t2.cross(a)))
        rb=0 if n==1 else d/2 if n==2 else d*.6 if n==3 else d*.72
        dk=2*(rb+d/2)+.7 if n>1 else 0; E=[] ; so=20 if u0 else 0; si=L-(20 if u1 else 0); sr=n>1 and si-so>12 and sar
        for k in range(n):
            o=[]
            for i,(x,y) in enumerate(fr):
                th=2*math.pi*(k/n+(s[i]/burgu if burgu else 0)); g=lambda z:.5+.5*math.cos(math.pi*z/yay) if z<yay else 0
                f0=g(s[i]) if u0 else 0; f1=g(L-s[i]) if u1 else 0; b=q[i]+(x*(rb*math.cos(th))+y*(rb*math.sin(th)))*(1-min(1,f0+f1))
                if f0: b=b+(V(*u0[k])-q[0])*f0
                if f1: b=b+(V(*u1[k])-q[-1])*f1
                o.append(b)
            if not sr: E.append((k,o)); continue
            i0=max([i for i in range(len(q)) if s[i]<=so+1] or [0])+1; i1=min([i for i in range(len(q)) if s[i]>=si-1] or [len(q)-1])-1
            if u0 and i0>=1: E.append((k,o[:i0+1]))
            if u1 and i1<=len(q)-2: E.append((k,o[i1:]))
        for j,(k,o) in enumerate(E): add(f'{ad} damar {j+1}',grup,'kablo',renk[k],boru(o,d),ad)
        if sr:
            w=[ara(q,s,so)]+[p for p,t_ in zip(q,s) if so+2<t_<si-2]+[ara(q,s,si)]; add(f'{ad} kılıfı',grup,'kablo',(.07,.07,.08),boru(w,dk),ad)
    if tip: KAB.append((ad,nereden,tip,L,kes))
    return L
def fis(ad,grup,pinler,n,w=5.,h=6.4,renk=(.95,.93,.86)):   # JST fişi: pinler dünya noktaları (soket üst yüzünde)
    a=V(*pinler[0]); b=V(*pinler[-1]); n=V(*n); e=(b-a).normalize(); L=(b-a).Length+3.9; c=(a+b)*.5
    s=box(-L/2,-w/2,0,L/2,w/2,h); ds=[]
    N=len(pinler)
    for i in range(N): x=-(b-a).Length/2+(b-a).Length*i/(N-1); ds+=[cyl(x,0,h-3,1.0,4)]
    s=s.cut(ds); s.Placement=Placement(c,Rotation(e,n.cross(e),n,'ZXY')); add(ad,grup,'fiş',renk,s,'JST fişi')
def xh(ad,k,pts_,n,h=10.4):   # soket pinleri -> (fiş çıkış noktaları)
    return [p+n*h for p in pts_]
# ---------- kablo zinciri ----------
CR,CW,CH,PIT=28.,22.,15.,20.; TZ1=203.
def bakla():
    b=box(-PIT/2+.3,-CW/2,-CH/2,PIT/2-.3,CW/2,CH/2).cut([box(-PIT,-CW/2+3,-CH/2+2,PIT,CW/2-3,CH/2-2),box(-4,-CW/2+3,-CH,4.5,CW/2-3,CH)]); 
    return fuse(b,cyl(-PIT/2+4.5,-CW/2-.8,0,4,1,Y_),cyl(-PIT/2+4.5,CW/2-.2,0,4,1,Y_)).cut([cyl(-PIT/2+4.5,-CW/2-1,0,1.6,1.4,Y_),cyl(-PIT/2+4.5,CW/2-.4,0,1.6,1.6,Y_)])
def zincir(ad,grup,f,e,L,z0,yon,yan):
    """f sabit uç, e hareketli uç (yon ekseninde), dönüş +yon tarafında; yan: enine konum. Döndürür: dönüş merkezi"""
    xb=(L-math.pi*CR+f+e)/2; N=int(round(L/PIT)); B_=bakla(); R=[]
    for i in range(N):
        s=(i+.5)*L/N; a=xb-f
        if s<a: x,z,t=f+s,0,0
        elif s<a+math.pi*CR: t=(s-a)/CR; x,z=xb+CR*math.sin(t),CR-CR*math.cos(t)
        else: x,z,t=xb-(s-a-math.pi*CR),2*CR,math.pi
        q=B_.copy(); q.Placement=Placement(V(x,0,z),Rotation(Y_,-math.degrees(t))); R.append(q)
    c=Part.makeCompound(R)
    if yon=='-y': c.Placement=Placement(V(yan,0,z0),Rotation(Z_,-90))   # +x -> -y
    else: c.Placement=Placement(V(0,yan,z0),Rotation())
    add(ad,grup,'zincir',(.09,.09,.1),c,'Kablo zinciri 10x15 mm, R28, baklası 20 mm'); m.S[-1]['nt']=f'{ad}: {N} bakla'; return xb
# ================= KABLAJ =================
def kablaj():
    kx,ky_,kz=P['KONUM']; g1,g3,g4,g7='8 Sabit kablolama','3 Köprü (Y)','4 Araba (X)','8 Sabit kablolama'
    CANR=[SARI,YES,KIR,SIY]; T4='CANH/CANL + 12V/GND, 4x AWG22, CAN çifti bükümlü'
    # ---- zincirler ----
    YF_,YE=37.5,10.; XF,XE=10.,10.; YL,XL=220.,300.; XC,YC=-292.,57.
    yb=-zincir('Y kablo zinciri',g1,-YF_,-(ky_+YE),YL,CH/2+1.4,'-y',XC); xb=zincir('X kablo zinciri',g3,XF,kx+XE,XL,TZ1+CH/2+1.4,'x',YC)
    zy0,zy1=CH/2+1.4,CH/2+1.4+2*CR; zx0,zx1=TZ1+CH/2+1.4,TZ1+CH/2+1.4+2*CR
    # zincir içi yanal konumlar
    LY={'hat':(-4.9,0),'usb':(-.8,-1.8),'led':(-.9,2.1),'hor':(4.3,0)}
    def ycz(k):   # Y zinciri içi: arkadan sabit uca, öne, dönüş, hareketli uçtan arkaya (dünya)
        a,h=LY[k]; r=CR-h; x=XC+a; return [(x,YF_+12,zy0+h),(x,yb-r,zy0+h,r),(x,yb-r,zy1-h,r),(x,ky_+YE+4,zy1-h)]
    def xcz(k): a,h=LY[k]; r=CR-h; y=YC+a; return [(XF-6,y,zx0+h),(xb+r,y,zx0+h,r),(xb+r,y,zx1-h,r),(kx+XE+2,y,zx1-h)]
    # ---- soket noktaları ----
    def pin4(ad,j): lx={1:3.9,2:47.0}[j]; return [bw(ad,lx,21.25+2.5*i,10.2) for i in range(4)]
    def orta(L): s=V(0,0,0); [s.__iadd__(q) if 0 else None for q in L]; return V(sum(q.x for q in L)/len(L),sum(q.y for q in L)/len(L),sum(q.z for q in L)/len(L))
    def son(L,n,k=14): c=orta(L)+n*3; return [tuple(c),tuple(c+n*k)]
    def yfis(ad,j,grup): L=pin4(ad,j); n=bd(ad,(0,0,1)); fis(f'{ad} J{j} fişi',grup,[p-n*4.2 for p in L],n); return [p+n*1.2 for p in L],n
    def aux(ad,grup): L=[bw(ad,41.3+2.5*i,46.34,10.2) for i in range(3)]; n=bd(ad,(0,0,1)); fis(f'{ad} AUX fişi',grup,[p-n*4.2 for p in L],n); return [p+n*1.2 for p in L],n
    def phm(ad,grup,mot):   # motor kablosu: motor yan soketi -> J4
        L=[bw(ad,12.8+2*i,46.7,8.6) for i in(0,2,3,5)]; T=[bw(ad,12.8+2*i,46.7,8.6) for i in range(6)]; n=bd(ad,(0,0,1)); asg=bd(ad,(0,-1,0)); e=bd(ad,(1,0,0)); fis(f'{ad} motor fişi',grup,[p-n*3.2 for p in T],n,4.4,5,(.96,.95,.9))
        L=[p+n*1.2 for p in L]; c=B[ad][0].multVec(V(0,0,0)); s0=c+n*-(10+6)+asg*21.15
        k=box(-7.5,-3.2,0,7.5,3.2,6.5); k.Placement=Placement(s0,Rotation(e,n,asg,'ZXY')); add(f'{ad} motor soketi',grup,'alt',(.95,.94,.9),k); u=[s0+asg*7.5+e*(-3+2*i) for i in range(4)]
        o1=orta(L); o0=orta(u); add_=asg*13
        kablo(f'{ad} motor kablosu',grup,[tuple(o0),tuple(o0+asg*6),tuple(o0+asg*9+n*14+e*3),tuple(o1+asg*13+n*4),tuple(o1+asg*5+n*11),tuple(o1)],[SIY,YES,KIR,MAV],1.3,7,u,L,sar=False,tip='Motor sargıları, 4x AWG24, XH/PH uçlu',nereden=f'{ad} motoru -> {ad} kartı J4',yay=9)
    globals()['PHM']=phm; globals()['ORTA']=orta
    for ad,g in(('Y','3 Köprü (Y)'),('Y2','3 Köprü (Y)'),('X',g4),('Z',g4),('C','5 Kızak (Z)')): phm(ad,g,None)
    # ---- 1. CAN + 12V hattı: tek soket ----
    # tabla borusu merkezleri
    zk=8.7; K1=[(4,209,zk+.3),(-177.5,209,zk+.3),(-177.5,226,zk)]; K2=[(-177.5,216,zk),(-177.5,237.5,zk,10),(-292,237.5,zk),(-292,64,zk)]
    spiral('Kablo borusu 1 (tabla ön)',g1,K1,17,14); spiral('Kablo borusu 2 (tabla - Y zinciri)',g1,K2,14.5,14); spiral('Kablo borusu 3 (pompa grubu)',g1,[(-173,213,8),(-168,229,6.6),(-168,254,6.6)],11,12)
    def sol(a,b,y0=209):   # borunun içinden sola: a yanal, b düşey kaçıklık
        return [(-177.5+a,y0-a,zk+b),(-177.5+a,237.3-a,zk+b,13),(-292+a,237.3-a,zk+b,13),(-292+a,70,zk+b)]
    # hat ayırıcı: 3 soket birbirine paralel, ana karttan tek 4 telli kablo gelir
    hx0,hy0=10.,206.; add('Hat ayırıcı kart',g1,'elektronik',m.R_PCB,box(hx0,hy0,4,hx0+44,hy0+24,5.6).cut([cyl(hx0+a,hy0+b,3,1.7,4) for a,b in((3.5,3.5),(40.5,3.5),(3.5,20.5),(40.5,20.5))]),'Hat ayırıcı kart (3x JST XH 4 paralel)'); add('Hat ayırıcı ayakları',g1,'baskı',m.R_BASKI,box(hx0,hy0,0,hx0+44,hy0+24,1.6).fuse([cyl(hx0+a,hy0+b,1.6,3,2.4) for a,b in((3.5,3.5),(40.5,3.5),(3.5,20.5),(40.5,20.5))]).cut([cyl(hx0+a,hy0+b,-1,1.25,8) for a,b in((3.5,3.5),(40.5,3.5),(3.5,20.5),(40.5,20.5))]),'Hat ayırıcı altlığı')
    for a in(3.5,40.5):
        for b in(3.5,20.5): vida(g1,3,6,(hx0+a,hy0+b,5.6),(0,0,-1),yer='hat ayırıcı')
    HA=[]
    for i,xs in enumerate((hx0+10.5,hx0+22,hx0+33.5)):
        pn=[V(xs,hy0+8.25+2.5*k,16) for k in range(4)]; add(f'Hat ayırıcı soketi {i+1}',g1,'alt',(.95,.94,.88),box(xs-2.9,hy0+5.8,5.6,xs+2.9,hy0+18.2,11.6)); fis(f'Hat ayırıcı fişi {i+1}',g1,[p-Z_*4.2 for p in pn],Z_); HA.append([p+Z_*1.2 for p in pn])
    globals()['HA_']=HA
    J3=[ana(89.2-2.5*i,75,10.2) for i in range(4)]; fis('Ana kart J3 fişi',g1,[p-Z_*4.2 for p in J3],Z_); J3=[p+Z_*1.2 for p in J3]; c=orta(J3); o=orta(HA[0])
    kablo('Hat 0: ana kart - ayırıcı',g1,[tuple(c),tuple(c+Z_*11),(c.x+1,212,c.z+3),(c.x+8,209,14),(-20,209,10),(2,210,14),(o.x-3,o.y-2,o.z+12),tuple(o)],CANR,1.7,9,J3,HA[0],burgu=45,tip=T4,nereden='Ana kart J3 -> hat ayırıcı (karttan çıkan tek hat)')
    c=orta(HA[1]); U,n=yfis('Y',1,g3)
    kablo('Hat 1a: ana kart - Y zinciri',g1,[tuple(c),tuple(c+Z_*11),(c.x-8,c.y-6,c.z+10),(4,207,14),(-14,207,zk)]+sol(-2.2,1.6)+[(XC-4.9,YF_+22,zy0)]+ycz('hat')[1:] if 0 else [tuple(c),tuple(c+Z_*11),(c.x-8,c.y-6,c.z+10),(4,207,14),(-14,207,zk)]+sol(-2.2,1.6)+ycz('hat'),CANR,1.7,12,HA[1],burgu=45,tip=T4,nereden='Hat ayırıcı -> Y kartı J1 (zincir çıkışına kadar)')
    o=orta(U); x=XC-4.9; kablo('Hat 1b: Y zinciri - Y kartı',g3,[(x,YE+4,zy1),(x,YE+22,zy1),(-318,44,72),(-346,40,88),(o.x-12,o.y+2,o.z-4),tuple(o)],CANR,1.7,11,None,U,burgu=45,tip=T4,nereden='1a devamı (tek parça kablo)')
    KY=78.; kz_=TZ1+8.1
    KB1=[(XC,YE+6,zy1),(XC,40,zy1+1),(-291.5,66,100),(-294,KY,170),(-294,KY,kz_+3,11),(-250,KY,kz_)]
    spiral('Kablo borusu 4 (köprü)',g3,KB1+[(250,KY,kz_),(294,KY,kz_+3,11),(294,KY-3,186)],15,18); spiral('Kablo borusu 5 (X zinciri girişi)',g3,[(-72,KY,kz_),(-50,KY,kz_),(-24,YC,zx0),(5,YC,zx0)],14,18)
    U,n=yfis('Y',2,g3); W,n2=yfis('Y2',1,g3); a,b=orta(U),orta(W); ly=KY-2
    kablo('Hat 2: Y - Y2',g3,[tuple(a),tuple(a+n*12),(a.x-4,a.y+6,146),(-306,46,150),(-294,ly-5,172),(-294,ly,kz_+1,11),(-250,ly,kz_-2.5),(250,ly,kz_-2.5),(294,ly,kz_+1,11),(294,ly-6,182),(306,40,165),(b.x+8,b.y,150),tuple(b+n2*12),tuple(b)],CANR,1.7,13,U,W,burgu=45,tip=T4,nereden='Y kartı J2 -> Y2 kartı J1, tepsi üstünden')
    U,n=yfis('Y2',2,g3); a=orta(U); yh=YC-4.9
    kablo('Hat 3a: Y2 - X zinciri',g3,[tuple(a),tuple(a+n*12),(a.x+4,a.y+8,146),(310,54,165),(294,KY-1,182),(294,KY+2,kz_+4,11),(250,KY+2,kz_+2),(-4,KY+2,kz_+2),(-28,KY+1,kz_+3),(-38,68,kz_+3,8),(-26,yh,zx0+1)]+xcz('hat'),CANR,1.7,11,U,burgu=45,tip=T4,nereden='Y2 kartı J2 -> X kartı J1 (zincir çıkışına kadar)')
    U,n=yfis('X',1,g4); a=orta(U); kablo('Hat 3b: X zinciri - X kartı',g4,[(XE+2,yh,zx1),(-10,yh,zx1),(-24,yh+20,zx1-2),(-20,98,256),(6,108,225),(a.x,a.y+11,a.z+13),tuple(a+n*8),tuple(a)],CANR,1.7,11,None,U,burgu=45,tip=T4,nereden='3a devamı (tek parça kablo)')
    U,n=yfis('X',2,g4); W,n2=yfis('Z',1,g4); a,b=orta(U),orta(W)
    kablo('Hat 4: X - Z',g4,[tuple(a),tuple(a+n*11),(a.x-6,a.y+12,205),(a.x-6,98,230),(a.x-4,50,236),(-6,6,240),(8,0,272),(30,-6,304),(b.x-2,b.y+12,308),(b.x,b.y,b.z+15),tuple(b)],CANR,1.7,11,U,W,burgu=45,tip=T4,nereden='X kartı J2 -> Z kartı J1')
    U,n=yfis('Z',2,g4); W=[p+Z_*kz for p in pin4('C',1)]; fis('C J1 fişi','5 Kızak (Z)',[p-Z_*4.2 for p in pin4('C',1)],Z_); W=[p+Z_*1.2 for p in W]; a,b=orta(U),orta(W); tepe=300-kz*-.15
    kablo('Hat 5: Z - C (servis paylı)',g4,[tuple(a),tuple(a+Z_*12),(a.x-14,a.y-1,a.z+20),(a.x-48,a.y,a.z+10+kz*.3),(b.x-14,b.y,b.z+50),(b.x-6,b.y,b.z+20),tuple(b+Z_*7),tuple(b)],CANR,1.7,13,U,W,burgu=45,tip=T4,nereden='Z kartı J2 -> C kartı J1; C kartında 120R jumper takılı')
    # ---- 2. hava hortumu ----
    sf=(.75,.88,.95); hx,hy=XC+4.3,YC+4.3
    T0=(-288.,253.,8); kablo('Hortum 1: T parça - Y zinciri',g1,[(T0[0],T0[1]-5,8),(T0[0],226,zk),(-289,80,zk)]+ycz('hor'),None,kilif=(6,sf),r=14,tip='Silikon hortum 4x6 mm',nereden='T parça -> kanül (tek parça)')
    kablo('Hortum 2: köprü',g3,[(hx,YE+4,zy1),(hx,42,zy1),(-289.5,66,100),(-292.5,KY,172),(-292.5,KY+1,kz_+2,11),(-250,KY+1.5,kz_),(-52,KY+1.5,kz_),(-24,hy,zx0)]+xcz('hor'),None,kilif=(6,sf),r=17,tip='Silikon hortum 4x6 mm',nereden='1 devamı')
    YM=m.YM; zt=m.ZT-15+kz
    kablo('Hortum 3: X zinciri - kanül',g4,[(XE+2,hy,zx1),(-14,hy,zx1),(-28,30,264),(-20,-20,276),(-4,YM,268),(0,YM,235),(0,YM,zt)],None,kilif=(6,sf),r=22,tip='Silikon hortum 4x6 mm',nereden='2 devamı, uçta servis payı')
    add('T bağlantı 4 mm',g1,'satın',BEY,fuse(cyl(T0[0],T0[1]-9,8,2.1,24,Y_),cyl(T0[0],T0[1]-3,8,4,12,Y_),cyl(T0[0],T0[1]+3,8,2.1,11,X_),cyl(T0[0],T0[1]+3,8,3.6,6,X_)),'Hortum T parçası 4 mm')
    add('Hortum 4 (T - valf)',g1,'kablo',sf,ring(-280.5,254.6,8,3,2,9,X_),'Hortum 4')
    KAB.append(('Hortum 4','T parça -> valf COM','Silikon hortum 4x6 mm',12,30))
    kablo('Hortum 5: T - basınç sensörü',g1,[(T0[0],T0[1]+12,8),(T0[0],271,10),(-284,277,30),(-268,266,42),(-230,257,42),(-212,253,37),(-212,253,8)],None,kilif=(6,sf),r=9,tip='Silikon hortum 4x6 mm',nereden='T parça -> XGZP6847A')
    kablo('Hortum 6: valf NC - pompa',g1,[(-253,264,8),(-253,277,9),(-252,280,30),(-240,284.6,47),(-198,285,48),(-198,285,31)],None,kilif=(6,sf),r=8,tip='Silikon hortum 4x6 mm',nereden='Valf NC -> pompa emiş ağzı, arada T parça 2')
    T2=(-222.,284.8,47.6); add('T bağlantı 4 mm (kol)',g1,'satın',BEY,fuse(cyl(T2[0]-7,T2[1],T2[2],4,14,X_),cyl(T2[0],T2[1],T2[2],3.6,-7,Y_),cyl(T2[0],T2[1],T2[2],2.1,-13,Y_)),'Hortum T parçası 4 mm')
    # ---- 3. USB ----
    uc=ana(100,34.2,5.1); kb=(.12,.12,.13)
    def uca(x,y,z,ad,gr=g1): s=fuse(box(x-6,y-6,z-2.3,x+8,y+6,z+2.3),box(x+8,y-7.5,z-4,x+26,y+7.5,z+4)); add(ad,gr,'fiş',(.14,.14,.15),s,'USB-A fiş')
    up=[pi(88,27),pi(88,9)]; uca(*up[0],20.4,'USB-A fişi (köprü)'); uca(*up[1],20.4,'USB-A fişi (kamera)')
    add('USB-C fişi (ana kart)',g1,'fiş',(.14,.14,.15),fuse(box(uc.x-5,uc.y-4.2,uc.z-1.2,uc.x+1,uc.y+4.2,uc.z+1.2),box(uc.x+1,uc.y-5.5,uc.z-3,uc.x+21,uc.y+5.5,uc.z+3)),'USB-C fiş')
    x=up[0][0]+25; kablo('USB: ana kart - Pi 4',g1,[(uc.x+20,uc.y,uc.z),(uc.x+37,uc.y,uc.z),(x+20,up[0][1],20.4),(x,up[0][1],20.4)],None,kilif=(4,kb),r=11,tip='USB-C - USB-A veri kablosu, kısa',nereden='Ana kart J5 -> Pi 4 USB, hazır kısa kablo',kes=150)
    ux=XC-.8; hz=zy0-1.8; kablo('USB kamera 1: Pi - Y zinciri',g1,[(x,up[1][1],20.4),(x+15,up[1][1],20.4),(x+17,228,9),(x+6,209,zk-2)]+sol(1.6,-2)+ycz('usb'),None,kilif=(3.5,kb),r=11,tip='USB 2.0 kamera kablosu',nereden='Pi 4 USB -> üst kamera (tek parça)')
    kablo('USB kamera 2: köprü',g3,[(ux,YE+4,zy1+1.8),(ux,41,zy1+1.8),(-293.5,64,100),(-296,KY,172),(-296,KY-1,kz_+5,11),(-250,KY-1,kz_+3),(-52,KY-1,kz_+3),(-24,YC-.8,zx0-1.8)]+xcz('usb'),None,kilif=(3.5,kb),r=14,tip='USB 2.0 kamera kablosu',nereden='1 devamı')
    spiral('Kablo borusu 6 (üst kamera)',g4,[(-7,YC-2,zx1-.5),(-16,33.5,251),(10,7.5,230.3),(66,5.5,230.3),(68,-16,203.5),(66.8,-28,158.5),(65.2,-54,150.5)],8.5,11); cx,cy=P['KAM_UST']; kablo('USB kamera 3: araba',g4,[(XE+2,YC-.8,zx1+1.8),(-8,YC-.8,zx1),(-16,34,252),(10,8,231),(67,6,231),(69,-16,205),(68,-28,160),(66,-60,151),(56,-72,149),(cx,cy+14.5,148),(cx,cy+14.5,136)],None,kilif=(3.5,kb),r=11,tip='USB 2.0 kamera kablosu',nereden='2 devamı'); add('Kamera fişi',g4,'fiş',BEY,box(cx-6,cy+12,132.2,cx+6,cy+17,137.5),'JST fişi')
    # ---- 4. LED halkaları ----
    def anafis(ad,lx,n,yn=1): L=[ana(lx+2.5*i,75,10.2) for i in range(n)]; fis(f'Ana kart {ad} fişi',g1,[p-Z_*4.2 for p in L],Z_); return [p+Z_*1.2 for p in L]
    KS=[KIR,SIY]; L=anafis('J9',31.2,2); c=orta(L); x=XC-.9
    kablo('LED üst 1: ana kart - Y zinciri',g1,[tuple(c),tuple(c+Z_*9),(c.x,213,c.z),(c.x-4,210,zk+2)]+sol(-.8,-3.6)+[(x,72,9)]+ycz('led'),KS,1.3,10,L,tip='2x AWG24',nereden='Ana kart J9 -> üst LED halkası (tek parça)')
    kablo('LED üst 2: köprü',g3,[(x,YE+4,zy1-2.6),(x,40,zy1-2),(-291,64,100),(-294,KY-3,172),(-294,KY-3.5,kz_+3,11),(-250,KY-3.5,kz_+.5),(-52,KY-3.5,kz_+.5),(-24,YC-.9,zx0+2.6)]+xcz('led'),KS,1.3,13,tip='2x AWG24',nereden='1 devamı')
    kablo('LED üst 3: araba',g4,[(XE+2,YC-.9,zx1-2.6),(-6,YC-.9,zx1-2),(-15,33,250),(10,7,229.5),(65,5,229.5),(67,-16,202),(65.8,-28,157),(64.4,-57,149),(63.2,cy-10,140),(63.2,cy,124),(cx+20,cy,116.6),(cx+17,cy,117.2)],KS,1.3,8,tip='2x AWG24',nereden='2 devamı')
    kxa,kya=P['KAM_ALT']; L=anafis('J10',40.2,2); c=orta(L); 
    kablo('LED alt',g1,[tuple(c),tuple(c+Z_*8),(c.x,212,c.z-2),(c.x-4,210,zk),(-170,211,zk),(-167,232,7),(-167,252,6),(-159,264.5,3),(-159,264.5,-13),(-138,236,-13),(kxa-62,kya+120,-13),(kxa-52,kya,-17),(kxa-30,kya,-20),(kxa-30,kya,-12.2)],KS,1.3,8,L,tip='2x AWG24',nereden='Ana kart J10 -> alt LED halkası, tabla altından')
    # ---- 5. pompa, valf, sensör, acil stop ----
    L=anafis('J7',13.2,2); c=orta(L); kablo('Pompa',g1,[tuple(c),tuple(c+Z_*7),(c.x,212,c.z-3),(c.x-4,210,zk+3),(-172,211,zk+2),(-169,232,8),(-169,254,7),(-172,264.5,3),(-240,264.5,3),(-247,270,6),(-249,284,15),(-244,285,16)],KS,1.5,7,L,tip='2x AWG22',nereden='Ana kart J7 -> pompa motoru')
    L=anafis('J8',22.2,2); c=orta(L); kablo('Valf',g1,[tuple(c),tuple(c+Z_*8),(c.x,212,c.z-1),(c.x-4,209,zk+1),(-177,210,zk+1),(-177,236,zk+2),(-220,238,zk+2),(-230,243.5,14),(-234.5,247,16),(-240,251,27),(-246,252,26),(-246,252,15)],KS,1.3,6,L,tip='2x AWG24',nereden='Ana kart J8 -> valf bobini')
    L=anafis('J6',50,3); c=orta(L); kablo('Basınç sensörü',g1,[tuple(c),tuple(c+Z_*9),(c.x,212,c.z),(c.x-4,210,zk-3),(-171,210,zk-2),(-168,232,5),(-168,250,5),(-174,257,4),(-203,257,4)],[KIR,SIY,SARI],1.3,7,L,tip='3x AWG24',nereden='Ana kart J6 -> XGZP6847A')
    a,b=ana(63.5,74.6),ana(68.58,74.6); u=[V(a.x,AY0+1,ZA+6),V(b.x,AY0+1,ZA+6)]; c=orta(u)
    kablo('Acil stop',g1,[tuple(c),(c.x,212,ZA+2),(c.x-5,208,zk+1),(-178,208,zk),(-178,237,zk),(-278,238,zk),(-299,243,9),(-301.5,254,8),(-301,272,8),(-287,279,10),(-285,292,12)],None,kilif=(5.2,(.2,.2,.22)),r=10,tip='2x AWG18, kılıflı',nereden='Ana kart J2 -> acil stop NC kontağı')
    # ---- 6. güç ----
    a,b=ana(5.6,11.5),ana(5.6,16.58)
    for p,r_,k,n_ in((a,KIR,0,'+12V'),(b,SIY,1,'GND')): kablo(f'Adaptör {n_}',g1,[(AX0+4,p.y,ZA+6),(AX0-10,p.y,ZA+6),(-186,298-5*k,ZA+9),(-222,299-3*k,ZA+7),(-235-5*k,299-2*k,41),(-235-5*k,313,41)],None,kilif=(3.2,r_),r=8,tip='AWG16 tek damar',nereden=f'Adaptör {n_} -> ana kart J1')
    kablo('220 V giriş',g1,[(-240,336,18.5),(-240,372,17),(-236,398,-14),(-190,432,-68),(-110,440,-68)],None,kilif=(7,(.85,.85,.86)),r=22,tip='3x0,75 mm² toprak hatlı, fişli',nereden='Priz -> adaptör L, N, toprak',kes=1500)
    J4=[ana(61,9,12),ana(64.96,9,12)]; fis('Ana kart J4 fişi',g1,[p-Z_*4 for p in J4],Z_,7.5,8); J4=[p+Z_*2 for p in J4]; c=orta(J4); q=pi(11.2,0)
    add('USB-C güç fişi (Pi)',g1,'fiş',(.14,.14,.15),fuse(box(q[0]-4.2,q[1]-1,11.2,q[0]+4.2,q[1]+4,13.6),box(q[0]-5.5,q[1]-13,9.4,q[0]+5.5,q[1]-1,22)),'USB-C fiş 90°')
    kablo('Pi 4 beslemesi',g1,[tuple(c),tuple(c+Z_*10),(-118.5,283,ZA+30),(-140,250,ZA+30),(q[0],228,ZA+30),(q[0],219.5,ZA+16),(q[0],221,30),(q[0],q[1]-7,20)],None,kilif=(4.5,(.8,.1,.1)),r=11,tip='2x AWG20, JST VH - USB-C fiş',nereden='Ana kart J4 -> Pi 4 USB-C (5 V)')
    # ---- 7. limit anahtarları ----
    XP=m.XP
    for s,ad in((-1,'Y'),(1,'Y2')):
        U,n=aux(ad,g3); o=orta(U); y0=44; ay=o.y
        kablo(f'{ad} limit',g3,[(s*(XP-4),y0-1,95),(s*(XP-3),y0+8,95),(s*(XP+10),y0+9,88),(s*(XP+34),y0-2,79.5),(s*(XP+52),(y0+ay)/2,72),(o.x+s*11,ay,74),(o.x+s*7,ay,o.z-3),tuple(o)],[SIY,SARI],1.2,8,None,U[1:],tip='2x AWG26',nereden=f'{ad} limit anahtarı -> {ad} kartı AUX')
    U,n=aux('X',g4); o=orta(U); kablo('X limit',g4,[(-61,m.YB-3,163),(-68,m.YB-2,163),(-72,48,160),(-58,88,150),(o.x-10,o.y+12,o.z-9),(o.x,o.y+8,o.z),tuple(o)],[SIY,SARI],1.2,9,None,U[1:],tip='2x AWG26',nereden='X limit anahtarı -> X kartı AUX')
    U,n=aux('Z',g4); o=orta(U); kablo('Z limit',g4,[(-30,m.PF-11,217.5),(-38,m.PF-11,219),(-40,m.PF+6,236),(-24,-4,262),(-8,-8,290),(o.x-6,o.y+8,o.z+13),(o.x,o.y+1,o.z+9),tuple(o)],[SIY,SARI],1.2,9,None,U[1:],tip='2x AWG26',nereden='Z limit anahtarı -> Z kartı AUX')
    # ---- 8. Pi kamera şerit kablosu (45 derece katlı) ----
    w=8.; qx,qy=pi(45,11.5); yy=qy; e=.35; x1=-158.; zt_=-12.6
    st=fuse(box(qx-e/2,yy-w,13,qx+e/2,yy+w,27),box(x1,yy-w,27,qx+e/2,yy+w,27+e),box(x1,yy-w,zt_-e,x1+e,yy+w,27+e)); add('Pi kamera şeridi 1',g1,'kablo',BEY,st,'Pi kamera şeridi')
    d45=kxa-x1; y2=yy-d45; r2=math.sqrt(2); a1=[(x1,yy+w),(x1,yy-w),(kxa-w,y2+w*(r2-1)-0),(kxa-w,kya+26),(kxa+w,kya+26),(kxa+w,y2+w*(r2-1)+2*w)]
    a1=[(x1,yy+w),(x1,yy-w),(x1+3,yy-w-3),(kxa-w,yy-w-(kxa-w-x1)),(kxa-w,kya+26),(kxa+w,kya+26),(kxa+w,yy+w-(kxa+w-x1)+2*w*(r2-1)*0)]
    add('Pi kamera şeridi 2',g1,'kablo',BEY,poly([(a,b,-16.4) for a,b in a1],V(0,0,e)),'Pi kamera şeridi')
    z2=-10-41-1.8+5; add('Pi kamera şeridi 3',g1,'kablo',BEY,fuse(box(kxa-w,kya+26,-16.4+e,kxa+w,kya+26+e,z2),box(kxa-w,kya+11,z2,kxa+w,kya+26+e,z2+e)),'Pi kamera şeridi')
    KAB.append(('Pi kamera şeridi','Pi 4 CSI -> alt kamera, tabla altından','15 damar düz şerit (FFC), 45° katlı',14+(qx-x1)+43+r2*d45+(y2-kya-26)+50,None)); EKSEN.append(('Pi kamera şeridi',g1,[V(qx,yy,27),V(x1,yy,27),V(x1,yy,-16),V(kxa,y2,-16),V(kxa,kya+26,-16),V(kxa,kya+26,z2)]))
    # ---- kablo klipsleri ----
    def klips(x,y,yon,gr,n_,z=0,w_=12,H=10): 
        a,b=(w_/2,4) if yon=='x' else (4,w_/2); s=fuse(box(x-a,y-b,z,x+a,y+b,z+1.6),box(x-a,y-b,z+H-1.6,x+a,y+b,z+H),*( [box(x-a,y-b,z,x-a+1.5,y+b,z+H),box(x+a-1.5,y-b,z,x+a,y+b,z+H)] if yon=='x' else [box(x-a,y-b,z,x+a,y-b+1.5,z+H),box(x-a,y+b-1.5,z,x+a,y+b,z+H)])); add(f'Kablo klipsi {n_}',gr,'satın',BEY,s,'Yapışkanlı kablo klipsi')
    klips(-60,209,'y',g1,1,0,20.6,20)
    for i,y in enumerate((205,115)): klips(-292,y,'x',g1,i+2,0,18.2,17.8)
    for i,x in enumerate((-220,-140,150,230)): add(f'Kablo bağı {i+1}',g3,'satın',SIY,ring(x-1.2,78,TZ1+8.1,8.7,7.6,2.4,X_).common(box(x-3,60,TZ1,x+3,100,TZ1+30)),'Kablo bağı 2,5 mm')
# ---------- zincir taşıyıcılar ----------
BIR=[('Hat 1','Hat 1a','Hat 1b','Hat ayırıcı -> Y kartı J1'),('Hat 3','Hat 3a','Hat 3b','Y2 kartı J2 -> X kartı J1'),('Hortum 1','Hortum 1:','Hortum 3:','T parça -> kanül'),('USB kamera','USB kamera 1','USB kamera 3','Pi 4 USB -> üst kamera'),('LED üst','LED üst 1','LED üst 3','Ana kart J9 -> üst LED halkası')]
def kablo_listesi():   # (ad, güzergâh, tip, çizilen boy, kesim boyu)
    R=[];G={}
    for ad,ner,tip,L,kes in KAB:
        b=next((x for x in BIR if ad.startswith(x[0])and not ad.startswith('Hat 2')),None)
        if b and not(b[0]=='Hortum 1' and not ad.startswith(('Hortum 1','Hortum 2','Hortum 3'))): k=b[0]
        elif ad.startswith(('Hortum 2:','Hortum 3:')): k='Hortum 1'
        elif ad.startswith('Kol hortumu 2'): k='Kol hortumu 1'
        else: k=ad.split(':')[0].split(' (')[0]
        if k in G: G[k][3]+=L
        else: G[k]=[k,next((x[3] for x in BIR if x[0]==k),ner),tip,L,kes]; R.append(G[k])
    import kol
    for r in R: r[3]=max(r[3],kol.EN_UZUN.get(r[0],0))
    return [(a,b,c,round(L),k or int(math.ceil((L*1.08+40)/50)*50)) for a,b,c,L,k in R]
def tasiyici():
    XP,PL=m.XP,m.PL; g='3 Köprü (Y)'; x=XP+6
    t=box(-x,44,TZ1-3,x,88,TZ1).cut([cyl(s*(XP-6),y,TZ1-4,2.2,5) for s in(-1,1) for y in(48,66)]+[cyl(XF_+5,57+q,TZ1-4,1.7,5) for q in(-3,3)]); add('Zincir tepsisi',g,'metal',m.R_AL,t,'Zincir tepsisi (3 mm Al)')
    for s,n in((-1,'sol'),(1,'sağ')):
        a=XP+PL; b=fuse(box(s*a,-16,170,s*(a+6),16,188),box(s*a,-16,184,s*(a+6),88,TZ1-3),box(s*(XP-14),44,TZ1-7,s*(a+6),88,TZ1-3),poly([(s*a,46,TZ1-7),(s*(a-16),46,TZ1-7),(s*a,46,TZ1-19)],V(0,4,0)),poly([(s*a,82,TZ1-7),(s*(a-16),82,TZ1-7),(s*a,82,TZ1-19)],V(0,4,0)))
        b=b.cut([cyl(s*(a-1),y,177,2.2,9*s,X_) for y in(-9,9)]+[cyl(s*(XP-6),y,TZ1-8,2.2,6) for y in(48,66)]); add(f'Tepsi braketi {n}',g,'baskı',m.R_BASKI,b,'Tepsi braketi')
    a=XP+PL; zt=CH+2*CR+2.6; b=fuse(box(-a,-18,54,-(a+6),18,zt+4),box(-a,-18,zt,-(a+30),22,zt+4)).cut([cyl(-(a-1),y,62,2.2,-9,X_) for y in(-12,12)]+[cyl(-(a+1.7),y,62,3.8,-6,X_) for y in(-12,12)]+[cyl(-292+q,15,zt-1,1.7,6) for q in(-3,3)]); add('Y zincir kolu',g,'baskı',m.R_BASKI,b)
    b=fuse(box(24,34,182,40,41,TZ1+2*CR-6),box(10,34,TZ1+2*CR-6,34,68,TZ1+2*CR+1.3),poly([(24,41,TZ1+2*CR-6),(24,60,TZ1+2*CR-6),(24,41,TZ1+2*CR-25)],V(4,0,0))).cut([cyl(x_,33,188,1.7,9,Y_) for x_ in(28,36)]+[cyl(22,57+q,TZ1+2*CR-7,1.7,8) for q in(-3,3)]); add('X zincir kolu','4 Araba (X)','baskı',m.R_BASKI,b)
XF_=10.
