import json,math,csv,matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt; from matplotlib.backends.backend_pdf import PdfPages; from matplotlib.collections import LineCollection; from matplotlib.path import Path; from matplotlib.patches import PathPatch
from OCP.BRep import BRep_Builder; from OCP.BRepTools import BRepTools; from OCP.TopoDS import TopoDS_Shape,TopoDS
from OCP.HLRBRep import HLRBRep_PolyAlgo,HLRBRep_PolyHLRToShape; from OCP.HLRAlgo import HLRAlgo_Projector; from OCP.gp import gp_Ax2,gp_Pnt,gp_Dir; from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopExp import TopExp_Explorer; from OCP.TopAbs import TopAbs_EDGE; from OCP.BRepAdaptor import BRepAdaptor_Curve
B='/home/claude/mek/build/'; plt.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42})
MM=1/25.4; _c={}
def hlr(f,d,x,defl=.15):
    if (f,d,x) in _c: return _c[f,d,x]
    s=TopoDS_Shape(); BRepTools.Read_s(s,B+'brep/'+f+'.brep',BRep_Builder()); BRepMesh_IncrementalMesh(s,defl,False,.25,True)
    h=HLRBRep_PolyAlgo(); h.Load(s); h.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(0,0,0),gp_Dir(*d),gp_Dir(*x)))); h.Update(); e=HLRBRep_PolyHLRToShape(); e.Update(h); r=[]
    for q in(e.VCompound(),e.OutLineVCompound()):
        if q is None or q.IsNull(): continue
        z=TopExp_Explorer(q,TopAbs_EDGE)
        while z.More():
            c=BRepAdaptor_Curve(TopoDS.Edge(z.Current())); a,b=c.Value(c.FirstParameter()),c.Value(c.LastParameter()); r.append(((a.X(),a.Y()),(b.X(),b.Y()))); z.Next()
    _c[f,d,x]=r; return r
class Sayfa:
    n=0
    def __init__(s,ad,olcek):
        Sayfa.n+=1; s.f=plt.figure(figsize=(420*MM,297*MM)); s.a=s.f.add_axes([0,0,1,1]); s.a.set_xlim(0,420); s.a.set_ylim(0,297); s.a.axis('off'); s.r(8,8,404,281,.6); s.r(262,8,150,22,.5); s.t(265,22,ad,10,w='bold'); s.t(265,15.5,'dizgi_v1 PnP makinesi, mekanik v1.4',7.5); s.t(265,10.5,f'24.12.2026   Ölçek {olcek}   Birim: mm   Sayfa {Sayfa.n}/12',7)
    def r(s,x,y,w,h,l): s.a.add_patch(plt.Rectangle((x,y),w,h,fill=False,lw=l,ec='k'))
    def t(s,x,y,q,z=7,ha='left',va='baseline',w='normal',c='k',rot=0,bg=False): s.a.text(x,y,q,fontsize=z,ha=ha,va=va,weight=w,color=c,rotation=rot,bbox=dict(fc='w',ec='none',pad=.6) if bg else None)
    def cz(s,L,o,k,lw=.28,c='k'): s.a.add_collection(LineCollection([[(o[0]+a[0]*k,o[1]+a[1]*k),(o[0]+b[0]*k,o[1]+b[1]*k)] for a,b in L],linewidths=lw,colors=c,capstyle='round'))
    def ln(s,x0,y0,x1,y1,l=.25,c='#1f4e9c',ls='-'): s.a.plot([x0,x1],[y0,y1],lw=l,c=c,ls=ls,solid_capstyle='butt')
    def ok(s,x0,y0,x1,y1): s.a.annotate('',(x1,y1),(x0,y0),arrowprops=dict(arrowstyle='<|-|>',lw=.35,color='#1f4e9c',shrinkA=0,shrinkB=0,mutation_scale=5))
    def dh(s,o,k,x0,x1,y0,y1,yp,q=None):   # yatay ölçü: model x0..x1, uzatma y'leri, yp kağıt y
        a,b=o[0]+x0*k,o[0]+x1*k; s.ln(a,o[1]+y0*k,a,yp+math.copysign(1,yp-o[1]-y0*k)); s.ln(b,o[1]+y1*k,b,yp+math.copysign(1,yp-o[1]-y1*k)); s.ok(a,yp,b,yp); s.t((a+b)/2,yp+.7,q or f'{abs(x1-x0):g}',6.5,'center',c='#1f4e9c',bg=abs(b-a)>14)
    def dv(s,o,k,y0,y1,x0,x1,xp,q=None):
        a,b=o[1]+y0*k,o[1]+y1*k; s.ln(o[0]+x0*k,a,xp+math.copysign(1,xp-o[0]-x0*k),a); s.ln(o[0]+x1*k,b,xp+math.copysign(1,xp-o[0]-x1*k),b); s.ok(xp,a,xp,b); s.t(xp-.8,(a+b)/2,q or f'{abs(y1-y0):g}',6.5,'right','center',c='#1f4e9c',rot=90)
    def et(s,o,k,p,q,m): # etiket: model noktası p, metin kağıt q
        x,y=o[0]+p[0]*k,o[1]+p[1]*k; s.a.plot([x],[y],'o',ms=2,c='#b03a00'); s.ln(x,y,q[0],q[1],.35,'#b03a00'); s.t(q[0]+(1 if q[0]>=x else -1),q[1],m,7,'left' if q[0]>=x else 'right','center')
UST=((0,0,1),(1,0,0)); ON=((0,-1,0),(1,0,0)); SAG=((1,0,0),(0,1,0)); SOL=((-1,0,0),(0,-1,0)); ISO=((.62,-1,.72),(1,.62,0))
pdf=PdfPages(B+'dizgi_v1_teknik_resim.pdf'); say=[]
def bitir(s): pdf.savefig(s.f); s.f.savefig(B+f'sayfa{Sayfa.n}.png',dpi=110); plt.close(s.f)
# 1 GENEL
s=Sayfa('Genel yerleşim','1:5'); k=.2; o=(92,196); s.cz(hlr('tum',*UST),o,k,.2); s.t(92,277,'ÜSTTEN',8,'center',w='bold')
s.dh(o,k,-250,250,200,200,272-4); s.dh(o,k,-320,320,-240,-240,142); s.dv(o,k,-200,200,-250,-250,24); s.dv(o,k,-240,350,-320,-320,16)
yn=-59
s.a.add_patch(plt.Rectangle((o[0]-160*k,o[1]+(yn-95)*k),320*k,245*k,fill=False,ec='#c00000',lw=.8,ls='--')); s.t(o[0]-158*k,o[1]+(yn+150)*k+1,'kanül alanı 320 x 245',5.8,c='#c00000',bg=True)
o=(92,64); s.cz(hlr('tum',*ON),o,k,.2); s.t(92,125.5,'ÖNDEN',8,'center',w='bold'); s.dh(o,k,-268,268,132,132,42); s.dv(o,k,0,70,-228,-320,18); s.dv(o,k,0,132,-270,-320,12.5); s.dh(o,k,-341,341,95,95,36)
o=(250,64); s.cz(hlr('tum',*SAG),o,k,.2); s.t(258,125.5,'SAĞDAN',8,'center',w='bold'); s.dh(o,k,-200,200,90,90,41); s.dv(o,k,-70,289,-215,-42,193,None)
o=(246,196); s.cz(hlr('tum',*ISO),o,.17,.18); s.t(250,277,'İZOMETRİK',8,'center',w='bold')
Y0=270
for i,(a,b) in enumerate([('X kursu','±160 mm (320)'),('Y kursu','-95 .. +150 mm (245)'),('Z kursu','45 mm'),('C','±180° (hortum sınırı)'),('Kanül ucu yüksekliği','10 .. 55 mm'),('PCB üst yüzü','16,6 mm'),('Şerit üst yüzü','14,8 mm'),('X, Y çözünürlük','0,0125 mm (1/16)'),('Z çözünürlük','0,0025 mm (1/16, T8x8)'),('En küçük aralık','4 mm (kızak - şasi)')]): s.t(336,Y0-i*6.5,a,7,w='bold'); s.t(372,Y0-i*6.5,b,7)
s.t(336,198,'Hareket hiyerarşisi',8,w='bold')
for i,q in enumerate(['1 Tabla (sabit)','2 Şasi (sabit)','3 Köprü: Y, Y2 motorları','   4 Araba: X ve Z motoru, üst kamera','      5 Kızak: Z ekseni, C motoru','         6 Mil: C, vakum, kanül','7 Elektronik + acil stop (sabit, sol arkada)']): s.t(336,191.5-i*5.5,q,7)
s.t(336,148,'VARSAYIM: şasi dış ölçüsü 500 x 400,',6.8,c='#c00000'); s.t(336,143.5,'V-slot 2040 profil. Kesmeden önce ölçün.',6.8,c='#c00000'); s.t(336,136,'6 eksenli kol bu sayfada gizlidir: sayfa 10.',6.8); bitir(s)
# 2 PLAKALAR
J=json.load(open(B+'plaka.json')); s=Sayfa('Alüminyum plakalar, 6 mm','1:1'); TB=[]
for n,(ti,ox,oy,h) in {'yan_plaka':('Yan plaka, 2 adet (biri ters çevrilir)',68,88,'A'),'on_plaka':('Ön plaka, 1 adet',192,26,'B'),'arka_plaka':('Arka plaka, 1 adet',334,26,'C')}.items():
    d=J[n]; o=(ox,oy); p=d['kontur']; s.a.add_patch(plt.Polygon([(ox+a,oy+b) for a,b in p],fill=False,lw=.7)); x0,x1=min(a for a,_ in p),max(a for a,_ in p); y0,y1=min(b for _,b in p),max(b for _,b in p)
    s.t(ox,oy+y1+6,ti,8.5,'center',w='bold'); s.dh(o,1,x0,x1,y0 if n=='yan_plaka' else 122,y0 if n=='yan_plaka' else 122,oy+y0-9); s.dv(o,1,y0,y1,p[0][0],p[0][0],ox+x0-9); s.ln(ox,oy+y0-3,ox,oy+y1+3,.25,'#888','-.')
    for i,(x,y,c) in enumerate(d['delik']):
        s.a.add_patch(plt.Circle((ox+x,oy+y),c/2,fill=False,lw=.5)); s.ln(ox+x-c/2-1,oy+y,ox+x+c/2+1,oy+y,.2,'#888'); s.ln(ox+x,oy+y-c/2-1,ox+x,oy+y+c/2+1,.2,'#888'); s.t(ox+x+c/2+.6,oy+y+.9,f'{h}{i+1}',5.2,c='#b03a00'); TB.append((n,f'{h}{i+1}',x,y-y0,c))
gr={'yan_plaka':(16,142),'on_plaka':(128,142),'arka_plaka':(272,142)}
for n,(x,y) in gr.items():
    y=121; L=[q for q in TB if q[0]==n]; s.t(x,y,'Delik   X (eksenden)   Y (alttan)   Çap',5.8,w='bold')
    for i,(_,e,a,b,c) in enumerate(L):
        cx=x+(i//10)*56; yy=y-4.6-(i%10)*4.6; s.t(cx,yy,e,5.8); s.t(cx+18,yy,f'{a:g}',5.8,'right'); s.t(cx+32,yy,f'{b:g}',5.8,'right'); s.t(cx+44,yy,f'Ø{c:g}',5.8,'right')
s.t(16,64,'Ø7,2: eksantrik somun (teker boşluğu ayarı)   Ø23: motor göbeği   Ø5,2 / 5,5: M5   Ø3,4: M3   Ø4,4: M4   Ø2,2: mikro anahtar',6.8)
s.t(16,58,'Köşeler 45° pah. Lazer / su jeti için DXF dosyaları kullanılır, tablo denetim içindir. Kenar çapakları alınır. Zincir tepsisi: 560 x 44 x 3 mm, 6 delik (DXF).',6.8); bitir(s)
# 3 KAFA
s=Sayfa('Z-C kafa montajı','1:1,33'); k=.75; o=(112,45); s.cz(hlr('kafa',*ON),o,k,.25); s.t(110,276,'ÖNDEN',8,'center',w='bold')
E=[((36,255),(170,262),'Z motoru, NEMA17 40 mm + yardımcı kart'),((36,205),(170,222),'Esnek kaplin 5x8'),((40,181.5),(170,205),'T8 somun + vida'),((55,150),(170,170),'Üst kamera braketi'),((40,122),(170,150),'USB kamera, LED halkası'),((0,57.5),(170,88),'Küt kanül 21G, luer-lock'),((-58,165),(56,262),'C motoru, NEMA17 40 mm'),((-41,132),(56,118),'GT2 20 diş, 122 mm kapalı kayış'),((0,107),(56,100),'Uyum yayı, 5 mm')]
for p,q,mm in E: s.et(o,k,p,q,mm)
s.dh(o,k,-41,0,130,55,68,'41 (kayış ayarı ±1,5)'); s.dh(o,k,0,40,55,115,68,'40 kamera')
o=(318,45); s.cz(hlr('kafa',*SOL),o,k,.25); s.t(318,276,'SOLDAN',8,'center',w='bold'); s.dv(o,k,55,190,58,33,o[1] and 404,'135') if 0 else None
s.dv(o,k,55,289,58,42,236,'234'); s.dh(o,k,58,85,55,115,68,'27'); s.dh(o,k,20,58,112,55,60,'38'); bitir(s)
# 4 MİL KESİT
s=Sayfa('Mil kesiti (X = 0)','2:1'); k=2.; YM=-58.; o=(105-YM*-1*k*-1*-1,-105)
o=(110+58*k,-98)
for ad,r,F in json.load(open(B+'kesit.json')):
    for f in F:
        ps=[];cs=[]
        for w in f:
            q=[(o[0]+a*k,o[1]+b*k) for a,b in w]; ps+=q+[q[0]]; cs+=[Path.MOVETO]+[Path.LINETO]*(len(q)-1)+[Path.CLOSEPOLY]
        if ad.startswith(('MGN','Ön')): continue
        pp=PathPatch(Path(ps,cs),fc=[.35+.65*c for c in r],ec='k',lw=.45); s.a.add_patch(pp); kl=plt.Rectangle((o[0]-88*k,o[1]+53*k),58*k,125*k,transform=s.a.transData); pp.set_clip_path(kl)
s.ln(110,14,110,284,.3,'#888','-.'); s.t(110,286,'',6)
E=[((-56.4,170),(190,276),'Hortum rakoru M5, 4 mm hortum'),((-55,155.5),(190,258),'Mil bileziği: aşağı sınır, setuskurlu'),((-52,147.5),(190,244),'688ZZ üst rulman, alttan takılır'),((-51,137),(190,230),'GT2 20 diş kasnak, 8 mm delik'),((-52,131.5),(190,216),'Ø2x14 pim: kasnağı döndürür, mil içinde 10 mm yuvada kayar'),((-52,124.5),(190,202),'688ZZ alt rulman, üstten takılır'),((-53,112),(190,184),'Bası yayı: tel 0,8 / iç 9,2 / serbest boy 18'),((-55,103),(190,166),'İçi boş mil: Ø8 h6, iç Ø4,2, boy 72, iki uç M5 diş'),((-55,95),(190,150),'Luer-lock adaptör, M5'),((-55.5,78),(190,120),'Küt kanül 21G'),]
for p,q,mm in E: s.et(o,k,p,q,mm)
s.t(300,190,'Çalışma şekli',8,w='bold')
for i,q in enumerate(['1. Yay mili aşağı iter, bilezik üst kolda durur.','2. Kanül parçaya değince mil 5 mm yukarı kayar.','3. Pim yuvada kaldığı için açı bozulmaz.','4. Hortum burulur, C ±180° ile sınırlıdır.','5. Mil iki rulmanda kayar: h6 ve parlak yüzey şart.']): s.t(300,183-i*5.5,q,7)
s.dv(o,k,98,170,-62,-62,62,'72'); s.dv(o,k,127,147,-65,-65,70,'20') if 0 else None; bitir(s)
# 5 KIZAK
s=Sayfa('Z-C kızak gövdesi (baskı)','1:1'); f='Z_C_kizak_govdesi'; o=(110,20); 
o=(98,-92); s.cz(hlr(f,*ON),o,1,.45); s.t(98,130,'ÖNDEN',8,'center',w='bold'); s.dv(o,1,120,212.7,-14,-14,24); s.dh(o,1,-64,52,145,172,20); s.dv(o,1,120,180,14,52,158); s.dh(o,1,-10,10,200,200,126,'20 (M3)'); s.dv(o,1,180,200,10,10,120,'20'); s.dh(o,1,-14,14,120,120,14 if 0 else 24.5)
o=(98,262); s.cz(hlr(f,*UST),o,1,.45); s.t(98,240,'ÜSTTEN',8,'center',w='bold'); s.dh(o,1,-41,0,-58,-58,177); s.dh(o,1,0,36,-58,-42,177); s.dh(o,1,-56.5,-25.5,-42.5,-42.5,236,'31 (M3, yarık ±1,5)'); s.dv(o,1,-80,-33,-64,-64,24); s.dv(o,1,-58,-42,0,36,160)
o=(300,-74); s.cz(hlr(f,*SAG),o,1,.45); s.t(245,150,'SAĞDAN',8,'center',w='bold'); s.dv(o,1,120,127,-72,-72,220); s.dv(o,1,127,145,-72,-72,214); s.dv(o,1,145,152,-72,-72,220); s.dh(o,1,-58,-33,120,120,38,'25')
s.t(200,266,'Baskı notları',8,w='bold')
for i,q in enumerate(['PETG veya ASA, 5 duvar, %50 dolgu, 0,2 mm katman.','Sırt (MGN12 yüzü) tablaya yatırılır.','Rulman yuvaları Ø16,1 x 5: önce küçük bir deneme parçası basın,','688ZZ parmakla sıkı oturmalı.','İki rulman yuvası aynı eksende: 8 mm mil ile alıştırılır.','T8 somun: Ø10,6 delik, 4 x M3, Ø16 daire üzerinde 45°.','C motoru kayış gerginliği yarıklardan ayarlanır (±1,5 mm).']): s.t(200,259-i*5.5,q,7)
bitir(s)
# 6 LİSTE

R=json.load(open(B+'parca.json')); C={}
for q in R:
    if q['tur'] in('alt','iş parçası','kablo','fiş','kılıf') or 'Pi kamera şeridi' in q['ad']: continue
    if q['tur']=='pul': q['tur']='vida'
    g=C.setdefault((q['tur'],q['key']),[0,q['nt'],q['grup']]); g[0]+=1
EK=[('satın','Spiral kablo borusu, dış 8,5-17 mm',1,'14-15: 2,2 m; 12-13: 0,5 m; 17, 11, 8,5: 0,3 m'),('satın','Örgülü kablo kılıfı 4-6 mm',1,'~6 m, hat ve sensör kabloları'),('satın','Silikon vakum hortumu 4x6 mm',1,'~5 m'),('profil','GT2 açık kayış, 6 mm',1,'2 m: 2x500 mm (Y), 1x650 mm (X)'),('satın','Pi kamera şerit kablosu',1,'en az 650 mm, 45° katlı'),('satın','M5 rampa (diş) somun, ahşap',6,'tabla ayakları'),('satın','M3 rampa (diş) somun, ahşap',4,'alt kamera gövdesi')]
rows=[[a,b,str(v[0]),v[1]] for (a,b),v in C.items()]+[[a,b,str(n),nt] for a,b,n,nt in EK]
yan=[('V-slot 2040 L=400','ölçü şasiye göre'),]
sira={'profil':0,'metal':1,'levha':2,'satın':3,'elektronik':4,'baskı':5,'zincir':6,'vida':7}; rows.sort(key=lambda r:(sira[r[0]],r[1]))
with open(B+'dizgi_v1_parca_listesi.csv','w',encoding='utf-8-sig',newline='') as fh: w=csv.writer(fh,delimiter=';'); w.writerow(['Tür','Parça','Adet','Not']); w.writerows(rows)
n=52
for pg in range(0,len(rows),2*n):
    s=Sayfa('Parça listesi'+(' (devam)' if pg else ''),'-')
    for i,r in enumerate(rows[pg:pg+2*n]):
        x=14+(i//n)*200; y=280-(i%n)*4.85
        if i%n==0: [s.t(x+a,286-1.5,b,7,w='bold') for a,b in((0,'Tür'),(18,'Parça'),(98,'Adet'),(108,'Not'))]
        s.t(x,y-2,r[0],6.3); s.t(x+18,y-2,r[1],6.0); s.t(x+103,y-2,r[2],6.3,'right'); s.t(x+108,y-2,r[3],5.4)
    bitir(s)
# 7 KABLO LİSTESİ
KB=json.load(open(B+'kablo.json')); s=Sayfa('Kablo ve hortum listesi','-')
with open(B+'dizgi_v1_kablo_listesi.csv','w',encoding='utf-8-sig',newline='') as fh: w=csv.writer(fh,delimiter=';'); w.writerow(['Kablo','Nereden - nereye','Tip','Modeldeki boy (mm)','Kesim boyu (mm)']); w.writerows(KB)
kol=((0,'Kablo'),(52,'Nereden - nereye'),(176,'Tip'),(318,'Model (mm)'),(350,'Kesim (mm)'))
[s.t(16+a,278,b,8,w='bold') for a,b in kol]; s.ln(14,275.5,404,275.5,.4,'k')
for i,r_ in enumerate(KB): [s.t(16+a,271-i*4.6,str(v),5.7) for (a,_),v in zip(kol,r_)]
s.t(16,268-len(KB)*4.6,'Kesim boyu: modeldeki boy + %8 + uç payı, 50 mm’ye yuvarlandı. Ana karttan tek 4 telli hat (Hat 0) çıkar, ayırıcıda gantri ve kol olarak ikiye bölünür.',7)
bitir(s)
# 8 KABLOLAMA ŞEMASI
s=Sayfa('Kablolama ve zincir yolları','-'); A=s.a
def kt(x,y,w_,h_,q,c='#dfe8f5'): A.add_patch(plt.Rectangle((x,y),w_,h_,fc=c,ec='k',lw=.7)); s.t(x+w_/2,y+h_/2,q,8,'center','center',w='bold')
def yl(p,c,q='',lw=1.6,k=0,dy=1.4): A.plot([a for a,_ in p],[b for _,b in p],c=c,lw=lw,solid_joinstyle='round'); q and s.t((p[k][0]+p[k+1][0])/2,(p[k][1]+p[k+1][1])/2+dy,q,6.6,'center',c=c,bg=True)
A.add_patch(plt.Rectangle((20,52),380,62,fill=False,ls='--',ec='#888')); s.t(23,108,'TABLA (sabit)',7,c='#555'); A.add_patch(plt.Rectangle((20,130),380,48,fill=False,ls='--',ec='#888')); s.t(23,172,'KÖPRÜ (Y ile gider)',7,c='#555'); A.add_patch(plt.Rectangle((20,196),380,72,fill=False,ls='--',ec='#888')); s.t(23,262,'ARABA ve KIZAK (X, Z ile gider)',7,c='#555')
kt(180,62,56,30,'ANA KART','#fbe3cf'); kt(98,62,42,30,'Pi 4','#d8f0dc'); kt(300,62,46,30,'ADAPTÖR\n12 V','#eee'); kt(358,62,34,30,'ACİL STOP','#f8d0d0'); kt(28,62,40,30,'POMPA, VALF\nSENSÖR','#e8e0f5')
kt(60,142,40,20,'Y kartı'); kt(330,142,40,20,'Y2 kartı'); kt(60,214,40,20,'X kartı'); kt(170,214,40,20,'Z kartı'); kt(270,214,40,20,'C kartı\n(120R)'); kt(352,214,40,20,'KAMERA\nLED','#d8f0dc'); kt(320,244,52,14,'KANÜL','#e8e0f5')
kt(186,98,44,11,'HAT AYIRICI','#fff2c0'); T_='#c04a00'; yl([(208,92),(208,98)],T_,'',2.6); yl([(196,109),(196,122),(80,122),(80,142)],T_,'Hat 1 (Y zinciri)',2.6,1)
for i_ in range(6): kt(150+i_*41,273,32,12,f'A{i_+1}'+(' (120R)' if i_==5 else ''),'#fbe3cf'); i_ and yl([(150+i_*41-9,279),(150+i_*41,279)],T_,'',2.6)
s.t(128,277,'KOL',9,w='bold'); yl([(230,103),(406,103),(406,270.5),(140,270.5),(140,279),(150,279)],T_,'Kol hattı 1',2.6,0); yl([(100,150),(330,150)],T_,'Hat 2 (tepsi üstü)',2.6); yl([(350,162),(350,186),(80,186),(80,214)],T_,'Hat 3 (X zinciri)',2.6,1); yl([(100,224),(170,224)],T_,'Hat 4',2.6); yl([(210,224),(270,224)],T_,'Hat 5',2.6)
yl([(119,92),(119,118),(44,118),(44,190),(330,190),(330,206),(372,206),(372,214)],'#333','USB kamera',1.4,3); yl([(222,92),(222,126),(50,126),(50,193),(384,193),(384,214)],'#c00000','LED üst',1.1,3); yl([(34,92),(34,199),(316,199),(316,250),(320,250)],'#3b8fc4','hava hortumu',2.2,1)
yl([(140,82),(180,82)],'#333','USB',1.4); yl([(180,70),(140,70)],'#c00000','5 V',1.6); yl([(236,77),(300,77)],'#c00000','12 V',2); yl([(98,68),(68,68)],'#555') if 0 else None; yl([(200,62),(200,56),(48,56),(48,62)],'#555','pompa, valf, sensör',1.2,1); yl([(226,62),(226,57),(375,57),(375,62)],'#555','acil stop (NC)',1.2,1)
s.t(20,40,'Kalın turuncu: 4 telli hat (CANH, CANL, +12V, GND); ana karttan tek kablo çıkar. Y ve X zinciri: 10x15 mm, R28. Zincir içinden geçen: Hat, USB, LED üst, hortum.',7.2); s.t(20,34,'Limit anahtarları kendi motorunun kartındaki AUX soketine, motorlar J4 soketine bağlıdır. Alt LED ve Pi kamera şeridi tabla altından geçer.',7.2)
bitir(s)
# KOL
TK=json.load(open(B+'tork.json')); s=Sayfa('6 eksenli kol','1:4'); k=.25; o=(100,158); s.cz(hlr('tum_kol',*UST),o,.17,.16); s.t(100,270,'ÜSTTEN (park duruşu)',8,'center',w='bold')
HS=192; o=(118,18); BYk=292; o=(150-292*k,30); s.cz(hlr('kol',*SAG),(300-292*k,60),k,.22); o=(300-292*k,60); s.t(330,205,'SAĞDAN (park duruşu)',8,'center',w='bold')
s.dv(o,k,0,HS,292-60,292-50,262,f'{HS} omuz'); s.ln(o[0]+200*k,o[1],o[0]+580*k,o[1],.5,'k'); s.dh(o,k,350,563,0,190,50,'213 (arka boşluk)'); s.dv(o,k,0,522,292+60,292+60,250-8 if 0 else 252,'522 (kablolarla)')
for i,r in enumerate(TK['eksen']): pass
s.t(212,276,'Eksen',7.5,w='bold'); [s.t(212+a,276,b,7.5,w='bold') for a,b in((22,'Aktarma'),(82,'Aralık'),(122,'Hız'),(146,'Çözünürlük'))]
AR=['55..265° (tabla açısı)','-5..150°','-158..0°','±170°','±110°','±180°']; AD=['taban','omuz','dirsek','ön kol dönüşü','bilek','tutucu']
for i,r in enumerate(TK['eksen']): y=269-i*6; s.t(212,y,r['ad']+' '+AD[i],6.6); s.t(240,y,r['tip'],6.6); s.t(294,y,AR[i],6.6); s.t(334,y,f"{r['hiz']}°/s",6.6); s.t(358,y,f"{r['coz']:.4f}°".replace('.',','),6.6)
for i,q in enumerate([f"Omuz - dirsek 230 mm, dirsek - bilek 195 mm, bilek - vantuz ucu 70 mm.",f"Kol kütlesi {TK['toplam']/1000:.1f} kg, taban ekseni tabla merkezine göre X 254, Y 292.".replace('.',',',1),'Erişim: bilek ekseni omuzdan en çok 424 mm.','Kart alma ucu (30, 20, 16,6), bırakma ucu (56, 292, 13,6).']): s.t(212,226-i*5.6,q,7)
s.t(16,104,'Kart alma sırası',8,w='bold')
for i,q in enumerate(['1. Köprü Y = -95, araba X = -160, kafa yukarıda. Kol ancak bundan sonra hareket eder.','2. Kol parktan sola döner, tutucu kartın üstüne gelir.','3. Alçalır, valf 2 açılır, dört köşeden vakumla tutar.','4. 45 mm düz yukarı kalkar, geriye çekilirken yükselir (kirişin üstünden geçer).','5. Kartı sağ arkadaki çıkış tepsisine bırakır, parka döner.','6. Kol parktayken köprü yeniden serbesttir.']): s.t(16,97-i*5.8,q,7)
bitir(s)
s=Sayfa('Aktüatör A kesiti (A1)','2:1'); k=2.; o=(118-254*k,150-128*k+92)
for ad,r,F_ in json.load(open(B+'kesit_a.json')):
    for f in F_:
        ps=[];cs=[]
        for w_ in f: q=[(o[0]+a*k,o[1]+b*k) for a,b in w_]; ps+=q+[q[0]]; cs+=[Path.MOVETO]+[Path.LINETO]*(len(q)-1)+[Path.CLOSEPOLY]
        pp=PathPatch(Path(ps,cs),fc=[.35+.65*c for c in r],ec='k',lw=.45); s.a.add_patch(pp); pp.set_clip_path(plt.Rectangle((14,34),208,240,transform=s.a.transData))
E=[((254+20,124),(236,262),'Çıkış mili (baskı), 4x M4 ile bir sonraki parçaya'),((254+32,115),(236,250),'2x 6811ZZ (55x72x9) çıkış rulmanı'),((254+28,125),(236,274),'Ara halka (baskı): iç bilezikleri sıkar'),((254+47,124.4),(236,238),'6x M3x45 alyan, altta gömülü somun'),((254+22,102),(236,226),'6x çelik pim 5 mm: çıkışı döndürür'),((254+30,97),(236,214),'Üst sikloid disk, 7 mm (180° ters)'),((254+30,89),(236,202),'Alt sikloid disk, 7 mm, 20 loblu'),((254+38,92),(236,190),'21x çelik pim 4 mm, Ø76 daire'),((254+14,89),(236,178),'2x 6804ZZ (20x32x7), eksantrik üstünde'),((254+5,96),(236,166),'Eksantrik (baskı), kaçıklık 1,25 mm'),((254+44,85),(236,154),'Redüktör gövdesi (baskı)'),((254+18,60),(236,142),'NEMA17, 40 mm')]
for p,q,mm in E: s.et(o,k,p,q,mm)
s.dh(o,k,204,304,82,82,o[1]+60*k,'Ø100'); s.dv(o,k,78,128,204,204,o[0]+198*k,'50')
s.t(236,124,'İki boy',8,w='bold')
for i,q in enumerate(['Aktüatör A (A1, A2, A3): 1:20, Ø100 x 50 mm. A2 girişinde ayrıca GT2 20:80 kayış.','Aktüatör B (A4): 1:15, Ø72 x 41 mm, 16 pim 3 mm, kaçıklık 1,0 mm, 6802ZZ + 6808ZZ.','Pim - disk boşluğu 0,1 mm. Diskler: PETG veya PA, 6 duvar, %60 dolgu, 0,12-0,16 mm katman.','Pimler ve disk çevresi PTFE katkılı gresle yağlanır, 30 dk boşta alıştırılır.','Önce tek bir A redüktörü basıp yük deneyi yapın, sonra gerisini basın.']): s.t(236,117-i*5.6,q,6.6)
bitir(s)
s=Sayfa('Kol tork hesabı','-'); H=['Eksen','Aktarma','Oran','Verim','Statik (N.m)','İvme (N.m)','Gereken (N.m)','Motor payı (N.m)','Kapasite (N.m)','Pay']; X0=[16,40,100,120,140,172,202,236,274,312]
[s.t(x,274,h,7.5,w='bold') for x,h in zip(X0,H)]; s.ln(14,271,404,271,.5,'k'); v=lambda a:str(a).replace('.',',')
for i,r in enumerate(TK['eksen']): [s.t(x,263-i*8,q,7.5) for x,q in zip(X0,(r['ad'],r['tip'],f"1:{r['oran']}",v(r['verim']),v(r['statik']),v(r['dinamik']),v(r['gerek']),v(r['motor']),v(r['kapasite']),v(r['emniyet']) if r['emniyet']<20 else '>20'))]
for i,q in enumerate([f"Motor torku: 17HS4401 sınıfı 0,42 N.m (1,7 A). Kart 1,0 A ile sınırlı: {v(TK['TM'])} N.m tutma, hareketliyken bunun %75'i sayıldı.",'Kapasite = motor torku x 0,75 x oran x verim. Pay = kapasite / gereken. En kötü duruş: kol yatay ve tam açık.','Verim (sikloid 0,75) varsayımdır; prototipte ölçülmelidir.',"Kütleler modelden: PETG %60 ortalama doluluk, motor 280 g, yardımcı kart 18 g, yük 40 g.",f"Bölüm kütleleri (g): "+', '.join(f"{a.split(' ')[0]} {b}" for a,b in TK['kutle'].items()),f"A2'de en yüklü pim {v(TK['pim_kuvveti'][0])} N, disk - pim temas gerilmesi ~{v(TK['pim_gerilme'][0])} MPa (yaklaşık Hertz hesabı).",'12 V kesilince kol tutulmaz: A2 yavaşça düşebilir. Acil stop denemesini kol parktayken yapın.']): s.t(16,205-i*8,q,7.5)
bitir(s); pdf.close(); print(len(rows),Sayfa.n)
import ezdxf
for nm,d in J.items():
    D=ezdxf.new('R2010'); D.units=4; D.layers.add('KESIM',color=7); M=D.modelspace(); M.add_lwpolyline(d['kontur'],close=True,dxfattribs={'layer':'KESIM'}); [M.add_circle((x,y),c/2,dxfattribs={'layer':'KESIM'}) for x,y,c in d['delik']]; D.saveas(B+f'{nm}_{3 if nm=='zincir_tepsisi' else 6}mm_x{d["adet"]}.dxf')
