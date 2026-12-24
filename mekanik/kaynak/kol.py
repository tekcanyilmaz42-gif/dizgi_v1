# -*- coding: utf-8 -*-
"""dizgi_v1: biten kartı alan 6 eksenli kol. Bütün gövdeler ve redüktörler 3B baskı; motorların altısı da NEMA17 40 mm.
Eksenler: A1 taban, A2 omuz, A3 dirsek, A4 ön kol dönüşü, A5 bilek, A6 tutucu. Her parça kendi ekleminin yerel takımında çizilir, sonra duruşa göre yerleştirilir."""
import Part, math
from FreeCAD import Vector as V, Placement, Rotation
import makine as m, detay
from makine import box,cyl,ring,fuse,cut,poly,add,X_,Y_,Z_,P
KP=dict(X=254.,Y=292.,KAIDE=78.,L1=230.,L2=195.,WO=57.,T=70.,TEPSI=(56.,292.),TEPSI_Z=12.)
GRK=['K0 Kol tabanı','K1 Omuz (A1)','K2 Üst kol (A2)','K3 Dirsek (A3)','K4 Ön kol (A4)','K5 Bilek (A5)','K6 Tutucu (A6)']; GRKB='K7 Kol kablolama'
HS=KP['KAIDE']+50+12+52; L1,L2,WO=KP['L1'],KP['L2'],KP['WO']; BX,BY=KP['X'],KP['Y']
SINIR=((55,265),(-5,150),(-158,0),(-170,170),(-110,110),(-180,180))
# ---------- kinematik ----------
def ters(x,y,z,yon=0.):   # tutucu aşağı bakar; yon: kart uzun kenarının dünya X ile açısı
    dx,dy=x-BX,y-BY; r=math.hypot(dx,dy); h=math.degrees(math.atan2(dy,dx))%360; w=z+KP['T']-HS; d=math.hypot(r,w)
    assert d<L1+L2-1,'erişim dışı'; a=math.atan2(w,r); q2=a+math.acos((L1*L1+d*d-L2*L2)/(2*L1*d)); q3=math.acos((L1*L1+L2*L2-d*d)/(2*L1*L2))-math.pi
    q2,q3=math.degrees(q2),math.degrees(q3); q=[h,q2,q3,0.,-90-q2-q3,0.]
    u=cerceve(q)[6].Rotation.multVec(Y_); ac=math.degrees(math.atan2(u.y,u.x)); q[5]=((ac-yon+90)%180)-90; return q
def cerceve(q):
    R=lambda ax,a,p=V(0,0,0):Placement(p,Rotation(ax,a)); F=[Placement(V(BX,BY,0),Rotation())]
    for pl in(R(Z_,q[0]),R(Y_,-q[1],V(0,0,HS)),R(Y_,-q[2],V(L1,0,0)),R(X_,q[3]),R(Y_,-q[4],V(L2,0,0)),R(X_,q[5])): F.append(F[-1].multiply(pl))
    return F
DURUS=dict(yatay=[90.,0.,0.,0.,0.,0.],park=[90.,80.,-110.,0.,-60.,0.]); px,py=P['PCB'][:2]; tx,ty=KP['TEPSI']
DURUS.update(alma=ters(px,py,16.6),kaldirma=ters(px,py,60),ara=ters(45,55,105),gecis=ters(80,95,140),tasima=ters(150,150,190),ust=ters(tx,ty,60),birakma=ters(tx,ty,KP['TEPSI_Z']+1.6))
import os
DUR=os.environ.get('KOL_DURUS','park'); F=cerceve(DURUS[DUR])   # model bu duruşta çizilir
class blok:   # içinde eklenen her şey F[i] takımına göre yereldir
    def __init__(s,i): s.i=i
    def __enter__(s): s.n,s.k,s.b=len(m.S),len(detay.KRT),set(detay.B)
    def __exit__(s,*a):
        f=F[s.i]
        for q in m.S[s.n:]:
            for k in('sh','kafa'):
                if k in q: h=q[k].copy(); h.Placement=f.multiply(h.Placement); q[k]=h
        for j in range(s.k,len(detay.KRT)): a_,g,t,pl=detay.KRT[j]; detay.KRT[j]=(a_,g,t,f.multiply(pl))
        for k in set(detay.B)-s.b: pl,g=detay.B[k]; detay.B[k]=(f.multiply(pl),g)
# ---------- sikloid redüktör ----------
MA=dict(ad='A',N=21,R=38.,rp=2.,e=1.25,t=7.,rl=(20,32,7,'6804ZZ'),cr=(55,72,9,'6811ZZ'),Ro=22.5,ro=2.5,Rh=50.,Rb=45.,vk=(4,30,13.),yuz=50.)
MB=dict(ad='B',N=16,R=27.,rp=1.5,e=1.0,t=5.,rl=(15,24,5,'6802ZZ'),cr=(40,52,7,'6808ZZ'),Ro=16.,ro=2.,Rh=36.,Rb=32.,vk=(3,25,9.),yuz=41.)
def seviye(c):
    t=c['t']; d1=7.5; d2=d1+t+.5; ct=d2+t+1; y0=ct+(2 if c['ad']=='A' else 1.5); y1=y0+2*c['cr'][2]; return d1,d2,ct,y0,y1
def sik_egri(c,bos=.12):
    N,R,r,e=c['N'],c['R'],c['rp']+bos,c['e']; q=[]; n=(N-1)*14
    for i in range(n):
        t=2*math.pi*i/n; s=math.atan2(math.sin((1-N)*t),R/(e*N)-math.cos((1-N)*t)); q.append(V(R*math.cos(t)-r*math.cos(t+s)-e*math.cos(N*t),-R*math.sin(t)+r*math.sin(t+s)+e*math.sin(N*t),0))
    b=Part.BSplineCurve(); b.interpolate(q,PeriodicFlag=True); return Part.Face(Part.Wire(b.toShape()))
_d={}
def disk(c,k):   # k=0: +e, k=1: -e yönünde; pim yerlerine göre
    if (c['ad'],k) in _d: return _d[c['ad'],k].copy()
    d1,d2,*_=seviye(c); z=(d1,d2)[k]; ex=c['e']*(1,-1)[k]; f=sik_egri(c); f.rotate(V(0,0,0),Z_,0 if k==0 else 180./(c['N']-1)); f.translate(V(ex,0,z)); s=f.extrude(V(0,0,c['t']))
    s=s.cut([cyl(ex,0,z-1,c['rl'][1]/2+.05,c['t']+2)]+[cyl(ex+c['Ro']*math.cos(a),c['Ro']*math.sin(a),z-1,c['ro']+c['e']+.1,c['t']+2) for a in[math.pi/6+i*math.pi/3 for i in range(6)]]); _d[c['ad'],k]=s; return s.copy()
KUT=lambda r,a,n,f0=0.:[(r*math.cos(math.radians(f0+i*360./n)),r*math.sin(math.radians(f0+i*360./n))) for i in range(n)]
DIK=[(45*math.cos(math.radians(a)),45*math.sin(math.radians(a))) for a in(30,150,210,330)]
def aktuator(ad,gs,gc,c,pl,ek=None,kes=(),mil=5.,ek_ad=None,disk_goster=True):
    """pl: motor yüzü takımı (z çıkışa bakar). gs: sabit grup, gc: çıkış grubu. ek: gövdeye kaynayan ek katılar (yerel), kes: gövdeden çıkarılacaklar"""
    n0=len(m.S); d1,d2,ct,y0,y1=seviye(c); Rh,Rb,cr=c['Rh'],c['Rb'],c['cr']; T=lambda s:(setattr(s,'Placement',pl.multiply(s.Placement)),s)[1]; key=f'Aktüatör {c["ad"]} '
    pim=KUT(c['R'],0,c['N']); b=[(x,y) for x,y in KUT(Rb,0,6)]; h1=y1+2
    g=cyl(0,0,0,Rh,ct); g=g.fuse(ek).removeSplitter() if ek else g
    k=[cyl(0,0,6.5,c['R']+.9,ct)]+[cyl(x,y,3,c['rp']+.03,ct) for x,y in pim]+[cyl(x,y,-1,1.7,ct+2) for x,y in b]+[T2 for x,y in b for T2 in[_nut(x,y)]]
    if mil==5.: k+=[cyl(0,0,-1,11.3,9)]+[cyl(x,y,-1,1.7,9) for x in(-15.5,15.5) for y in(-15.5,15.5)]+[cyl(x,y,3,3.1,5) for x in(-15.5,15.5) for y in(-15.5,15.5)]
    else: k+=[cyl(0,0,-1,11.05,8)]
    if c['ad']=='A': k+=[cyl(x,y,-1,2.1,9) for x,y in DIK]
    add(f'{ad} {ek_ad or "redüktör gövdesi"}',gs,'baskı',m.R_BASKI,T(g.cut(k+list(kes))),(ek_ad and f'{ad} {ek_ad}') or key+'gövdesi')
    y=ring(0,0,ct,Rh,cr[1]/2-2.5,y0-ct).fuse(ring(0,0,y0,Rh,cr[1]/2+.03,y1-y0)).removeSplitter().cut([cyl(x,y,ct-1,1.7,y1) for x,y in b]+[cyl(x,y,ct-1,c['rp']+.03,3) for x,y in pim]); add(f'{ad} yatak halkası',gs,'baskı',m.R_BASKI,T(y),key+'yatak halkası')
    y=ring(0,0,y1,Rh,cr[1]/2-2.5,2).cut([cyl(x,y,y1-1,1.7,4) for x,y in b]); add(f'{ad} kapak halkası',gs,'baskı',m.R_BASKI,T(y),key+'kapak halkası')
    M_,L_,rv=c['vk']; vz=c['yuz']+11-L_ if M_==4 else c['yuz']+10-L_; ov=KUT(rv,0,4,45); op=KUT(c['Ro'],0,6,30)
    t=fuse(cyl(0,0,ct+.3,cr[0]/2+2.2,y0-ct-.3),cyl(0,0,y0,cr[0]/2-.03,c['yuz']-y0)).cut([cyl(x,y,ct-1,c['ro']+.03,16) for x,y in op]+[cyl(x,y,ct-1,M_/2+.2,60) for x,y in ov]+[cyl(x,y,ct-1,detay.BAS[M_][0]/2+.4,vz-ct+1) for x,y in ov]+([cyl(0,0,ct-1,8.05,6)] if mil!=5. else [cyl(0,0,ct-1,3.2,7)])); add(f'{ad} çıkış mili',gc,'baskı',(.2,.45,.75),T(t),key+('çıkış mili' if mil==5. else 'çıkış mili (A2, rulman yuvalı)'))
    add(f'{ad} çıkış ara halkası',gc,'baskı',m.R_BASKI,T(ring(0,0,y1+.05,cr[0]/2+3,cr[0]/2+.05,c['yuz']-y1-.05)),key+'çıkış ara halkası')
    for i in(0,1): add(f'{ad} sikloid disk {i+1}',gc,'baskı',((.2,.6,.35),(.95,.8,.2))[i],T(disk(c,i)),key+('sikloid diski (alt)','sikloid diski (üst)')[i])
    e=c['e']; rb=c['rl'][0]/2-.03; w=c['rl'][2]; ek_=fuse(cyl(e,0,d1-.8,rb+1.2,.8),cyl(e,0,d1,rb,c['t']+.25),cyl(-e,0,d2-.25,rb,c['t']+.25)).cut([cyl(0,0,0,mil/2+.05,60)]); add(f'{ad} eksantrik',gc,'baskı',(.85,.85,.87),T(ek_),key+('eksantrik' if mil==5. else 'eksantrik (A2, 8 mm mil)'))
    add(f'{ad} disk rulmanları',gc,'satın',m.R_CEL,T(Part.makeCompound([ring(s*e,0,z+(c['t']-w)/2,c['rl'][1]/2,c['rl'][0]/2,w) for s,z in((1,d1),(-1,d2))])),f'Rulman {c["rl"][3]} ({c["rl"][0]}x{c["rl"][1]}x{w}), 2li takım'); add(f'{ad} çıkış rulmanları',gs,'satın',m.R_CEL,T(Part.makeCompound([ring(0,0,y0+i*cr[2]+.05,cr[1]/2,cr[0]/2,cr[2]-.1) for i in(0,1)])),f'Rulman {cr[3]} ({cr[0]}x{cr[1]}x{cr[2]}), 2li takım')
    zp=ct+1.8; add(f'{ad} halka pimleri',gs,'satın',m.R_CEL,T(Part.makeCompound([cyl(x,y,3.1,c['rp'],zp-3.1) for x,y in pim])),f'Çelik pim {2*c["rp"]:g}x{zp-3.1:.0f} mm, {c["N"]}li takım'); lz=c['vk'][1]*0+ct+14-d1; add(f'{ad} çıkış pimleri',gc,'satın',m.R_CEL,T(Part.makeCompound([cyl(x,y,d1+.3,c['ro'],lz) for x,y in op])),f'Çelik pim {2*c["ro"]:g}x{lz:.0f} mm, 6lı takım')
    U=lambda v:pl.Rotation.multVec(V(*v)); Lb=int(5*round((h1)/5.)) 
    for x,y in b: detay.vida(gs,3,Lb,pl.multVec(V(x,y,h1)),U((0,0,-1)),somun=h1-2.7,yer=f'{ad} redüktör gövdesi')
    for x,y in ov: detay.vida(gc,M_,L_,pl.multVec(V(x,y,vz)),U((0,0,1)),yer=f'{ad} çıkış mili'); ins(gc,M_,pl.multVec(V(x,y,c['yuz'])),U((0,0,1)),ad)
    for s in m.S[n0:]:
        if s['tur']=='baskı': s['yz']=pl.inverse()
    if mil==5.:
        motorset_(ad,gs,pl)
        for x in(-15.5,15.5):
            for y in(-15.5,15.5): detay.vida(gs,3,6,pl.multVec(V(x,y,3)),U((0,0,-1)),yer=f'{ad} motoru')
UPS={}
def motorset_(ad,g,pl): m.motorset(f'{ad} motoru',g,40,pl,up=UPS[ad])
def _nut(x,y): s=detay._alti(5.7,3); s.translate(V(x,y,-.3)); return s
def ins(g,M,p,d,yer): r={3:(2.3,5),4:(2.9,8),5:(3.5,9)}[M]; add(f'M{M} ısıtmalı insert ({yer})',g,'vida',m.R_PIR,detay._koy(ring(0,0,.1,r[0],M/2,r[1]),p,d),f'M{M} ısıtmalı (heat-set) insert')
def ins_delik(M,p,d,L=None): r={3:(2.3,5),4:(2.9,8),5:(3.5,9)}[M]; return [cyl(*p,r[0]+.02,r[1]+.2,V(*d)),cyl(*p,M/2+.15,L or r[1]+4,V(*d))]
def kasnakN(n,ic):   # GT2 n diş baskı kasnak, kayış ortası z=0
    r=n/math.pi-.254; d=cyl(0,0,-3.6,r,7.2).cut([cyl((r+.05)*math.cos(i*2*math.pi/n),(r+.05)*math.sin(i*2*math.pi/n),-4,.56,9) for i in range(n)]); return fuse(d,cyl(0,0,3.6,r+1.6,1),cyl(0,0,-4.6,r+1.6,1)).cut(ic)
def kayis2(C,r1=6.37,r2=19.1):  # iki farklı kasnak arası kapalı kayış, +x yönünde C
    a=math.asin((r2-r1)/C); pts=[]; n=16
    for i in range(n+1): t=math.pi/2+a+(math.pi-2*a)*i/n; pts.append((r1*math.cos(t),r1*math.sin(t)))
    for i in range(2*n+1): t=-math.pi/2-a+(math.pi+2*a)*i/(2*n); pts.append((C+r2*math.cos(t),r2*math.sin(t)))
    return m.serit(pts,.7,6,True)   # XZ düzleminde, Y kalınlık
def anahtar(ad,g,sh,yer): add(f'{ad} limit anahtarı',g,'satın',m.R_SIY,sh,'Mikro limit anahtarı')
# ---------- gövdeler ----------
YP=lambda w,yon=1:Placement(V(0,w,0),Rotation(X_,-90*yon))   # yerel z -> +-w
def kur():
    G=GRK; K=KP['KAIDE']; D=lambda a:(math.cos(math.radians(a)),math.sin(math.radians(a)))
    # ===== K0 taban =====
    UPS.update(A1=(0,-1,0),A2=(0,0,1),A3=(0,0,1),A4=(0,0,1),A5=(-1,0,0),A6=(0,0,1))
    with blok(0):
        t=fuse(cyl(0,0,0,57,8),cyl(0,0,8,42,K-14),cyl(0,0,K-6,50,6)); k=[cyl(0,0,-1,36,K-5),cyl(0,0,K-7,31,8)]
        for a in(70,190,310): w=box(20,-17,12,60,17,58); w.rotate(V(0,0,0),Z_,a); k.append(w)
        for a in(35,130,220,310+15): x,y=D(a); k.append(cyl(50*x,50*y,-1,2.75,10))
        k+=[cyl(x,y,K-7,1.7,8) for x,y in DIK]; add('A1 kaide',G[0],'baskı',m.R_BASKI,t.cut(k))
        for a in(35,130,220,325): x,y=D(a); detay.vida(G[0],5,30,(50*x,50*y,8),(0,0,-1),somun=18.2,yer='kol kaidesi')
        for x,y in DIK: detay.vida(G[0],3,10,(x,y,K-6),(0,0,1),yer='kaide - A1'); ins(G[0],3,V(x,y,K),V(0,0,1),'A1 gövdesi')
        aktuator('A1',G[0],G[0],MA,Placement(V(0,0,K),Rotation()),kes=[q for x,y in DIK for q in ins_delik(3,(x,y,-.01),(0,0,1))])
        q=box(50,-10,K+24,56.4,10,K+37); q.rotate(V(0,0,0),Z_,40); anahtar('A1',G[0],q,'')
    for s in m.S:   # A1 çıkış tarafı K1'e geçer (dönme simetrik, yer aynı)
        if s['grup']==G[0] and any(k in s['ad'] for k in('A1 çıkış mili','A1 çıkış ara','(A1 çıkış mili)','A1 çıkış pimleri','insert (A1)')): s['grup']=G[1]
    # ===== K1 omuz =====
    z0=K+50.
    with blok(1):
        pl=Placement(V(0,WO-50,HS),Rotation(X_,-90)); L=lambda s:(setattr(s,'Placement',pl.inverse().multiply(s.Placement)),s)[1]
        ek=[L(q) for q in(cyl(0,0,z0,31,12),box(-31,WO-50,z0,31,WO-50+23,HS-30),box(28,-6,z0+1,58,6,z0+6))]
        ks=[L(cyl(x,y,z0-.01,2.92,8.2)) for x,y in KUT(13,0,4,45)]+[L(cyl(x,y,z0-.01,2.2,11.5)) for x,y in KUT(13,0,4,45)]+[q for x,y in DIK for q in ins_delik(3,(x,y,-.01),(0,0,1))]
        aktuator('A2',G[1],G[2],MA,pl,ek,ks,8.,'omuz gövdesi')
        w0=WO-50.; C2=56.79; zm=HS+C2; W=lambda z:w0+z   # z: redüktör ekseni boyunca
        add('A2 giriş mili 8x52',G[1],'satın',m.R_CEL,cyl(0,W(-16),HS,4,44,Y_),'Çelik mil 8 h6, boy 44 mm'); add('A2 giriş rulmanı 608',G[1],'satın',m.R_CEL,ring(0,W(-.4),HS,11,4,7,Y_),'Rulman 608ZZ (8x22x7)'); add('A2 giriş rulmanı 688',G[1],'satın',m.R_CEL,ring(0,W(23.2),HS,8,4,5,Y_),'Rulman 688ZZ (8x16x5)')
        k6=fuse(kasnakN(80,[]),cyl(0,0,-8,9,4)).cut([cyl(0,0,-20,4.03,40),cyl(0,0,-6.3,1.25,12,X_)]); k6.Placement=Placement(V(0,W(-7),HS),Rotation(X_,-90)); add('A2 kasnak 80 diş',G[1],'baskı',m.R_BASKI,k6,'GT2 80 diş kasnak (A2, 8 mm mil)')
        pd=[(-47,-34),(47,-34),(47,30),(25,C2+10),(25,C2+25),(-25,C2+25),(-25,C2+10),(-47,30)]; mp=poly([(x,W(-25),HS+z) for x,z in pd],V(0,5,0))
        mp=fuse(mp,*[cyl(x,W(-20),HS-y,5.5,20,Y_) for x,y in DIK]).cut([cyl(x,W(-26),HS-y,1.7,30,Y_) for x,y in DIK]+[cyl(x,W(-26),HS-y,3.1,4.2,Y_) for x,y in DIK]+[cyl(0,W(-26),zm,11.3,8,Y_),cyl(0,W(-26),HS,8,8,Y_)]+[fuse(*[cyl(x,W(-26),zm+y+q,1.7,8,Y_) for q in(-1.5,1.5)],box(x-1.7,W(-26),zm+y-1.5,x+1.7,W(-18),zm+y+1.5)) for x in(-15.5,15.5) for y in(-15.5,15.5)]); add('A2 motor plakası',G[1],'baskı',m.R_BASKI,mp)
        for x,y in DIK: detay.vida(G[1],3,25,(x,W(-21.8),HS-y),(0,1,0),yer='A2 motor plakası'); ins(G[1],3,V(x,W(0),HS-y),V(0,1,0),'A2 gövdesi')
        motorset_('A2',G[1],Placement(V(0,W(-25),zm),Rotation(X_,-90)))
        for x in(-15.5,15.5):
            for y in(-15.5,15.5): detay.vida(G[1],3,8,(x,W(-20),zm+y),(0,-1,0),yer='A2 motoru')
        k=m.kasnak(5); k.Placement=Placement(V(0,W(-7),zm),Rotation(X_,-90)); add('A2 motor kasnağı',G[1],'satın',m.R_AL,k,'GT2 20 diş kasnak, 5 mm delik')
        by=kayis2(C2,r2=80/math.pi); by.Placement=Placement(V(0,W(-7),zm),Rotation(Y_,90)); add('A2 kayışı',G[1],'satın',m.R_SIY,by,'GT2 kapalı kayış 220 mm, 6 mm')
        q=box(50,WO-19,HS-10,56.4,WO-6,HS+10); q.rotate(V(0,0,HS),Y_,-128); anahtar('A2',G[1],q,'')
    # ===== K2 üst kol =====
    xe=L1-54.
    with blok(2):
        h=28.; u=fuse(cyl(0,WO,0,31,12,Y_),box(0,WO,-h,xe-8,WO+6,h),box(0,WO,h-5,xe-8,WO+46,h),box(0,WO,-h,xe-8,WO+46,-h+5),box(xe-8,WO,-h,xe,WO+46,h),(lambda s:(s.rotate(V(0,0,0),Y_,-142),s)[1])(box(25,WO,-5,58,WO+4,5))).cut(box(-60,WO+12,-40,26,WO+60,40).cut(box(12,WO+11,-41,27,WO+61,41)))
        eb=[(w,z) for w in(WO+29,WO+41) for z in(-16,16)]; ov=KUT(13,0,4,45)
        u=u.cut([q for x,z in ov for q in ins_delik(4,(x,WO-.01,z),(0,1,0),11)]+[cyl(xe-9,w,z,2.2,10,X_) for w,z in eb]+[box(x,WO-1,-12,x+26,WO+7,12) for x in(120,)]+[cyl(100,WO-1,z,5.5,8,Y_) for z in(-12,12)]); add('Üst kol',G[2],'baskı',m.R_BASKI,u)
        for w,z in eb: detay.vida(G[2],4,16,(xe-8,w,z),(1,0,0),yer='üst kol - A3'); ins(G[2],4,V(xe,w,z),V(1,0,0),'A3 gövdesi')
        pl=Placement(V(L1,WO+50,0),Rotation(X_,90)); Li=pl.inverse(); lc=lambda s:(setattr(s,'Placement',Li.multiply(s.Placement)),s)[1]
        aktuator('A3',G[2],G[3],MA,pl,[lc(box(xe,WO+27,-h,xe+16,WO+50,h))],[lc(q) for w,z in eb for q in ins_delik(4,(xe-.01,w,z),(1,0,0),10)],5.,'dirsek redüktör gövdesi')
        q=box(L1-10,WO+8,50,L1+10,WO+21,56.4); q.rotate(V(L1,0,0),Y_,-16); anahtar('A3',G[2],q,'')
        add('Valf 2 (tutucu)',G[2],'satın',m.R_BYZ,fuse(box(35,WO+7,-9,62,WO+23,8),cyl(62,WO+15,0,1.9,8,X_),cyl(35,WO+15,0,1.9,-8,X_),cyl(48,WO+15,8,1.9,8,Z_)),'3 yollu valf 12 V (tutucu), ölçü temsili'); add('Valf 2 bobini',G[2],'alt',m.R_CEL,box(40,WO+23,-7,57,WO+23.8,6)); add('MOSFET modülü',G[2],'elektronik',m.R_PCB,box(72,WO+7,-15,92,WO+8.6,15),'MOSFET modülü (3,3 V girişli)')
    # ===== K3 dirsek =====
    with blok(3):
        pl=Placement(V(-10,0,0),Rotation(Y_,90)); Li=pl.inverse(); lc=lambda s:(setattr(s,'Placement',Li.multiply(s.Placement)),s)[1]
        ek=[lc(cyl(0,WO-11,0,31,11,Y_)),lc(box(-10,24,-24,9,WO-10,24)),lc(box(-5,WO-5,25,5,WO-1,58))]
        ks=[lc(q) for x,z in KUT(13,0,4,45) for q in ins_delik(4,(x,WO+.01,z),(0,-1,0),10.5)]
        aktuator('A4',G[3],G[4],MB,pl,ek,ks,5.,'dirsek bloğu')
        anahtar('A4',G[3],box(11,-10,-42.4,24,10,-36),'')
    # ===== K4 ön kol =====
    u0=31.; um=65.5; C5=L2-um
    with blok(4):
        a=fuse(cyl(u0,0,0,22,11,X_),box(u0,-22,-22,u0+11,34,22),box(u0,28,-27,128,34,27),box(u0,28,-17,L2,34,17),cyl(L2,28,0,17,6,Y_),box(u0,6,23,128,30,27),box(u0,6,-27,128,30,-23),box(u0,6,-27,u0+11,30,27),box(u0,-6,20,u0+4,6,42))
        a=a.cut([cyl(um,27,0,11.3,8,Y_),cyl(L2,27.9,0,12.03,5.1,Y_),cyl(L2,27,0,9,9,Y_)]+[fuse(*[cyl(um+x+q,27,z,1.7,8,Y_) for q in(-1.5,1.5)],box(um+x-1.5,27,z-1.7,um+x+1.5,35,z+1.7)) for x in(-15.5,15.5) for z in(-15.5,15.5)]+[q for y,z in KUT(9,0,4,45) for q in ins_delik(3,(u0-.01,y,z),(1,0,0),10.5)]+[cyl(131,27,z,1.7,8,Y_) for z in(-10,10)]+[box(um-18,5,-30,um+30,31,-20)]); add('Ön kol',G[4],'baskı',m.R_BASKI,a)
        b=fuse(box(127,-34,-17,135,28,17),box(127,-34,-17,L2,-28,17),cyl(L2,-34,0,17,6,Y_)).cut([cyl(L2,-33.1,0,12.03,5.2,Y_),cyl(L2,-35,0,9,9,Y_)]+[q for z in(-10,10) for q in ins_delik(3,(131,28.01,z),(0,-1,0),12)]); add('Çatal yan kolu',G[4],'baskı',m.R_BASKI,b)
        for z in(-10,10): detay.vida(G[4],3,12,(131,34,z),(0,-1,0),yer='çatal'); ins(G[4],3,V(131,28,z),V(0,-1,0),'çatal yan kolu')
        motorset_('A5',G[4],Placement(V(um,28,0),Rotation(X_,-90)))
        for x in(-15.5,15.5):
            for z in(-15.5,15.5): detay.vida(G[4],3,10,(um+x,34,z),(0,-1,0),yer='A5 motoru')
        k=m.kasnak(5); k.Placement=Placement(V(um,42,0),Rotation(X_,90)); add('A5 motor kasnağı',G[4],'satın',m.R_AL,k,'GT2 20 diş kasnak, 5 mm delik')
        by=kayis2(C5); by.translate(V(um,42,0)); add('A5 kayışı',G[4],'satın',m.R_SIY,by,'GT2 kapalı kayış 340 mm, 6 mm')
        add('A5 bilek rulmanları',G[4],'satın',m.R_CEL,Part.makeCompound([ring(L2,28,0,12,7.5,5,Y_),ring(L2,-33,0,12,7.5,5,Y_)]),'Rulman 6802ZZ (15x24x5), 2li takım')
        anahtar('A5',G[4],box(165,-40.4,2,178,-34,14),'')
    # ===== K5 bilek =====
    with blok(5):
        hx=lambda w0,L:(lambda s:(setattr(s,'Placement',Placement(V(0,w0,0),Rotation(X_,-90))),s)[1])(detay._alti(10,L))
        a=fuse(box(20,-26.8,-21.5,26,26.8,21.5),box(-14,21.8,-14,20,26.8,14),box(-14,-26.8,-14,20,-21.8,14),cyl(0,26.8,0,9,1.1,Y_),cyl(0,-27.9,0,9,1.1,Y_),cyl(0,26.8,0,7.47,10.4,Y_),cyl(0,-34.4,0,7.47,8,Y_),hx(37,8.5),hx(-38.4,4))
        a=a.cut([cyl(19,0,0,11.3,8,X_)]+[cyl(19,y,z,1.7,8,X_) for y in(-15.5,15.5) for z in(-15.5,15.5)]+[cyl(0,46,0,2.1,-20,Y_),cyl(0,-39,0,1.25,14,Y_)]); add('Bilek beşiği',G[5],'baskı',m.R_BASKI,a)
        k6=kasnakN(60,[]); k6.Placement=Placement(V(0,42,0),Rotation(X_,-90)); k6=k6.cut(hx(36,12)); add('A5 kasnak 60 diş',G[5],'baskı',m.R_BASKI,k6,'GT2 60 diş kasnak (A5, altı köşe göbek)'); w=ring(0,46.7,0,8,2.7,1.2,Y_); add('Pul M5',G[5],'pul',detay.PASL,w,'Pul M5'); detay.vida(G[5],5,16,(0,47.9,0),(0,-1,0),yer='A5 kasnağı')
        q=box(0,-38.2,-3,26,-34.5,3); q.rotate(V(0,0,0),Y_,-298); l=fuse(cyl(0,-38.2,0,8.5,3.7,Y_),q).cut(hx(-39,6)); add('A5 limit kolu',G[5],'baskı',m.R_BASKI,l); detay.vida(G[5],3,10,(0,-38.4,0),(0,1,0),yer='A5 limit kolu')
        motorset_('A6',G[5],Placement(V(20,0,0),Rotation(Y_,90)))
        for y in(-15.5,15.5):
            for z in(-15.5,15.5): detay.vida(G[5],3,10,(26,y,z),(-1,0,0),yer='A6 motoru')
    # ===== K6 tutucu =====
    with blok(6):
        uc=[(sy*45.,sz*35.) for sy in(-1,1) for sz in(-1,1)]; T=KP['T']; ps=[]; kn=[]
        for y,z in uc:
            L=math.hypot(y,z); q=box(0,-6,41,L,6,47.5).fuse(cyl(L,0,41,6,6.5)); k=cyl(0,0,45,1.5,L-0,X_); pl=Placement(V(0,0,0),Rotation(X_,math.degrees(math.atan2(z,y)))).multiply(Placement(V(0,0,0),Rotation(V(0,1,0),V(0,0,1),V(1,0,0),'ZXY'))); q.Placement=pl; k.Placement=pl; ps.append(q); kn.append(k)
        a=fuse(cyl(30,0,0,9.5,17.5,X_),cyl(41,0,0,15,6.5,X_),cyl(44.5,0,0,4.2,20,Z_),*ps).cut(kn+[cyl(29,0,0,2.53,13.5,X_),cyl(35,0,0,1.25,12,Y_),cyl(35,0,0,1.25,-12,Y_),cyl(45,0,0,1.5,30,Z_),cyl(44.5,0,14.9,2.1,8,Z_)]+[cyl(44,y,z,2.1,5,X_) for y,z in uc]); add('Tutucu',G[6],'baskı',m.R_BASKI,a)
        for s in(-1,1): detay.vida(G[6],3,8,(35,s*10.7,0),(0,-s,0),yer='tutucu - A6 mili')
        add('Tutucu rakoru M5',G[6],'satın',m.R_PIR,fuse(cyl(44.5,0,15,2.05,5),cyl(44.5,0,20,4,3.5),cyl(44.5,0,23.5,2.2,9)).cut(cyl(44.5,0,14,1.2,20)),'Hortum rakoru M5')
        add('Vantuzlar',G[6],'satın',(.12,.12,.13),Part.makeCompound([fuse(cyl(44.2,y,z,2.05,4,X_),cyl(47.5,y,z,4,10.5,X_)) for y,z in uc]),'Vantuz sapı M5, yaylı (4lü)'); add('Vantuz körükleri',G[6],'satın',(.75,.2,.15),Part.makeCompound([fuse(cyl(58,y,z,2.6,4,X_),*[Part.makeCone(1.7,2.7,2,V(62+2*i,y,z),X_) for i in range(4)]).cut(cyl(57,y,z,1,14,X_)) for y,z in uc]),'Körüklü vantuz 5 mm (4lü)')
    # ===== çıkış tepsisi =====
    g='1 Tabla'; z=KP['TEPSI_Z']; t=box(tx-56,ty-46,0,tx+56,ty+46,4).cut(box(tx-38,ty-28,-1,tx+38,ty+28,6)); q=[]
    for sx in(-1,1):
        for sy in(-1,1): X,Y=tx+sx*50.6,ty+sy*40.6; q+=[box(X-sx*16,Y-sy*6,4,X,Y,z),box(X-sx*4,Y-sy*16,4,X,Y,z),box(X-sx*16,Y,0,X+sx*5.4,Y+sy*5.4,z+9),box(X,Y-sy*16,0,X+sx*5.4,Y+sy*5.4,z+9)]
    ho=[(tx+sx*47,ty) for sx in(-1,1)]; add('Çıkış tepsisi',g,'baskı',m.R_BASKI,fuse(t,*q).cut([cyl(x,y,-1,2.2,6) for x,y in ho]))
    for x,y in ho: detay.vida(g,4,20,(x,y,4),(0,0,-1),somun=14,yer='çıkış tepsisi')
TABLA_DELIK=[(BX+50*math.cos(math.radians(a)),BY+50*math.sin(math.radians(a)),2.75) for a in(35,130,220,325)]+[(tx+s*47,ty,2.2) for s in(-1,1)]
def kablaj():
    g1='8 Sabit kablolama'; g=GRKB; D=detay; G=GRK; CANR=[D.SARI,D.YES,D.KIR,D.SIY]; T4='CANH/CANL + 12V/GND, 4x AWG22, CAN çifti bükümlü'; sf=(.75,.88,.95); O=D.ORTA
    W=lambda i,x,w,z:tuple(F[i].multVec(V(x,w,z)))
    for a,q in zip(('A1','A2','A3','A4','A5','A6'),(0,1,2,3,4,5)): D.PHM(a,g,None)
    def f4(ad,j): lx={1:3.9,2:47.0}[j]; L=[D.bw(ad,lx,21.25+2.5*i,10.2) for i in range(4)]; n=D.bd(ad,(0,0,1)); D.fis(f'{ad} J{j} fişi',g,[p-n*4.2 for p in L],n); return [p+n*1.2 for p in L],n
    def aux(ad): L=[D.bw(ad,41.3+2.5*i,46.34,10.2) for i in range(3)]; n=D.bd(ad,(0,0,1)); D.fis(f'{ad} AUX fişi',g,[p-n*4.2 for p in L],n); return [p+n*1.2 for p in L],n
    # ortak borular
    t1=[(62,209,9),(168,209,9),(175,224,9),(177,262,10),(186,281,17),(214,286,20)]; D.spiral('Kol borusu 1 (tabla)',g1,t1,14,18)
    h_=math.radians(DURUS[DUR][0]-67); a0=math.radians(70); ao=(a0+h_)/2; aq=(3*a0+h_)/4; b1=[W(0,14,38,34),W(0,25,70,36),W(0,84*math.cos(aq),84*math.sin(aq),52),W(0,86*math.cos(ao),86*math.sin(ao),78),W(1,30,-70,112),W(1,6,-92,166),W(1,-24,-92,212)]; D.spiral('Kol borusu 2 (A1 servis payı)',g,b1,14,20)
    b2=[W(1,34,-91,222),W(1,60,-80,186),W(1,60,-30,146),W(1,50,50,140),W(1,34,112,158),W(1,2,122,190),W(2,26,WO+56,0),W(2,52,WO+36,0),W(2,120,WO+36,0),W(2,146,WO+58,0),W(2,184,WO+66,0)]; D.spiral('Kol borusu 3 (üst kol)',g,b2,14,20)
    b3=[W(2,186,WO+72,14),W(2,182,WO+58,48),W(2,176,WO+20,66),W(2,180,WO-16,80),W(3,-84,46,64),W(3,-114,28,42)]; D.spiral('Kol borusu 4 (dirsek)',g,b3,13,18)
    b4=[W(3,-98,-32,10),W(3,-66,-48,2),W(3,-30,-52,0),W(3,20,-52,0),W(4,50,-50,4)]; D.spiral('Kol borusu 5 (ön kol)',g,b4,12,16)
    ic=lambda b,a=0,c=1:[tuple(V(*p)+V(a,0,a)) for p in b][::c]
    def hat(n,a,ja,b,jb,yol,no,g_=g):
        U,n1=f4(a,ja) if a!='HA' else (D.HA_[2],Z_); W_,n2=f4(b,jb); p,q=O(U),O(W_)
        D.kablo(f'Kol hattı {n}: {a if a!="HA" else "ayırıcı"} - {b}',g_,[tuple(p),tuple(p+n1*11)]+yol+[tuple(q+n2*11),tuple(q)],CANR,1.7,11,U,W_,burgu=45,tip=T4,nereden=(f'{a} kartı J{ja}' if a!='HA' else 'Hat ayırıcı')+f' -> {b} kartı J{jb}'+no)
    hat(1,'HA',0,'A1',1,[(46,211,16),(60,209,8)]+ic(t1,-1.5)[1:]+[W(0,-26,-12,14)],'',g1)
    hat(2,'A1',2,'A2',1,[W(0,16,20,8)]+ic(b1,-1.5),'')
    hat(3,'A2',2,'A3',1,ic(b2,-1.5)+[W(2,192,WO+110,26),W(2,236,WO+126,24)],'')
    hat(4,'A3',2,'A4',1,ic(b3,-1.5),'')
    hat(5,'A4',2,'A5',1,ic(b4,-1.2),'')
    hat(6,'A5',2,'A6',1,[W(4,100,-52,10),W(4,150,-58,22),W(5,-40,-60,40),W(5,-62,-30,34)],'; A6 kartında 120R jumper takılı')
    # vakum hattı: pompa -> valf 2 (üst kol) -> tutucu
    T2=(-222.,284.8,47.6); K1=[(-177.5,214,11),(-150,212,12),(0,212,12),(30,200.5,9)]
    D.kablo('Kol hortumu 1: pompa - valf 2',g1,[(T2[0],T2[1]-9,T2[2]),(T2[0],262,58),(-190,250,58),(-174,238,34)]+K1+[(56,206,9)]+ic(t1,1.5)[1:]+[W(0,-14,34,12),W(0,4,36,26)],None,kilif=(6,sf),r=12,tip='Silikon hortum 4x6 mm',nereden='T parça 2 -> valf 2 NC (tek parça)')
    D.kablo('Kol hortumu 2: kaide - valf 2',g,ic(b1,1.5)+ic(b2,1.5)[:7]+[W(2,14,WO+38,2),W(2,14,WO+17,0),W(2,33,WO+15,0)],None,kilif=(6,sf),r=12,tip='Silikon hortum 4x6 mm',nereden='1 devamı')
    D.kablo('Kol hortumu 3: valf 2 - tutucu',g,[W(2,62,WO+15,0),W(2,76,WO+20,0)]+[W(2,104,WO+34,0),W(2,120,WO+36,0),W(2,146,WO+58,1),W(2,184,WO+66,4)]+ic(b3,1.5)+ic(b4,1.5)+[W(4,110,-52,20),W(4,150,-60,30),W(5,-14,-54,46),W(6,14,-10,60),W(6,36,0,54),W(6,44.5,0,42),W(6,44.5,0,26)],None,kilif=(6,sf),r=14,tip='Silikon hortum 4x6 mm',nereden='Valf 2 COM -> tutucu')
    # valf sinyali
    U,n=aux('A6'); o=O(U); D.kablo('Valf 2 sinyali',g,[tuple(o),tuple(o+n*6),W(5,-60,-14,-14),W(5,-58,-16,24),W(5,-44,-50,36),W(4,150,-58,28),W(4,110,-52,2)]+ic(b4,.3,-1)+ic(b3,.3,-1)+[W(2,184,WO+66,-2),W(2,146,WO+58,-2),W(2,120,WO+36,-2),W(2,106,WO+30,0),W(2,96,WO+12,0)],[D.KIR,D.SIY,D.SARI],1.2,9,U,tip='3x AWG26',nereden='A6 kartı AUX -> MOSFET modülü -> valf 2')
    # limit anahtarları
    for ad,yol in(('A1',[W(0,41,34.5,K_+30),W(0,46,39,K_+18),W(0,40,46,K_-10),W(0,18,46,40),W(0,8,30,12)]),('A2',[W(1,-30,WO-12,HS+45),W(1,-44,20,HS+48),W(1,-52,-24,HS+56),W(1,-40,-80,HS+44)]),('A3',[W(2,L1-14,WO+20,54),W(2,L1-10,WO+40,62),W(2,L1+30,WO+80,50),W(2,L1+34,WO+100,20)]),('A4',[W(3,12,0,-39),W(3,0,0,-46),W(3,-40,0,-44),W(3,-70,0,-34)]),('A5',[W(4,165,-37,8),W(4,150,-46,14),W(4,110,-44,-20),W(4,92,-44,-14)])):
        U,n=aux(ad); o=O(U); D.kablo(f'{ad} limit',g,yol+[tuple(o+n*10),tuple(o)],[D.SIY,D.SARI],1.2,8,None,U[1:],tip='2x AWG26',nereden=f'{ad} limit anahtarı -> {ad} kartı AUX')
K_=KP['KAIDE']
YATIR={'Üst kol':(X_,90),'Ön kol':(X_,-90),'Çatal yan kolu':(X_,90),'Bilek beşiği':(Y_,90),'Tutucu':(Y_,90),'A2 motor plakası':(X_,90),'A5 limit kolu':(X_,90),'A2 kasnak 80 diş':(X_,90),'A5 kasnak 60 diş':(X_,90)}
def baski_yonu(s):   # parçayı baskı tablasına yatırılmış döndürür
    a=s['sh'].copy()
    if s['grup'] in GRK:
        a.Placement=F[GRK.index(s['grup'])].inverse().multiply(a.Placement); y=s.get('yz') or (Placement(V(0,0,0),Rotation(*YATIR[s['ad']])) if s['ad'] in YATIR else Placement()); a.Placement=y.multiply(a.Placement)
    return a
def tasi():   # tutucudaki kart duruşla birlikte taşınır
    if DUR in('kaldirma','ara','gecis','tasima','ust','birakma'):
        T=F[6].multiply(cerceve(DURUS['alma'])[6].inverse())
        for s in m.S:
            if s['ad'].startswith('Deneme PCB'): q=s['sh'].copy(); q.Placement=T.multiply(q.Placement); s['sh']=q
EN_UZUN={'Kol hattı 2':390,'Kol hattı 3':656,'Kol hattı 4':405,'Kol hattı 5':199,'Kol hattı 6':257,'Kol hortumu 1':1314,'Kol hortumu 3':957,'Valf 2 sinyali':869}   # duruşlar içindeki en uzun boy (mm)
