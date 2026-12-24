# -*- coding: utf-8 -*-
"""dizgi_v1 mekanik modeli (FreeCAD). Bütün ölçüler P tablosundan gelir.
detay.py aynı klasörde durmalı. FreeCAD'de: Makro > Makrolar > Çalıştır. Ölçü değişince P'yi düzeltip yeniden çalıştırın.
Eksenler: X sağ, Y arka, Z yukarı. Z=0 tabla üst yüzü. Model X=0, Y=0, Z=0 (kafa yukarıda) konumunda çizilir."""
import FreeCAD as App, Part, math, os
from FreeCAD import Vector as V, Placement, Rotation
import sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.modules.setdefault('makine',sys.modules[__name__])
P=dict(
  SASI_X=500., SASI_Y=400.,        # şasi dış ölçüsü (VARSAYIM: "40x50 şasi")
  AYAK=70.,                        # yükseltici ayak (60-80 mm)
  TX=160., TY0=-95., TY1=150., TZ=45.,   # kurslar: X ±, Y min/max, Z aşağı
  BOSLUK=18.,                      # ray yüzü ile plaka arası (kayış payı)
  PL=6.,                           # alüminyum plaka kalınlığı
  KIRIS_ALT=132.,                  # X kirişi alt yüzü
  TABLA=(-320.,-240.,320.,350.,10.), TABLA_AYAK=60.,
  KAYIS_C=122.,                    # C ekseni kapalı GT2 kayış boyu
  UC=135.,                         # Z araba merkezinden kanül ucuna
  KONUM=(0.,0.,0.),                 # zincir ve servis payları bu X, Y, Z konumuna göre çizilir
  KAM_UST=(40.,-85.), KAM_ALT=(120.,-110.), PCB=(30.,20.,100.,80.))
S=[]   # (ad, grup, tür, renk, şekil, adet anahtarı, not)
R_BASKI=(.95,.45,.12); R_AL=(.72,.74,.77); R_PLK=(.16,.17,.19); R_CEL=(.6,.62,.65); R_SIY=(.08,.08,.09); R_PCB=(.05,.38,.18); R_TAB=(.86,.87,.88); R_PIR=(.8,.62,.25); R_MAV=(.25,.5,.85); R_BYZ=(.93,.93,.88)
X_,Y_,Z_=V(1,0,0),V(0,1,0),V(0,0,1)
def box(x0,y0,z0,x1,y1,z1): return Part.makeBox(abs(x1-x0),abs(y1-y0),abs(z1-z0),V(min(x0,x1),min(y0,y1),min(z0,z1)))
def cyl(x,y,z,r,h,d=Z_):
    if h<0: d=d*-1; h=-h
    return Part.makeCylinder(r,h,V(x,y,z),d)
def ring(x,y,z,r,ri,h,d=Z_): return cyl(x,y,z,r,h,d).cut(cyl(x,y,z,ri,h,d))
def fuse(*a):
    a=[q for x in a for q in (x if isinstance(x,list) else [x])]
    return a[0].multiFuse(a[1:]).removeSplitter() if len(a)>1 else a[0]
def cut(b,*a):
    a=[q for x in a for q in (x if isinstance(x,list) else [x])]
    return b.cut(a)
def poly(pts,d):   # düz çokgen -> kalınlık
    return Part.Face(Part.makePolygon([V(*p) for p in pts]+[V(*pts[0])])).extrude(d)
def add(ad,grup,tur,renk,sh,key=None,nt=''): S.append(dict(ad=ad,grup=grup,tur=tur,renk=renk,sh=sh,key=key or ad,nt=nt))
def mv(s,x=0,y=0,z=0,rot=None):
    s=s.copy(); s.Placement=Placement(V(x,y,z),rot or Rotation()).multiply(s.Placement); return s
# ---------- hazır parçalar ----------
_pc={}
def sigma(n,L):    # V-slot 2020 (n=1) / 2040 (n=2), +Z boyunca; 2040 Y'de 40
    if (n,L) in _pc: return _pc[n,L].copy()
    b=box(-10,-10*n,0,10,10*n,L); c=[]
    for k in range(n):
        yc=-10*(n-1)+20*k; c.append(cyl(0,yc,0,2.1,L))
        for a in (0,90,180,270):
            if n==2 and ((k==0 and a==90) or (k==1 and a==270)): dy=True
            pr=[(10,-4.6),(8.2,-3.1),(8.2,-5.5),(6.6,-5.5),(3.9,-2.8),(3.9,2.8),(6.6,5.5),(8.2,5.5),(8.2,3.1),(10,4.6)]
            ca,sa=math.cos(math.radians(a)),math.sin(math.radians(a))
            c.append(poly([(p[0]*ca-p[1]*sa,yc+p[0]*sa+p[1]*ca,0) for p in pr],V(0,0,L)))
    s=b.cut(c); _pc[n,L]=s; return s.copy()
def teker():       # V teker + rulman, eksen Z, ortalı
    pr=[(8,-5.1),(9.8,-5.1),(11.95,-2.95),(11.95,2.95),(9.8,5.1),(8,5.1)]; f=lambda p:Part.Face(Part.makePolygon([V(a,0,b) for a,b in p+p[:1]])).revolve(V(0,0,0),Z_,360)
    rl=[(2.52,-5.1),(4,-5.1),(4,-4.8),(6.8,-4.8),(6.8,-5.1),(8,-5.1),(8,5.1),(6.8,5.1),(6.8,4.8),(4,4.8),(4,5.1),(2.52,5.1)]
    return f(pr),f(rl)
def kasnak(d,hub=True):   # GT2 20 diş, eksen Z, kayış ortası z=0, göbek -Z'de
    d_=cyl(0,0,-3.5,6.12,7).cut([cyl(6.05*math.cos(i*math.pi/10),6.05*math.sin(i*math.pi/10),-4,.56,8) for i in range(20)]); s=fuse(d_,cyl(0,0,3.5,8,1),cyl(0,0,-4.5,8,1),cyl(0,0,-12,8,7.5)); return s.cut([cyl(0,0,-13,d/2,20),cyl(0,0,-8.2,1.5,9,X_),cyl(0,0,-8.2,1.5,9,Y_)])
def avara(): return fuse(cyl(0,0,-3.6,6.5,7.2),cyl(0,0,3.6,7.5,.8),cyl(0,0,-4.4,7.5,.8)).cut(cyl(0,0,-5,2.55,10))
def motor(L,mil=22.):   # montaj yüzü z=0, mil +Z, gövde -Z
    h=21.15; k=4.; p=[(-h+k,-h),(h-k,-h),(h,-h+k),(h,h-k),(h-k,h),(-h+k,h),(-h,h-k),(-h,-h+k)]
    uc=poly([(a,b,0) for a,b in p],V(0,0,-8)); alt=poly([(a,b,-L) for a,b in p],V(0,0,8)); q=[(a*.985,b*.985,-L+8) for a,b in p]
    delik=[cyl(x,y,0,1.5,-5) for x in(-15.5,15.5) for y in(-15.5,15.5)]
    bos=cyl(0,0,-L-5,2.5,L+30); return fuse(uc,alt,cyl(0,0,0,11,2)).cut(delik+[bos]), poly(q,V(0,0,L-16)).cut(bos), cyl(0,0,-L-1.5,2.5,L+1.5+mil)
def motorset(ad,grup,L,pl,mil=22.,key='NEMA17 motor 40 mm',up=(0,0,1)):
    a,b,c=motor(L,mil); t=-L-10
    for n,s,r,k in((ad+' kapak',a,R_AL,None),(ad+' gövde',b,R_SIY,None),(ad+' mil',c,R_CEL,None)):
        s.Placement=pl.multiply(s.Placement); add(n,grup,'satın' if n.endswith('gövde') else 'alt',r,s,key)
    ay=Part.makeCompound([cut(poly([(3.18*math.cos(math.radians(60*q))+x,3.18*math.sin(math.radians(60*q))+y,-L) for q in range(6)],V(0,0,-10)),cyl(x,y,-L-11,1.5,8)) for x in(-15.5,15.5) for y in(-15.5,15.5)]); ay.Placement=pl; add(ad+' ara parça',grup,'satın',R_PIR,ay,'M3 altı köşe ara parça 10 mm, bir ucu vidalı (4lü)')
    k=ad.replace(' motoru',''); n=pl.Rotation.multVec(V(0,0,-1)); detay.kart(k,grup,pl.multVec(V(0,0,-L-10)),n,up)
    for x in(-15.5,15.5):
        for y in(-15.5,15.5): detay.vida(grup,3,6,pl.multVec(V(x,y,-L-11.6)),n*-1,yer=f'{k} yardımcı kart')
    et=box(-12,-6,0,12,6,.15); q=pl.Rotation.multVec(V(1,0,0)); add(ad+' etiketi',grup,'alt',(.9,.9,.88),et.transformed(Placement(pl.multVec(V(-20.9,0,-L/2)),Rotation(pl.Rotation.multVec(V(0,1,0)),pl.Rotation.multVec(V(0,0,1)),q*-1,'ZXY')).toMatrix()))
def civata(x,y,z,L,d,r=2.5,kafa=4.4,kh=5):   # d: gövde yönü, kafa ters yönde
    return fuse(cyl(x,y,z,r,L,d),cyl(x,y,z,kafa,kh,d*-1))
def omega(z0,zp,xi,w=6.):      # kayışın avara altından kasnak üstünden geçen hattı, XZ düzleminde, +Y kalınlık w (ortalı)
    ri,rp=7.25,6.37; zi=z0+ri; D=math.hypot(xi,zp-zi); al=math.atan2(zp-zi,xi)-math.acos((ri+rp)/D); pts=[]
    n=14
    for i in range(n+1): t=-math.pi/2+(al+math.pi/2)*i/n; pts.append((-xi+ri*math.cos(t),zi+ri*math.sin(t)))
    for i in range(2*n+1): t=(math.pi+al)+(( -al)-(math.pi+al))*i/(2*n); pts.append((rp*math.cos(t),zp+rp*math.sin(t)))
    for i in range(n+1): t=(math.pi-al)+((3*math.pi/2)-(math.pi-al))*i/n; pts.append((xi+ri*math.cos(t),zi+ri*math.sin(t)))
    return pts
def serit(pts,h,w,kapali=False):   # orta çizgi -> 1.4 mm kalın kayış
    a=[];b=[];N=len(pts)
    for i in range(N):
        p,q=(pts[i-1],pts[(i+1)%N]) if kapali or 0<i<N-1 else ((pts[0],pts[1]) if i==0 else (pts[-2],pts[-1]))
        dx,dz=q[0]-p[0],q[1]-p[1]; L=math.hypot(dx,dz); nx,nz=-dz/L,dx/L; a.append((pts[i][0]+nx*h,pts[i][1]+nz*h)); b.append((pts[i][0]-nx*h,pts[i][1]-nz*h))
    f=lambda r:Part.Face(Part.makePolygon([V(x,-w/2,z) for x,z in r+r[:1]]))
    if kapali:
        A,B=f(a),f(b); s=A.cut(B) if A.Area>B.Area else B.cut(A)
    else: s=f(a+b[::-1])
    return Part.makeCompound([q.extrude(V(0,w,0)) for q in s.Faces])
def rot(ax,a): return Rotation(ax,a)
# ---------- ölçüler ----------
WX,WY,H=P['SASI_X']/2,P['SASI_Y']/2,P['AYAK']; RT=H+40; XR=WX-10; G=P['BOSLUK']; PL=P['PL']; XP=WX+G; BA=P['KIRIS_ALT']; BU=BA+40
WO=9.85                       # V teker ekseni - profil yüzü
YZ0,YZP,YI=76.,108.,26.5      # Y kayış hattı, motor ekseni, avara konumu
XZ0,XZP=BA+6,BA+38.           # X kayış hattı, motor ekseni
YB=10+G                       # arka plaka iç yüzü
YF=-14.; PF=YF-PL             # ön plaka arka/ön yüzü
ZT=190.                       # Z araba merkezi, kafa yukarıda
# ---------- 1 TABLA ----------
def tabla():
    x0,y0,x1,y1,t=P['TABLA']; b=box(x0,y0,-t,x1,y1,0); c=[]
    kx,ky=P['KAM_ALT']; c.append(cyl(kx,ky,-t-1,36.5,t+2)); px,py,_,_=P['PCB']
    for i in range(-4,5):
        for j in range(-3,4): c.append(cyl(px+i*20,py+j*20,-t-1,2.15,t+2))
    c+=[cyl(kx+i,ky+j,-t-1,1.7,t+2) for i in(-34,34) for j in(-34,34)]
    for sx in(-1,1):
        for sy in(-1,1): c+=[cyl(sx*(WX-41+k),sy*(WY+18),-t-1,2.75,t+2) for k in(-13,13)]
    c+=[cyl(x,y,-t-1,3.2,9.5) for x,y in((x0+30,y0+30),(x1-30,y0+30),(x0+30,y1-30),(x1-30,y1-30),(x0+30,55),(x1-30,55))]+[cyl(x+q,y,-t-1,2.2,t+2) for x in(-150.,-50.) for q in(12,84) for y in(-145.,-45.)]
    c+=[cyl(*[*detay.ana(a,b)][:2],-t-1,1.7,t+2) for a in(4.5,95.5) for b in(4.5,75.5)]+[cyl(*detay.pi(a,b),-t-1,1.4,t+2) for a in(3.5,61.5) for b in(3.5,52.5)]+[cyl(x,y,-t-1,1.7,t+2) for x,y in detay.POMPA_V+detay.ADAP_V+detay.STOP_V]+[box(-162,240,-t-1,-153,268,1)]+[cyl(x,y,-t-1,r,t+2) for x,y,r in kol.TABLA_DELIK]
    add('Tabla',"1 Tabla",'levha',R_TAB,cut(b,c),nt='10 mm MDF veya alüminyum kompozit')
    fa=P['TABLA_AYAK']
    for i,(x,y) in enumerate([(x0+30,y0+30),(x1-30,y0+30),(x0+30,y1-30),(x1-30,y1-30),(x0+30,55),(x1-30,55)]):
        add(f'Tabla ayağı {i+1}',"1 Tabla",'baskı',R_SIY,fuse(Part.makeCone(24,18,fa,V(x,y,-t-fa),Z_)).cut([cyl(x,y,-t-fa-1,2.75,fa+2),cyl(x,y,-t-fa-1,5,fa-8)]),'Tabla ayağı 60 mm')
    # PCB fikstürü
    px,py,pw,ph=P['PCB']; add('Deneme PCB',"1 Tabla",'iş parçası',R_PCB,box(px-pw/2,py-ph/2,15,px+pw/2,py+ph/2,16.6))
    for i,(sx,sy) in enumerate([(-1,-1),(1,-1),(1,1),(-1,1)]):
        k=fuse(box(-6,-6,0,12,12,15),box(-6,-6,15,12,0,18),box(-6,-6,15,0,12,18),box(-28,-6,0,-6,10,6)).cut([box(-26,-2.2,-1,-9,2.2,7)])
        # köşe: iç yüz (0,0), PCB içeri doğru; dört köşe aynalanır
        m=App.Matrix(); m.A11=-sx; m.A22=-sy; k=k.transformGeometry(m); k.translate(V(px+sx*pw/2,py+sy*ph/2,0)); add(f'PCB köşe kelepçesi {i+1}',"1 Tabla",'baskı',R_BASKI,k,'PCB köşe kelepçesi (2 sağ, 2 sol)')
    # besleyici
    for i,x in enumerate((-150.,-50.)):
        b=box(x,-150,0,x+96,-40,16); c=[]
        for k in range(8): xc=x+6+12*k; c+=[box(xc-4.15,-151,14.8,xc+4.15,-39,17),box(xc-2.0,-151,11,xc+3.4,-39,17)]
        c+=[cyl(x+q,y,-1,2.2,18) for q in(12,84) for y in(-145.0,-45.0)]+[cyl(x+q,y,6,3.8,11) for q in(12,84) for y in(-145.0,-45.0)]
        add(f'Şerit besleyici {i+1}',"1 Tabla",'baskı',R_BASKI,cut(b,c),'Şerit besleyici 8x8 mm')
        ser=[]; del_=[]; prc=[]
        for k in range(8 if i==0 else 4):
            xc=x+6+12*k; ser.append(box(xc-4,-150,14.8,xc+4,-40,15.6)); del_+=[cyl(xc-2.9,-148+4*q,14,.75,3) for q in range(27)]+[box(xc-.9,-147+4*q,14,xc+2.5,-145+4*q,17) for q in range(26)]; prc+=[box(xc,-146.6+4*q,14.2,xc+1.7,-145.4+4*q,15.2) for q in range(26) if q>k]
        add(f'Bileşen şeritleri {i+1}',"1 Tabla",'iş parçası',(.93,.93,.9),Part.makeCompound([a.cut([d for d in del_ if d.BoundBox.intersect(a.BoundBox)]) for a in ser])); add(f'Şeritteki bileşenler {i+1}',"1 Tabla",'iş parçası',(.12,.11,.1),Part.makeCompound(prc))
    # deneme kartı: pedler ve dizilmiş birkaç parça
    a0,b0=px-pw/2,py-ph/2; pd=[];si=[]
    for i in range(9):
        for j in range(4): u,w=a0+9+i*10,b0+9+j*7; pd+=[box(u-1.4,w-.6,16.6,u-.4,w+.6,16.64),box(u+.4,w-.6,16.6,u+1.4,w+.6,16.64)]; j<2 and si.append(box(u-1,w-.62,16.64,u+1,w+.62,17.2))
    for c,(u,w) in enumerate(((22,55),(50,55),(78,55))):
        for k in range(8):
            for s_ in(-1,1): pd.append(box(a0+u-4.5+1.27*k-.3,b0+w+s_*2.7-.8,16.6,a0+u-4.5+1.27*k+.3,b0+w+s_*2.7+.8,16.64))
        c<2 and si.append(box(a0+u-5,b0+w-2,16.7,a0+u+5,b0+w+2,18.2))
    add('Deneme PCB pedleri',"1 Tabla",'iş parçası',(.85,.68,.3),Part.makeCompound(pd)); add('Deneme PCB parçaları',"1 Tabla",'iş parçası',(.08,.08,.09),Part.makeCompound(si))
    # alt kamera
    g=box(kx-41,ky-41,-t-4,kx+41,ky+41,-t); tube=box(kx-19,ky-19,-t-46,kx+19,ky+19,-t-4); ic=box(kx-16,ky-16,-t-47,kx+16,ky+16,-t+1)
    k=fuse(g,tube).cut([ic,ring(kx,ky,-t-2,36,24.5,3)]+[cyl(kx+i,ky+j,-t-5,1.7,6) for i in(-34,34) for j in(-34,34)]+[cyl(kx-30,ky,-t-5,2.2,6)]+[box(kx-1.7+q,ky-20,-t-44,kx+1.7+q,ky+20,-t-30) for q in(-10,10)]+[box(kx-9,ky+15,-t-47,kx+9,ky+20,-t-38)])
    add('Alt kamera gövdesi',"1 Tabla",'baskı',R_BASKI,k)
    zc=-t-41; tr=box(kx-15.5,ky-15.5,zc-3,kx+15.5,ky+15.5,zc).cut([cyl(kx+i,ky+j,zc-4,1.1,5) for i in(-10.5,10.5) for j in(-2.5,10.0)]+[cyl(kx+q,ky+s*16,zc-1.5,1.25,-8*s,Y_) for q in(-10,10) for s in(-1,1)])
    add('Alt kamera tepsisi',"1 Tabla",'baskı',R_BASKI,tr); add('Pi kamera kartı',"1 Tabla",'elektronik',R_PCB,box(kx-12.5,ky-12,zc+1.5,kx+12.5,ky+12,zc+2.6).cut([cyl(kx+i,ky+j,zc,1.1,5) for i in(-10.5,10.5) for j in(-2.5,10.0)]),'Pi kamera'); add('Pi kamera lensi',"1 Tabla",'alt',R_SIY,fuse(box(kx-4.3,ky-4.3,zc+2.6,kx+4.3,ky+4.3,zc+5.5),cyl(kx,ky,zc+5.5,3,1.8)))
    add('Alt LED halkası',"1 Tabla",'elektronik',R_BYZ,ring(kx,ky,-t-2+.2,35.5,25,1.6),'LED halkası 71/50 (alt)'); add('Koruma camı',"1 Tabla",'satın',(.7,.85,.95),cyl(kx,ky,-2,36,2),'Koruma camı 72x2')
# ---------- 2 ŞASİ ----------
def sasi():
    g='2 Şasi'; 
    for s,n in((-1,'sol'),(1,'sağ')): add(f'Y profili {n}',g,'profil',R_AL,mv(sigma(2,2*WY),s*XR,-WY,H+20,Rotation(V(1,0,0),V(0,0,-1),V(0,1,0),'ZXY')) if 0 else yprof(s*XR),f'V-slot 2040 L={2*WY:.0f}')
    for s,n in((-1,'ön'),(1,'arka')): add(f'X traversi {n}',g,'profil',R_AL,xprof(s*(WY-10),H+20,2*WX-40),f'V-slot 2040 L={2*WX-40:.0f}')
    i=0
    for sx in(-1,1):
        for sy in(-1,1):
            i+=1; xi=sx*(WX-41); yi=sy*(WY-10)
            b=fuse(box(xi-19,yi-15,0,xi+19,yi+15,H),box(xi-19,sy*WY,H-12,xi+19,sy*(WY+8),H+18),box(xi-19,sy*WY,0,xi+19,sy*(WY+30),7),poly([(xi-3,sy*(WY+5),7),(xi-3,sy*(WY+28),7),(xi-3,sy*(WY+5),42)],V(6,0,0)))
            # tabla bağlantısı ve profil bağlantısı
            b=cut(b,[cyl(xi+k,sy*(WY+18),-1,2.75,9) for k in(-13,13)]+[cyl(xi+k,sy*(WY-1),H+10,2.75,12*sy,Y_) for k in(-11,11)]+[box(xi-14,yi-10,-1,xi+14,yi+10,H-14)])
            add(f'Yükseltici ayak {i}',g,'baskı',R_BASKI,b,'Yükseltici ayak 70 mm')
            for zz in(H+10,H+30):
                if zz>H+20 and sx<0 and sy<0: continue   # C motoruna yer
                xa=sx*(WX-20); ya=sy*(WY-20); add(f'Köşe bağlantı {i}{"a" if zz==H+10 else "b"}',g,'satın',R_AL,fuse(box(xa,ya,zz-8.5,xa-sx*20,ya-sy*4,zz+8.5),box(xa,ya,zz-8.5,xa-sx*4,ya-sy*20,zz+8.5),*[poly([(xa-sx*4,ya-sy*4,q),(xa-sx*18,ya-sy*4,q),(xa-sx*4,ya-sy*18,q)],V(0,0,2)) for q in(zz-8.5,zz+6.5)]).cut([cyl(xa-sx*14,ya+sy,zz,2.7,-6*sy,Y_),cyl(xa+sx,ya-sy*14,zz,2.7,-6*sx,X_)]),'2020 köşe bağlantısı')
            # kayış tutucu (Y)
            arka=sy>0; q=[box(sx*WX,sy*(WY-14),H,sx*(WX+16),sy*WY,H+18)]
            if arka: q.append(box(sx*WX,WY-4,H,sx*(WX+16),WY,H+32))
            # kayış yuvası, M4 profil vidası (kanal z=H+10), alttan M3 sıkma vidası
            k=fuse(*q).cut([box(sx*(WX+5.5),sy*(WY-16),YZ0-1.1,sx*(WX+12.8),sy*(WY+1),YZ0+1.0),cyl(sx*(WX-1),sy*(WY-7),H+10.6,2.2,18*sx,X_),cyl(sx*(WX+11),sy*(WY-7),H+10.6,3.8,6*sx,X_),cyl(sx*(WX+9),sy*(WY-3.5),H-1,1.25,7)])
            add(f'Y kayış tutucu {i}',g,'baskı',R_BASKI,k,'Y kayış tutucu '+('(arka, limit tırnaklı)' if arka else '(ön)'))
def disli(yan,ar,z,yon):   # dişleri altta GT2 kayış, 6 mm
    a,b=sorted(ar); p=[(a,z+.7),(a,z)]; k=a+.3
    while k+2<b: p+=[(k,z),(k+.35,z-.7),(k+1.0,z-.7),(k+1.35,z)]; k+=2
    p+=[(b,z),(b,z+.7)]
    return poly([(u,yan-3,w) for u,w in p],V(0,6,0)) if yon=='x' else poly([(yan-3,u,w) for u,w in p],V(6,0,0))
def kayis_duz():
    for s in(-1,1):
        for q in(-1,1): add(f'Y kayışı düz {s}{q}','2 Şasi','alt',R_SIY,disli(s*(WX+G/2),(q*(WY-1),P['KONUM'][1]+q*YI),YZ0,'y'))
    for q in(-1,1): add(f'X kayışı düz {q}','3 Köprü (Y)','alt',R_SIY,disli(10+G/2,(q*(XP-5.5),P['KONUM'][0]+q*YI),XZ0,'x'))
def yprof(x):
    s=sigma(2,2*WY); s.rotate(V(0,0,0),X_,90); s.translate(V(x,WY,H+20)); return s    # 40 mm yön -> Z
def xprof(y,z,L):
    s=sigma(2,L); s.rotate(V(0,0,0),Z_,90); s.rotate(V(0,0,0),X_,0); s.rotate(V(0,0,0),Y_,90)
    # kesit 40 mm yönü Z olacak şekilde
    bb=s.BoundBox
    if bb.ZLength<30: s.rotate(V(0,0,0),X_,90)
    bb=s.BoundBox; s.translate(V(-bb.Center.x,y-bb.Center.y,z-bb.Center.z)); return s
# ---------- 3 KÖPRÜ (Y) ----------
def plaka_yan():   # YZ düzleminde, x=0..PL
    pts=[(-34,50),(34,50),(44,60),(44,122),(26,140),(26,174),(18,182),(-18,182),(-26,174),(-26,140),(-44,122),(-44,60)]
    pts=[(0,a,b) for a,b in pts]; s=poly(pts,V(PL,0,0)); c=[cyl(-1,0,YZP,11.5,PL+2,X_)]
    c+=[cyl(-1,a,YZP+b,1.7,PL+2,X_) for a in(-15.5,15.5) for b in(-15.5,15.5)]+[cyl(-1,a,YZ0+7.25,2.6,PL+2,X_) for a in(-YI,YI)]+[cyl(-1,0,BA+b,2.75,PL+2,X_) for b in(10,30)]
    c+=[cyl(-1,a,RT+WO,2.6,PL+2,X_) for a in(-34,34)]+[cyl(-1,a,H-WO,3.6,PL+2,X_) for a in(-34,34)]
    c+=[cyl(-1,a,95,1.1,PL+2,X_) for a in(29.3,38.8)]+[cyl(-1,a,177,2.2,PL+2,X_) for a in(-9,9)]+[cyl(-1,a,62,2.2,PL+2,X_) for a in(-12,12)]
    return s.cut(c)
def kopru():
    g='3 Köprü (Y)'; add('X kirişi',g,'profil',R_AL,xprof(0,BA+20,2*XP),f'V-slot 2040 L={2*XP:.0f}')
    for s,n in((-1,'sol'),(1,'sağ')):
        p=plaka_yan(); p=p.mirror(V(0,0,0),X_) if s<0 else p; p.translate(V(s*XP,0,0)); add(f'Yan plaka {n}',g,'metal',R_PLK,p,'Yan plaka (6 mm Al)')
        for a in(-34,34):
            for z,e in((RT+WO,'üst'),(H-WO,'alt')):
                for t,rk,ek in zip(teker(),(R_SIY,R_CEL),('',' rulmanı')): t.rotate(V(0,0,0),Y_,90); t.translate(V(s*XR,a,z)); add(f'V teker Y {n} {e} {"ön" if a<0 else "arka"}{ek}',g,'alt' if ek else 'satın',rk,t,'V teker takımı (625 rulmanlı)')
                add(f'Teker ara parçası Y {n} {e} {a}',g,'alt',R_CEL,fuse(ring(s*XP,a,z,4 if e=='üst' else 5.5,2.55,XP-XR-5.1,X_*-s)))
        motorset(f'Y{"" if s<0 else "2"} motoru',g,40,Placement(V(s*(XP+PL),0,YZP),Rotation(Z_,X_*-s)))
        k=kasnak(5); k.Placement=Placement(V(s*(WX+G/2),0,YZP),Rotation(Z_,X_*-s)); add(f'Y kasnağı {n}',g,'satın',R_AL,k,'GT2 20 diş kasnak, 5 mm delik')
        for a in(-YI,YI):
            v=avara(); v.Placement=Placement(V(s*(WX+G/2),a,YZ0+7.25),Rotation(Z_,X_)); add(f'Y avara {n} {"ön" if a<0 else "arka"}',g,'satın',R_CEL,v,'Düz avara 5 mm delik, 13 mm')
            add(f'Y avara ara halkası {n} {a}',g,'alt',R_CEL,ring(s*XP,a,YZ0+7.25,4,2.55,4.5,X_*-s))
        b=serit(omega(YZ0,YZP,YI),.7,6); b.rotate(V(0,0,0),Z_,90); b.translate(V(s*(WX+G/2),0,0)); add(f'Y kayışı {n} (omega)',g,'alt',R_SIY,b)
        add(f'Y limit anahtarı {n}',g,'satın',R_SIY,box(s*XP,24,92,s*(XP-6.4),44,98.5),'Mikro limit anahtarı')
        # X kayış tutucu
        q=[box(s*(XP-2),10,BA,s*(XP-18),10+G-1,BA+17)]
        if s<0: q+=[box(-(XP-2),10,BA,-(XP-18),16,BA+34),box(-(XP-2),10,BA+27,-224,24,BA+34)]
        k=fuse(*q).cut([box(s*(XP-5),10+5.5,XZ0-1.1,s*(XP-20),10+12.8,XZ0+1.0),cyl(s*(XP-10),9,BA+10,2.7,20,Y_),cyl(s*(XP-10),22,BA+10,4.8,8,Y_),cyl(s*(XP-6),19,BA-1,1.25,6)]); add(f'X kayış tutucu {n}',g,'baskı',R_BASKI,k,'X kayış tutucu '+('(sol, limit tırnaklı)' if s<0 else '(sağ)'))
# ---------- 4 ARABA (X) ----------
TW=46.
ZR=[ZT-60.5+k*25 for k in range(4)]    # MGN12 ray delikleri (100 mm ray, uç 12.5)
RZ0=ZR[0]-12.5
def plaka_on():    # XZ düzlemi, y=0..-PL (ön yüz -PL)
    pts=[(-52,112),(52,112),(62,122),(62,209),(52,219),(-22,219),(-62,190),(-62,122)]; pts[5]=(-33,219)
    s=poly([(a,0,b) for a,b in pts],V(0,-PL,0)); c=[cyl(sx*TW,1,z,2.6 if z>150 else 3.6,-PL-2,Y_) for sx in(-1,1) for z in(BU+WO,BA-WO)]
    c+=[cyl(0,1,z,1.7,-PL-2,Y_) for z in ZR]+[cyl(x,1,z,2.2,-PL-2,Y_) for x in(22,50) for z in(197,211)]+[cyl(57,1,z,1.7,-PL-2,Y_) for z in(149.2,156.5)]+[cyl(x,1,208.4,1.7,-PL-2,Y_) for x in(-30,-19)]
    return s.cut(c)
def plaka_arka():
    pts=[(-52,112),(52,112),(62,122),(62,184),(52,194),(-52,194),(-62,184),(-62,122)]; s=poly([(a,0,b) for a,b in pts],V(0,PL,0))
    c=[cyl(sx*TW,-1,z,2.6 if z>150 else 3.6,PL+2,Y_) for sx in(-1,1) for z in(BU+WO,BA-WO)]+[cyl(0,-1,XZP,11.5,PL+2,Y_)]
    c+=[cyl(a,-1,XZP+b,1.7,PL+2,Y_) for a in(-15.5,15.5) for b in(-15.5,15.5)]+[cyl(a,-1,XZ0+7.25,2.6,PL+2,Y_) for a in(-YI,YI)]+[cyl(x,-1,163,1.1,PL+2,Y_) for x in(-56.8,-47.3)]+[cyl(x,-1,188,1.7,PL+2,Y_) for x in(28,36)]
    return s.cut(c)
def araba():
    g='4 Araba (X)'; p=plaka_on(); p.translate(V(0,YF,0)); add('Ön plaka',g,'metal',R_PLK,p,'Ön plaka (6 mm Al)'); p=plaka_arka(); p.translate(V(0,YB,0)); add('Arka plaka',g,'metal',R_PLK,p,'Arka plaka (6 mm Al)')
    for sx in(-1,1):
        for z,e in((BU+WO,'üst'),(BA-WO,'alt')):
            for t,rk,ek in zip(teker(),(R_SIY,R_CEL),('',' rulmanı')): t.rotate(V(0,0,0),X_,90); t.translate(V(sx*TW,0,z)); add(f'V teker X {e} {"sol" if sx<0 else "sağ"}{ek}',g,'alt' if ek else 'satın',rk,t,'V teker takımı (625 rulmanlı)')
            add(f'Teker ara parçası X {e} {sx}',g,'alt',R_CEL,Part.makeCompound([ring(sx*TW,YF,z,4 if e=='üst' else 5.5,2.55,-YF-5.1,Y_),ring(sx*TW,5.1,z,4 if e=='üst' else 5.5,2.55,YB-5.1,Y_)]))
    motorset('X motoru',g,40,Placement(V(0,YB+PL,XZP),Rotation(Z_,Y_*-1)))
    k=kasnak(5); k.Placement=Placement(V(0,10+G/2,XZP),Rotation(Z_,Y_*-1)); add('X kasnağı',g,'satın',R_AL,k,'GT2 20 diş kasnak, 5 mm delik')
    for a in(-YI,YI):
        v=avara(); v.Placement=Placement(V(a,10+G/2,XZ0+7.25),Rotation(Z_,Y_)); add(f'X avara {"sol" if a<0 else "sağ"}',g,'satın',R_CEL,v,'Düz avara 5 mm delik, 13 mm')
        add(f'X avara ara halkası {a}',g,'alt',R_CEL,ring(a,YB,XZ0+7.25,4,2.55,4.5,Y_*-1))
    b=serit(omega(XZ0,XZP,YI),.7,6); b.translate(V(0,10+G/2,0)); add('X kayışı (omega)',g,'alt',R_SIY,b)
    add('X limit anahtarı',g,'satın',R_SIY,box(-62,YB,160,-42,YB-6.4,166.5),'Mikro limit anahtarı')
    r=box(-6,PF,RZ0,6,PF-8,RZ0+100).cut([box(-7,PF-3.5,RZ0-1,-5,PF-6,RZ0+101),box(5,PF-3.5,RZ0-1,7,PF-6,RZ0+101)]+[cyl(0,PF+1,z,1.75,-10,Y_) for z in ZR]+[cyl(0,PF-3.5,z,3,-6,Y_) for z in ZR]); add('MGN12 ray 100 mm',g,'satın',R_CEL,r)
    # Z motor braketi
    b=fuse(box(15,PF,219,61,-68,225),box(15,PF,190,61,PF-6,219),poly([(15,PF-6,219),(15,PF-6,205),(15,PF-20,219)],V(3,0,0)),poly([(57,PF-6,219),(57,PF-6,205),(57,PF-20,219)],V(4,0,0)))
    zy=-42.; b=b.cut([cyl(36,zy,218,11.5,8)]+[cyl(36+a,zy+c,218,1.7,8) for a in(-15.5,15.5) for c in(-15.5,15.5)]+[cyl(x,PF+1,z,2.2,-9,Y_) for x in(22,50) for z in(197,211)]+[cyl(x,PF-6,z,4.2,-14,Y_) for x in(22,50) for z in(197,211)]+[cyl(36+a,-26.5,204,3.2,15) for a in(-15.5,15.5)]); add('Z motor braketi',g,'baskı',R_BASKI,b)
    motorset('Z motoru',g,40,Placement(V(36,zy,225),Rotation(Z_,Z_*-1)),up=(0,-1,0))
    add('Kaplin 5-8',g,'satın',R_AL,ring(36,zy,194,9.5,2.5,25).cut([cyl(36,zy,193,4,9.6)]+[ring(36,zy,200+q*1.7,10,6.2,.8) for q in range(8)]+[cyl(36,zy,z,1.5,11,Y_*-1) for z in(197,216)]),'Esnek kaplin 5x8 mm'); add('T8 vida 82 mm',g,'satın',R_CEL,cut(cyl(36,zy,120.5,4,82),[ring(36,zy,122+q*2,4.2,3.1,.9) for q in range(34)]),'T8 vida (hatve 2, adım 8), 82 mm')
    # üst kamera
    kx,ky=P['KAM_UST']; b=fuse(box(54,PF,134,62,PF-6,160),box(54,PF,134,60,ky-24.5,146),box(kx-20,ky-24.5,134,60,ky+24.5,138)); b=b.cut([cyl(kx,ky,133,9,6)]+[cyl(kx+i,ky+j,133,1.1,6) for i in(-17,17) for j in(-17,17)]+[cyl(57,PF+1,z,1.7,-8,Y_) for z in(149.2,156.5)]+[cyl(kx,ky+j,133,1.7,6) for j in(-22,22)]+[box(kx-8,ky+12,133,kx+8,ky+17,139)])
    add('Üst kamera braketi',g,'baskı',R_BASKI,b); add('USB kamera kartı',g,'elektronik',R_PCB,box(kx-19,ky-19,130.4,kx+19,ky+19,132).cut([cyl(kx+i,ky+j,129,1.1,4) for i in(-17,17) for j in(-17,17)]),'USB kamera 38x38 (M12 lens)'); add('USB kamera lensi',g,'alt',R_SIY,fuse(box(kx-8,ky-8,125,kx+8,ky+8,130.4),cyl(kx,ky,116.5,7,8.5)))
    add('Üst kamera ara parçaları',g,'alt',R_PIR,Part.makeCompound([ring(kx+i,ky+j,132,2.2,1.1,2) for i in(-17,17) for j in(-17,17)]))
    lt=fuse(ring(kx,ky,115.8,22,8,1.6),*[box(kx-4,ky+q*19.6,115.8,kx+4,ky+q*24.5,134) for q in(-1,1)]).cut([cyl(kx,ky+j_,125,1.25,10) for j_ in(-22,22)])
    add('Üst LED tutucu',g,'baskı',R_BASKI,lt); add('Üst LED halkası',g,'elektronik',R_BYZ,ring(kx,ky,114.2,22,13,1.6),'LED halkası 44/26 (üst)')
    add('Z limit tutucu',g,'baskı',R_BASKI,fuse(box(-34,PF,205.5,-14.5,PF-6,214.2),box(-34,PF,211.8,-14.5,PF-16,214.2)).cut([cyl(x,PF+1,208.4,1.7,-13,Y_) for x in(-30,-19)]+[cyl(x,PF-11,211,1.1,4) for x in(-27,-17)])); add('Z limit anahtarı',g,'satın',R_SIY,box(-32,PF-7.8,214.2,-12,PF-14.2,220.7).cut([cyl(x,PF-11,214,1.1,8) for x in(-27,-17)]),'Mikro limit anahtarı')
# ---------- 5 KIZAK (Z) + 6 MİL (C) ----------
YS=PF-13          # araba ön yüzü
YM=YS-25.         # mil ekseni
CC=(P['KAYIS_C']-40)/2
def kizak():
    g='5 Kızak (Z)'; z=ZT; a=box(-13.5,PF-3,z-22.7,13.5,PF-13,z+22.7).cut([box(-6.3,PF,z-23,6.3,PF-8.3,z+23)]+[cyl(x,YS+4,z+k,1.25,-5,Y_) for x in(-10,10) for k in(-10,10)]); add('MGN12H araba',g,'satın',R_CEL,a)
    F=YM-14
    s=fuse(box(-14,YS,z-70,14,YS-8,z+22.7),                          # sırt
      box(-14,YS,z-70,14,F,z-63), box(-14,YS,z-45,14,F,z-38),         # alt / üst rulman kolu
      box(-CC-23,YS-3,z-45,-14,YM-22,z-38),                           # C motor tablası
      box(-CC-23,YS-3,z-60,-14,YS-8,z-45),                            # tabla kirişi
      box(-CC-23,YM-19,z-53,-14,YM-22,z-45),                          # ön kaburga
      box(14,YS,z-18,52,YS-21,z-10), box(14,YS,z-30,29,YS-6,z-18),    # somun kolu
      poly([(14,YS-6,z-10),(14,YS,z-10),(14,YS,z+4)],V(4,0,0)))
    d=[cyl(x,YS+1,z+k,1.7,-10,Y_) for x in(-10,10) for k in(-10,10)]+[cyl(x,YS-4.5,z+k,3.2,-6,Y_) for x in(-10,10) for k in(-10,10)]
    d+=[cyl(0,YM,z-68,8.05,6),cyl(0,YM,z-71,6.5,4),cyl(0,YM,z-46,8.05,6),cyl(0,YM,z-41,6.5,4)]
    d+=[fuse(cyl(-CC-1.5,YM,z-46,11.5,9),cyl(-CC+1.5,YM,z-46,11.5,9),box(-CC-1.5,YM-11.5,z-46,-CC+1.5,YM+11.5,z-37))]
    for i in(-15.5,15.5):
        for j in(-15.5,15.5): x=-CC+i; d.append(fuse(cyl(x-1.5,YM+j,z-46,1.7,9),cyl(x+1.5,YM+j,z-46,1.7,9),box(x-1.5,YM+j-1.7,z-46,x+1.5,YM+j+1.7,z-37)))
    d+=[cyl(36,-42,z-19,5.3,12)]+[cyl(36+8*math.cos(t),-42+8*math.sin(t),z-19,1.7,12) for t in(math.pi/4,3*math.pi/4,5*math.pi/4,7*math.pi/4)]
    d+=[cyl(-CC+i,YM+15.5,z-61,3.3,16) for i in(-15.5,15.5)]
    add('Z-C kızak gövdesi',g,'baskı',R_BASKI,cut(s,d))
    nt=fuse(cyl(36,-42,z-10,11,3.5),cyl(36,-42,z-21.5,5.1,11.5)).cut([cyl(36,-42,z-22,4.1,16)]+[cyl(36+8*math.cos(t),-42+8*math.sin(t),z-11,1.7,6) for t in(math.pi/4,3*math.pi/4,5*math.pi/4,7*math.pi/4)]); add('T8 somun',g,'satın',R_PIR,nt)
    motorset('C motoru',g,40,Placement(V(-CC,YM,z-38),Rotation(Z_,Z_*-1)),up=(0,1,0))
    k=kasnak(5); k.Placement=Placement(V(-CC,YM,z-50.5),Rotation()); add('C motor kasnağı',g,'satın',R_AL,k,'GT2 20 diş kasnak, 5 mm delik')
    pts=[]; n=12
    for i in range(n+1): t=-math.pi/2+math.pi*i/n; pts.append((6.37*math.cos(t),6.37*math.sin(t)))
    for i in range(n+1): t=math.pi/2+math.pi*i/n; pts.append((-CC+6.37*math.cos(t),6.37*math.sin(t)))
    b=serit(pts,.7,6,True); b.rotate(V(0,0,0),X_,90); b.translate(V(0,YM,z-50.5)); add('C kayışı',g,'satın',R_SIY,b,f'GT2 kapalı kayış {P["KAYIS_C"]:.0f} mm, 6 mm')
    for zz,n_ in((z-68,'alt'),(z-45,'üst')): add(f'Rulman 688ZZ {n_}',g,'satın',R_CEL,ring(0,YM,zz,8,4,5),'Rulman 688ZZ (8x16x5)')
    # mil grubu
    g='6 Mil (C)'; m=fuse(cyl(0,YM,z-92,4,72),cyl(0,YM,z-88,6.5,2)).cut([cyl(0,YM,z-93,2.1,74),box(-5,YM-1,z-66,5,YM+1,z-56)]); add('İçi boş mil 8 mm',g,'metal',R_CEL,m,nt='8 mm h6, iç 4.2, iki uç M5 diş')
    k=kasnak(8); k.Placement=Placement(V(0,YM,z-50.5),Rotation()); k=k.cut(cyl(-9,YM,z-58,1.0,18,X_)); add('Mil kasnağı',g,'satın',R_AL,k,'GT2 20 diş kasnak, 8 mm delik'); add('Kama pimi 2x14',g,'satın',R_CEL,cyl(-7,YM,z-58,.95,14,X_))
    # yay: 86 -> 68.5 arası
    hx=Part.makeHelix(3.4,17,5.0); w=Part.Wire(hx.Edges); pr=Part.Wire(Part.makeCircle(.4,V(5.0,0,0),Y_)); y=w.makePipeShell([pr],True,True); y.translate(V(0,YM,z-85.6)); add('Uyum yayı',g,'satın',R_MAV,y,'Bası yayı iç 9.2, tel 0.8, boy 18')
    add('Üst bilezik',g,'satın',R_CEL,fuse(ring(0,YM,z-40,5.6,4,2.5),ring(0,YM,z-37.5,8,4,8)),'Mil bileziği 8 mm + 2.5 mm ara halka')
    add('Hortum rakoru M5',g,'satın',R_PIR,fuse(cyl(0,YM,z-24,2.05,4),cyl(0,YM,z-20,4,4),cyl(0,YM,z-16,2.2,10)).cut(cyl(0,YM,z-25,1.2,20))); add('Luer-lock adaptör M5',g,'satın',R_CEL,fuse(cyl(0,YM,z-92,2.05,4),cyl(0,YM,z-97,5,5),cyl(0,YM,z-106,3.8,9)).cut(cyl(0,YM,z-107,1.2,20)))
    add('Küt kanül 21G',g,'satın',R_MAV,fuse(cyl(0,YM,z-116,3,10),Part.makeCone(1.2,2.6,6.3,V(0,YM,z-122.3),Z_)).cut(cyl(0,YM,z-123,.3,20)),'Küt (blunt) kanül 21G, 12.7 mm'); add('Kanül iğnesi',g,'alt',R_CEL,ring(0,YM,z-P['UC'],.41,.255,13.2))
# ---------- 7 ELEKTRONİK ----------
def elektronik():   # kompakt blok: Pi 4 altta, ana kart 40 mm üstünde, adaptör yan yatık arkada, pompa grubu solda, acil stop sol arka köşede
    g='7 Elektronik'; A=detay.ana; Q=detay.pi; ZA=detay.ZA
    add('Ana kart ayakları',g,'satın',R_PIR,Part.makeCompound([cut(poly([(A(a,b).x+3.18*math.cos(math.radians(60*q)),A(a,b).y+3.18*math.sin(math.radians(60*q)),0) for q in range(6)],V(0,0,ZA)),cyl(A(a,b).x,A(a,b).y,-1,1.5,ZA+2)) for a in(4.5,95.5) for b in(4.5,75.5)]),'M3 altı köşe ara parça 40 mm (4lü, ana kart)')
    detay.KRT.append(('Ana taraf kartı',g,'ana_taraf',Placement(V(detay.AX0,detay.AY0,ZA),Rotation())))
    add('Pi ayakları',g,'satın',R_PIR,Part.makeCompound([ring(*Q(a,b),0,2.5,1.25,8) for a in(3.5,61.5) for b in(3.5,52.5)]),'M2.5 ara parça 8 mm (4lü)')
    def L_(a,b,c,d_,e,f): (x0,y0),(x1,y1)=Q(a,b),Q(d_,e); return box(x0,y0,8+c,x1,y1,8+f)   # Pi yerel kutu -> dünya
    def pk(ad,L,rk): add(ad,g,'alt',rk,Part.makeCompound([L_(*q) for q in L]))
    add('Raspberry Pi 4',g,'elektronik',(.02,.3,.14),L_(0,0,0,85,56,1.4).cut([cyl(*Q(a,c),7,1.35,4) for a in(3.5,61.5) for c in(3.5,52.5)]),'Raspberry Pi 4')
    pk('Pi işlemci kapağı',[(24,18,1.4,39,33,3.4)],R_CEL); pk('Pi çipleri',[(48,23,1.4,57,33,2.4),(59,33,1.4,65,40,2.4),(58,20,1.4,64,26,2.4),(6.5,20,1.4,11,25,2.4)],R_SIY); pk('Pi WiFi kalkanı',[(6.5,34,1.4,18.5,46,2.9)],R_CEL)
    add('Pi USB soketleri',g,'alt',R_CEL,Part.makeCompound([L_(70,c-6.6,1.4,88,c+6.6,17).cut([L_(76,c-5.9,z,89,c+5.9,z+5.2) for z in(2.6,10.3)]) for c in(9,27)])); pk('Pi USB dilleri',[(78,c-5.2,z,87.5,c+5.2,z+1.6) for c in(9,27) for z in(5.4,13)],(.1,.3,.8))
    add('Pi Ethernet soketi',g,'alt',R_CEL,L_(66,37.75,1.4,87,53.75,15).cut(L_(75,39.75,3,88,51.75,12)))
    pk('Pi HDMI, USB-C, ses',[(23,-1,1.4,29.5,6.5,4.6),(36.5,-1,1.4,43,6.5,4.6),(6.7,-1,1.4,15.7,6.3,4.7),(50.5,0,1.4,57.5,12,7.4)],R_CEL); pk('Pi CSI ve DSI',[(43.5,1,1.4,46.5,22,7),(2.5,17,1.4,5.5,38,7)],R_BYZ)
    pk('Pi GPIO gövdesi',[(7.1,49.9,1.4,57.9,55,3.9)],R_SIY); add('Pi GPIO pinleri',g,'alt',R_PIR,Part.makeCompound([L_(8.07+2.54*i,50.9+2.54*k,3,8.67+2.54*i,51.5+2.54*k,10) for i in range(20) for k in(0,1)]))
    # adaptör: uzun kenarı üstünde dik durur (taban 36 mm, boy 50 mm), havalandırma yüzü arkaya bakar
    def yat(s): s.Placement=Placement(V(-348,309,322),Rotation(X_,-90)).multiply(s.Placement); return s
    k=box(112,272,0,310,322,36); k=k.cut([box(113.2,273.2,1.2,308.8,320.8,34.8),box(111,274,1.2,142,320,37)]+[box(152+12*i,278+14*q,34,152+12*i+3,278+14*q+9,37) for i in range(12) for q in range(3)]); add('12V 10A slim adaptör',g,'satın',R_AL,yat(k),nt='188-200 x 46-51 x 24-37 mm; ürün gelince ölçülecek')
    add('Adaptör klemensi',g,'alt',(.08,.08,.09),yat(fuse(box(120,276,1.2,134,318,13),*[box(119,276+q*8.4,13,134,277+q*8.4,17) for q in range(6)]))); add('Adaptör klemens vidaları',g,'alt',R_CEL,yat(Part.makeCompound([cyl(127,280.7+q*8.4,13,3,1.5).cut(box(123,280.3+q*8.4,14,131,281.1+q*8.4,15)) for q in range(5)])))
    vd=[cyl(x,y,-1,1.25,11) for x,y in detay.ADAP_V]
    kp=box(-248,305.6,0,-202,348.4,53.6).cut(box(-245,308.6,-1,-201,345.4,50.6)).fuse([box(-245.5,307,0,-237,316,12),box(-245.5,338,0,-237,347,12)]).removeSplitter().cut(vd+[cyl(-240,344,18.5,3.8,8,Y_),box(-244,304,36,-231,310,46)]); add('Adaptör klemens kapağı',g,'baskı',R_BASKI,kp,nt='220 V klemensini örter, adaptörü tablaya bastırır')
    kp=box(-56,305.6,0,-25,348.4,53.6).cut(box(-57,308.6,-1,-28,345.4,50.6)).fuse([box(-37,307,0,-27.5,316,12),box(-37,338,0,-27.5,347,12)]).removeSplitter().cut(vd+[box(-29,314+6*i,18,-24,317+6*i,46) for i in range(5)]); add('Adaptör uç kapağı',g,'baskı',R_BASKI,kp,nt='adaptörün diğer ucunu tutar, havalandırmalı')
    p=lambda s:mv(s,12,-15); u=lambda s,x:mv(s,x)
    add('Vakum pompası',g,'satın',R_CEL,p(fuse(cyl(-255,300,16,12,32,X_),cyl(-256.5,300,16,4,2,X_))),nt='FIT0801 tipi, ölçü temsili'); add('Pompa başlığı',g,'alt',(.12,.12,.13),p(fuse(cyl(-223,300,16,13.5,26,X_),cyl(-197,300,16,2.1,7,X_),cyl(-210,300,29,2.1,8))))
    add('Pompa kelepçesi',g,'baskı',R_BASKI,p(fuse(box(-250,281,0,-236,319,6),cyl(-250,300,16,15.5,14,X_)).cut([cyl(-251,300,16,12.2,16,X_),box(-251,290,22,-235,310,33),box(-251,280,-3,-235,320,0),cyl(-243,286.2,-1,1.7,16),cyl(-243,313.8,-1,1.7,16),cyl(-243,286.2,6,3.2,14),cyl(-243,313.8,6,3.2,14)])))
    add('3 yollu valf',g,'satın',R_BYZ,u(fuse(box(-240,245,0,-213,262,16),cyl(-213,253,8,1.9,8,X_),cyl(-226,262,8,1.9,8,Y_),cyl(-240,253,8,1.9,-8,X_)),-27),nt='DFR0866 tipi, ölçü temsili'); add('Valf bobini',g,'alt',R_CEL,u(box(-233,246.5,16,-215,260.5,16.8),-27))
    add('Basınç sensörü',g,'elektronik',R_PCB,u(box(-190,245,2,-168,262,3.6),-32),'XGZP6847A'); add('Basınç sensörü gövdesi',g,'alt',R_SIY,u(fuse(box(-187,246.5,3.6,-173,259.5,8.6),cyl(-180,253,8.6,1.9,8)),-32))
    ex,ey=detay.STOP
    add('Acil stop kutusu',g,'baskı',(.95,.8,.1),box(ex-30,ey-30,0,ex+30,ey+30,45).cut([box(ex-27,ey-27,-1,ex+27,ey+27,42),cyl(ex,ey,40,11.2,10),cyl(ex,ey-32,12,3.2,6,Y_)]).fuse([box(ex+a,ey+b,0,ex+a+9,ey+b+8,14) for a in(-27,18) for b in(-27,19)]).removeSplitter().cut([cyl(x,y,-1,1.25,13) for x,y in detay.STOP_V]))
    add('Acil stop gövdesi',g,'alt',R_SIY,fuse(cyl(ex,ey,14,11,31),cyl(ex,ey,45,14,4))); add('Acil stop mantarı',g,'satın',(.8,.05,.05),fuse(cyl(ex,ey,49,10,5),Part.makeCone(17,20,8,V(ex,ey,54),Z_),Part.makeCone(20,16,5,V(ex,ey,62),Z_)),'Acil stop NC 22 mm, en az 5 A DC')
import detay, kol
GR=['1 Tabla','2 Şasi','3 Köprü (Y)','4 Araba (X)','5 Kızak (Z)','6 Mil (C)','7 Elektronik','8 Sabit kablolama']+kol.GRK+[kol.GRKB]
def yumusat(s):   # baskı parçalarının dış düşey kenarlarına küçük pah/yarıçap
    a=s['sh']; b0=a.BoundBox
    if any(k in s['ad'] for k in('besleyici','kayış tutucu','limit','LED','tepsi','braket')): return a
    e=[q for q in a.Edges if len(q.Vertexes)==2 and q.Curve.TypeId=='Part::GeomLine' and abs(q.tangentAt(q.FirstParameter).z)>.999 and q.Length>5 and abs(q.CenterOfMass.x-b0.Center.x)>b0.XLength/2-.01 and abs(q.CenterOfMass.y-b0.Center.y)>b0.YLength/2-.01]
    try: f=a.makeFillet(2,e) if e else a; return f if f.isValid() and len(f.Solids)==len(a.Solids) else a
    except Exception: return a
def kur():
    if S: return S
    tabla(); sasi(); kopru(); araba(); kizak(); elektronik(); kayis_duz(); detay.tasiyici(); detay.vidalar(); kol.kur(); detay.kablaj(); kol.kablaj(); kol.tasi()
    for s in S:
        if s['tur']=='baskı' and s['grup'][0]!='K': s['sh']=yumusat(s)
        assert s['sh'].isValid() or s['tur'] in('alt','kablo','kılıf'), s['ad']
    return S
def belge(yol=None,basit=False):   # basit: kartlar düz levha (küçük STEP için)
    kur(); d=App.newDocument('dizgi_v1_mekanik'); t=d.addObject('Spreadsheet::Sheet','Konum')
    for c,v in(('A1','Eksen'),('B1','Konum (mm / derece)'),('C1','Aralık'),('A2','X'),('A3','Y'),('A4','Z'),('A5','C'),('C2',f'±{P["TX"]:.0f}'),('C3',f'{P["TY0"]:.0f} .. {P["TY1"]:.0f}'),('C4',f'0 .. -{P["TZ"]:.0f} (aşağı eksi)'),('C5','±180')): t.set(c,v)
    for c,n in(('B2','X_konum'),('B3','Y_konum'),('B4','Z_konum'),('B5','C_aci')): t.set(c,'0'); t.setAlias(c,n)
    kok=d.addObject('App::Part','Makine'); kok.Label='dizgi_v1 PnP'; G_={}
    for i,g in enumerate(GR): o=d.addObject('App::Part','G%d'%(i+1)); o.Label=g; G_[g]=o
    for g in('1 Tabla','2 Şasi','3 Köprü (Y)','7 Elektronik'): kok.addObject(G_[g])
    G_['3 Köprü (Y)'].addObject(G_['4 Araba (X)']); G_['4 Araba (X)'].addObject(G_['5 Kızak (Z)']); G_['5 Kızak (Z)'].addObject(G_['6 Mil (C)'])
    kok.addObject(G_['8 Sabit kablolama']); kok.addObject(G_[kol.GRK[0]]); kok.addObject(G_[kol.GRKB]); [G_[a].addObject(G_[b]) for a,b in zip(kol.GRK,kol.GRK[1:])]; YER={g:f.inverse() for g,f in zip(kol.GRK,kol.F)}; pn=lambda g,p:YER[g].multiply(p) if g in YER else p
    t.set('A7','Kol (derece)')
    for i in range(6): t.set(f'A{8+i}',f'A{i+1}'); t.set(f'B{8+i}',f'{kol.DURUS[kol.DUR][i]:.3f}'); t.setAlias(f'B{8+i}',f'Kol_A{i+1}'); t.set(f'C{8+i}','%d .. %d'%kol.SINIR[i])
    for j,q in enumerate(('park','alma','birakma')): [t.set('DEF'[j]+str(8+i),f'{v:.2f}') for i,v in enumerate(kol.DURUS[q])]; t.set('DEF'[j]+'7',('Park','Alma','Bırakma')[j])
    ALT={}; KT={'vida':'Vidalar','pul':'Vidalar','kılıf':'Kablolar ve hortum','kablo':'Kablolar ve hortum','fiş':'Fişler'}
    def yer(s):
        a=KT.get(s['tur']); g=G_[s['grup']]
        if not a: return g
        if (s['grup'],a) not in ALT: q=d.addObject('App::Part','A%d'%len(ALT)); q.Label=a+' '+s['grup'][0]; g.addObject(q); ALT[s['grup'],a]=q
        return ALT[s['grup'],a]
    for tur in('yardimci_kart','ana_taraf'):
        M=None if basit else detay.kart_modeli(tur)
        if not M: M=[((.03,.22,.12),box(-25,-25,0,25,25,1.6) if tur=='yardimci_kart' else box(0,0,0,100,80,1.6))]
        L=[k for k in detay.KRT if k[2]==tur]; ks=d.addObject('App::Part','K_'+tur); ks.Label=L[0][0]
        for i,(rk,sh) in enumerate(M):
            o=d.addObject('Part::Feature',f'K_{tur}_{i}'); o.Shape=sh; ks.addObject(o)
            if App.GuiUp: o.ViewObject.ShapeColor=rk; o.ViewObject.LineWidth=1; o.ViewObject.Deviation=.5
        ks.Placement=pn(L[0][1],L[0][3]); G_[L[0][1]].addObject(ks)
        for k in L[1:]:
            q=d.addObject('App::Link','L_'+k[0][:2].strip()); q.Label=k[0]; q.LinkedObject=ks; q.LinkTransform=False; q.Placement=pn(k[1],k[3]); G_[k[1]].addObject(q)
    ek=d.addObject('App::DocumentObjectGroup','Eksenler'); ek.Label='Kablo merkez çizgileri (Cables Workbench için)'
    for ad,gr,q in detay.EKSEN:
        o=d.addObject('Part::Feature','E'); o.Label='Eksen: '+ad; c=Part.BSplineCurve(); c.interpolate(q); o.Shape=c.toShape() if len(q)>6 else Part.makePolygon(q); ek.addObject(o)
        if App.GuiUp: o.ViewObject.Visibility=False
    for i,s in enumerate(S):
        if basit and (s['tur']=='iş parçası' or ' damar ' in s['ad'] or 'insert' in s['ad'] or 'T somun' in s['ad'] or 'GPIO pin' in s['ad'] or 'motor kablosu' in s['ad']): continue
        if basit and 'duz' in s: s=dict(s,sh=s['duz'])
        if basit and 'kayışı düz' in s['ad']: b=s['sh'].BoundBox; s=dict(s,sh=box(b.XMin,b.YMin,b.ZMin,b.XMax,b.YMax,b.ZMax))
        o=d.addObject('Part::Feature','P%03d'%i); o.Label=s['ad']; sh=s['sh']
        if s['grup']=='6 Mil (C)': sh=sh.copy(); sh.translate(V(0,-YM,0))
        if s['grup'] in YER: sh=sh.copy(); sh.Placement=YER[s['grup']].multiply(sh.Placement)
        o.Shape=sh; o.addProperty('App::PropertyString','Tur','dizgi'); o.Tur=s['tur']; o.addProperty('App::PropertyString','Kalem','dizgi'); o.Kalem=s['key']; yer(s).addObject(o)
        if App.GuiUp: o.ViewObject.ShapeColor=s['renk']; o.ViewObject.LineWidth=1; o.ViewObject.Deviation=.3; o.ViewObject.DisplayMode='Shaded' if s['tur'] in('kablo','kılıf','vida','pul') or s['ad'].startswith(('Bileşen','Şeritteki','Deneme PCB ')) else 'Flat Lines'; o.ViewObject.Transparency=60 if 'ortum' in s['ad'] and s['tur']=='kablo' else 40 if s['ad']=='Koruma camı' else 0
    d.recompute(); G_['3 Köprü (Y)'].setExpression('Placement.Base.y','Konum.Y_konum * 1 mm'); G_['4 Araba (X)'].setExpression('Placement.Base.x','Konum.X_konum * 1 mm'); G_['5 Kızak (Z)'].setExpression('Placement.Base.z','Konum.Z_konum * 1 mm')
    G_['6 Mil (C)'].Placement=Placement(V(0,YM,0),Rotation(Z_,0)); G_['6 Mil (C)'].setExpression('Placement.Rotation.Angle','Konum.C_aci * 1 deg')
    V_=V; G_[kol.GRK[0]].Placement=kol.F[0]
    for i,(ax,p) in enumerate(((Z_,V(0,0,0)),(V(0,-1,0),V(0,0,kol.HS)),(V(0,-1,0),V(kol.L1,0,0)),(X_,V(0,0,0)),(V(0,-1,0),V(kol.L2,0,0)),(X_,V(0,0,0)))): o=G_[kol.GRK[i+1]]; o.Placement=Placement(p,Rotation(ax,30)); o.setExpression('Placement.Rotation.Angle',f'Konum.Kol_A{i+1} * 1 deg')
    d.recompute()
    if yol: d.FileName=yol; d.saveAs(yol)
    return d
def konum(s,x,y,z):
    g=s['grup'][0]; return V(x if g in'456' else 0, y if g in'3456' else 0, z if g in'56' else 0)
if __name__ in('__main__','makine') and App.GuiUp and not os.environ.get('MEK_SADECE'): belge()
