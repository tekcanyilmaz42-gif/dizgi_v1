import re,uuid,os,json,math
from design import C
PR='yardimci_kart'; SL='/usr/share/kicad/symbols/'
NS=uuid.UUID('6f1f7b1e-0000-4000-8000-000000000001'); U=lambda *a:str(uuid.uuid5(NS,'|'.join(map(str,a))))
def parse(t):
    tok=re.findall(r'"(?:\\.|[^"\\])*"|[()]|[^\s()]+',t); st=[[]]
    for k in tok:
        if k=='(': st.append([])
        elif k==')': x=st.pop(); st[-1].append(x)
        else: st[-1].append(k)
    return st[0][0]
def dump(x,d=0):
    if not isinstance(x,list): return x
    s='('+' '.join(y if not isinstance(y,list) else '\x00' for y in x)+')'
    ks=[dump(y,d+1) for y in x if isinstance(y,list)]
    flat=s
    for k in ks: flat=flat.replace('\x00',k,1)
    if len(flat)<110 and '\n' not in flat: return flat
    out='('; first=True
    it=iter(ks)
    for y in x:
        if isinstance(y,list): out+='\n'+'  '*(d+1)+next(it)
        else: out+=('' if first else ' ')+y
        first=False
    return out+'\n'+'  '*d+')'
libc={}
def lib(n):
    if n not in libc: libc[n]=parse(open(n if '/' in n else f'{SL}{n}.kicad_sym').read())
    return libc[n]
def raw(l,name): return next(s for s in lib(l) if isinstance(s,list) and s[0]=='symbol' and s[1]==f'"{name}"')
def cp(x): return json.loads(json.dumps(x))
def getsym(l,name,new=None):
    s=cp(raw(l,name)); e=[y for y in s if isinstance(y,list) and y[0]=='extends']
    if e:
        b=cp(raw(l,e[0][1].strip('"'))); bn=b[1].strip('"'); props={y[1]:y for y in s if isinstance(y,list) and y[0]=='property'}
        b=[props.pop(y[1],y) if isinstance(y,list) and y[0]=='property' else y for y in b]
        for y in b:
            if isinstance(y,list) and y[0]=='symbol': y[1]=y[1].replace(bn,name)
        b[1]=s[1]; s=b
    new=new or name
    for y in s:
        if isinstance(y,list) and y[0]=='symbol': y[1]=y[1].replace(f'"{name}_',f'"{new}_')
        if isinstance(y,list) and y[0]=='property' and y[1]=='"Value"': y[2]=f'"{new}"'
    s[1]=f'"{new}"'; return s
def ptype(s,ch):
    for y in s:
        if isinstance(y,list) and y[0]=='symbol':
            for p in y:
                if isinstance(p,list) and p[0]=='pin':
                    n=next(q[1] for q in p if isinstance(q,list) and q[0]=='number').strip('"'); 
                    if n in ch:
                        t,nm=ch[n]; p[1]=t
                        if nm: next(q for q in p if isinstance(q,list) and q[0]=='name')[1]=f'"{nm}"'
                        p[:]=[q for q in p if not(isinstance(q,list) and q[0]=='alternate')]
    return s
def tmc():
    T={1:('OB2','output'),2:('~{EN}','input'),3:('GND','power_in'),4:('CPO','passive'),5:('CPI','passive'),6:('VCP','passive'),7:('SPREAD','input'),8:('5VOUT','power_out'),9:('MS1/AD0','input'),10:('MS2/AD1','input'),11:('DIAG','output'),12:('INDEX','output'),13:('CLK','input'),14:('PDN/UART','bidirectional'),15:('VCC_IO','power_in'),16:('STEP','input'),17:('VREF','passive'),18:('GND','passive'),19:('DIR','input'),20:('STDBY','input'),21:('OA2','output'),22:('VS','power_in'),23:('BRA','passive'),24:('OA1','output'),25:('NC','no_connect'),26:('OB1','output'),27:('BRB','passive'),28:('VS','passive'),29:('GND','passive')}
    L=[15,None,16,19,2,14,11,12,None,7,9,10,13,20,None,17,8]; Rr=[22,28,None,6,5,4,None,24,21,23,None,26,1,27,None,3,18,29]
    f='(effects (font (size 1.27 1.27)))'; y0=20.32
    s=f'(symbol "TMC2209-LA" (in_bom yes) (on_board yes) (property "Reference" "U" (at 0 24.13 0) {f}) (property "Value" "TMC2209-LA" (at 0 -27.94 0) {f}) (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide)) (property "Datasheet" "https://www.analog.com/media/en/technical-documentation/data-sheets/TMC2209_datasheet_rev1.09.pdf" (at 0 0 0) (effects (font (size 1.27 1.27)) hide)) (symbol "TMC2209-LA_0_1" (rectangle (start -12.7 22.86) (end 12.7 -25.4) (stroke (width 0.254) (type default)) (fill (type background)))) (symbol "TMC2209-LA_1_1" '
    for col,x,a in((L,-15.24,0),(Rr,15.24,180)):
        for i,p in enumerate(col):
            if p: s+=f'(pin {T[p][1]} line (at {x} {y0-2.54*i:.2f} {a}) (length 2.54) (name "{T[p][0]}" {f}) (number "{p}" {f})) '
    s+=f'(pin no_connect line (at 15.24 {y0-2.54*18:.2f} 180) (length 2.54) (name "NC" {f}) (number "25" {f}))'
    return parse(s+'))')
DROP={'exclude_from_sim','in_pos_files','duplicate_pin_numbers_are_jumpers','show_name','do_not_autoplace','embedded_fonts'}
def norm(x):
    if not isinstance(x,list): return x
    y=[norm(q) for q in x if not(isinstance(q,list) and q and q[0] in DROP)]
    if ['hide','yes'] in y or ['hide','no'] in y:
        h=['hide','yes'] in y; y=[q for q in y if not(isinstance(q,list) and q[0]=='hide')]
        if h and y[0]=='pin':
            k=next(i for i,q in enumerate(y) if isinstance(q,list) and q[0]=='length'); y.insert(k+1,'hide')
        elif h: next(q for q in y if isinstance(q,list) and q[0]=='effects').append('hide')
    if y and y[0]=='property' and y[1]=='"Description"': y[1]='"ki_description"'
    return y
def symdef(ref):
    l,n=C[ref]['sym'].split(':')
    if n=='ESP32-S3-MINI-1': return getsym('/home/claude/ref/esp/symbols/Espressif.kicad_sym',n)
    if n=='TMC2209-LA': return tmc()
    if n=='TJA1050T': return getsym('Interface_CAN_LIN','SN65HVD1050D',n)
    if n=='MT6701CT': return ptype(getsym('Sensor_Magnetic',n),{'6':('bidirectional','SDA'),'7':('input','SCL'),'8':('input','CSN')})
    return getsym(l,n)
SYMS={}; 
for r in C:
    s=norm(symdef(r)); SYMS[s[1].strip('"')]=s; C[r]['sn']=s[1].strip('"')
for n in('GND','+3V3','+5V','+12V','PWR_FLAG'): SYMS['P:'+n]=norm(getsym('power',n))
def pins(s):
    o=[]
    for y in s:
        if isinstance(y,list) and y[0]=='symbol':
            for p in y:
                if isinstance(p,list) and p[0]=='pin':
                    a=next(q for q in p if isinstance(q,list) and q[0]=='at'); o.append((next(q[1] for q in p if isinstance(q,list) and q[0]=='number').strip('"'),float(a[1]),float(a[2]),int(float(a[3])) if len(a)>3 else 0,p[1]))
    return o
ROOT=U('root'); f1='(effects (font (size 1.27 1.27)))'
SHEETS=[('guc','Guc','guc.kicad_sch','12V -> 5V -> 3V3, USB destegi, koruma'),('mcu','Islemci','mcu.kicad_sch','ESP32-S3, butonlar, LED, olcum'),('surucu','Surucu + Enkoder','surucu.kicad_sch','TMC2209, motor soketi, MT6701'),('haberlesme','CAN / USB / AUX','haberlesme.kicad_sch','TJA1050, J1/J2, USB-C modul, AUX')]
def hdr(uid,title,paper): return f'(kicad_sch (version 20230121) (generator eeschema)\n  (uuid {uid})\n  (paper "{paper}")\n  (title_block (title "{title}") (date "2026-12-24") (rev "1.1") (company "dizgi_v1") (comment 1 "Yardimci kart: CANBUS Stepper (joshr120) uyumlu"))\n'
class Sheet:
    def __init__(s,key,title,paper='A3'): s.key=key; s.uid=U('file',key); s.path=f'/{ROOT}/{U("sheet",key)}'; s.title=title; s.paper=paper; s.b=[]; s.used=set(); s.pw=0
    def sym(s,ref,x,y,rot=0,val=True):
        c=C[ref]; n=c['sn']; s.used.add(n); sd=SYMS[n]; uid=U('sym',ref); c['path']=f'/{U("sheet",s.key)}/{uid}'; P=pins(sd); small=len({p[0] for p in P})<=2
        a=math.radians(rot); T=lambda px,py:(x+px*round(math.cos(a))-py*round(math.sin(a)),y-(px*round(math.sin(a))+py*round(math.cos(a))))
        pts=[T(p[1],p[2]) for p in P]; top=min(q[1] for q in pts); bot=max(q[1] for q in pts)
        if small: rx,ry,vx,vy=x,y-3.9,x,y+3.9
        else: rx,ry,vx,vy=x,bot+10.2,x,bot+12.8
        if n=='TestPoint': rx,ry,vx,vy=x+7,y-3,x+7,y-.5
        pr=lambda k,v,px,py,h=False:f'\n    (property "{k}" "{v}" (at {px:.2f} {py:.2f} {rot if rot in(90,) else 0}) (effects (font (size 1.27 1.27)){" hide" if h else ""}))'
        t=f'  (symbol (lib_id "yardimci:{n}") (at {x:.2f} {y:.2f} {rot}) (unit 1)\n    (in_bom {"no" if c["mount"]=="YOK" else "yes"}) (on_board yes) (dnp no)\n    (uuid {uid})'+pr('Reference',ref,rx,ry)+pr('Value',c['val'],vx,vy)+pr('Footprint','yardimci:'+c['fp'],x,y,True)+pr('Datasheet','~',x,y,True)+pr('MPN',c['mpn'],x,y,True)+pr('LCSC',c['lcsc'],x,y,True)
        seen=set()
        for p in P:
            if p[0] in seen: continue
            seen.add(p[0]); t+=f'\n    (pin "{p[0]}" (uuid {U("pin",ref,p[0])}))'
        t+=f'\n    (instances (project "yardimci_kart" (path "{s.path}" (reference "{ref}") (unit 1))))\n  )\n'; s.b.append(t)
        done={}
        for (num,px,py,pa,ty),(qx,qy) in zip(P,pts):
            net=c['pins'].get(num); k=(round(qx,2),round(qy,2))
            if k in done: assert done[k]==net or (net is None),(ref,num,net,done[k]); continue
            if ty=='no_connect' and net is None and len([1 for z in pts if (round(z[0],2),round(z[1],2))==k])>1: continue
            done[k]=net; d=(pa+rot+180)%360   # disa dogru yon
            if net is None: s.b.append(f'  (no_connect (at {qx:.2f} {qy:.2f}) (uuid {U("nc",ref,num)}))\n'); continue
            s.end(net,qx,qy,d,(ref,num),lab=not small and d in(0,180))
    def end(s,net,x,y,d,k,L=2.54,lab=False):
        dx,dy={0:(1,0),90:(0,-1),180:(-1,0),270:(0,1)}[d]; ex,ey=x+dx*L,y+dy*L
        s.b.append(f'  (wire (pts (xy {x:.2f} {y:.2f}) (xy {ex:.2f} {ey:.2f})) (stroke (width 0) (type default)) (uuid {U("w",k,x,y)}))\n')
        if net in('GND','+3V3','+5V','+12V') and not lab: s.power(net,ex,ey,{('GND',270):0,('GND',0):90,('GND',90):180,('GND',180):270}.get(('GND',d)) if net=='GND' else {90:0,180:90,270:180,0:270}[d])
        else: s.b.append(f'  (global_label "{net}" (shape bidirectional) (at {ex:.2f} {ey:.2f} {d}) (fields_autoplaced) (effects (font (size 1.27 1.27)) (justify {"left" if d in(0,90) else "right"})) (uuid {U("l",k,x,y)}))\n')
    def power(s,net,x,y,rot):
        s.pw+=1; s.used.add('P:'+net); ref=f'#{"FLG" if net=="PWR_FLAG" else "PWR"}{s.key[0].upper()}{s.pw:03d}'; ref=f'#PWR{[q[0] for q in SHEETS].index(s.key)+1}{s.pw:02d}'; a=math.radians(rot); off=5.6 if net!='GND' else 5.2
        vx,vy=(x-off*math.sin(a),y-off*math.cos(a)) if net!='GND' else (x+off*math.sin(a),y+off*math.cos(a))
        s.b.append(f'  (symbol (lib_id "power:{net}") (at {x:.2f} {y:.2f} {rot}) (unit 1)\n    (in_bom yes) (on_board yes) (dnp no)\n    (uuid {U("pw",s.key,s.pw)})\n    (property "Reference" "{ref}" (at {x:.2f} {y:.2f} 0) (effects (font (size 1.27 1.27)) hide))\n    (property "Value" "{net}" (at {vx:.2f} {vy:.2f} {0 if rot in(0,180) else 0}) {f1})\n    (property "Footprint" "" (at {x:.2f} {y:.2f} 0) (effects (font (size 1.27 1.27)) hide))\n    (property "Datasheet" "" (at {x:.2f} {y:.2f} 0) (effects (font (size 1.27 1.27)) hide))\n    (pin "1" (uuid {U("pwp",s.key,s.pw)}))\n    (instances (project "yardimci_kart" (path "{s.path}" (reference "{ref}") (unit 1))))\n  )\n')
    def flag(s,net,x,y):
        s.power('PWR_FLAG',x,y,0); s.end(net,x,y,270,('flag',net))
    def txt(s,t,x,y,z=2.0): s.b.append(f'  (text "{t}" (at {x:.2f} {y:.2f} 0) (effects (font (size {z} {z}) (thickness {z*.15:.2f}) bold) (justify left bottom)) (uuid {U("t",s.key,t,x,y)}))\n')
    def note(s,t,x,y,z=1.4): s.b.append(f'  (text "{t}" (at {x:.2f} {y:.2f} 0) (effects (font (size {z} {z})) (justify left bottom)) (uuid {U("n",s.key,t,x,y)}))\n')
    def rows(s,title,refs,x,y,dy=12.7):
        s.txt(title,x-22.86,y-8.89)
        for i,r in enumerate(refs):
            n=C[r]['sn']; s.sym(r,x,y+i*dy,{'R':90,'C':90,'C_Polarized':90,'L':90,'Thermistor_NTC':90}.get(n,0))
        return y+len(refs)*dy
    def save(s,fn):
        o=hdr(s.uid,s.title,s.paper)+'  (lib_symbols\n'
        for n in sorted(s.used):
            d=cp(SYMS[n]); d[1]=f'"power:{n[2:]}"' if n.startswith('P:') else f'"yardimci:{n}"'; o+='    '+dump(d,2)+'\n'
        open(f'{PR}/{fn}','w').write(o+'  )\n'+''.join(s.b)+')\n')
G=2.54
def g(*v): return [round(a/1.27)*1.27 for a in v]
# ---- GUC
s=Sheet('guc','Guc: 12V, 5V, 3V3')
s.rows('12V HATTI KORUMASI',['D3','C1'],*g(50.8,45.72)); s.rows('BUCK GIRISI (D1 geri akisi keser)',['D1','C10','C11'],*g(50.8,95.25))
s.txt('12V -> 5V BUCK',*g(116,36.83)); s.sym('U4',*g(139.7,58.42)); s.rows('BUCK CIKISI',['L1','C12','C13','C14'],*g(203.2,45.72)); s.rows('GERI BESLEME 5.08V',['R8','R9'],*g(203.2,120.65))
s.txt('5V -> 3V3 LDO',*g(116,99.06)); s.sym('U5',*g(139.7,115.57)); s.rows('LDO KONDANSATORLERI',['C15','C16'],*g(279.4,45.72)); s.rows('USB 5V DESTEGI (motorsuz calisma)',['D2'],*g(279.4,95.25))
s.txt('GUC BAYRAKLARI',*g(256.54,125.73)); [s.flag(n,*g(261.62+i*17.78,139.7)) for i,n in enumerate(['+12V','GND','+5V','VIN_BUCK','VUSB'])]
s.note('Vout = 0.596 x (1 + 100k/13.3k) = 5.08 V  (TJA1050 siniri 4.75-5.25 V)\\nUSB takiliyken D1, 12V hattinin geriden beslenmesini; D2, USB portuna 5V gitmesini onler.\\nTVS 15 V: 12 V sistem icindir, 24 V baglanmaz.',*g(28,190.5)); s.save('guc.kicad_sch')
# ---- MCU
s=Sheet('mcu','Islemci: ESP32-S3-MINI-1'); s.sym('U1',*g(127,93.98))
s.rows('ESP32 BESLEME VE RESET',['C17','C18','R16','C19','SW3'],*g(251.46,40.64)); s.rows('BOOT',['R19','SW2'],*g(251.46,116.84)); s.rows('KART NO (ID) BUTONU',['R17','SW1','R18'],*g(251.46,154.94))
s.rows('DURUM LEDLERI',['R22','DL1','R23','DL2','R24','DL3'],*g(342.9,40.64)); s.rows('12V OLCUMU (/11)',['R5','R6','C22'],*g(342.9,129.54)); s.rows('SICAKLIK',['R7','RT1','C23'],*g(342.9,179.07))
s.note('Pinler joshr120 V0.16 yazilimiyla ayni. IO1/IO2 (MS1/MS2) bagli degil: TMC2209 adresi kartta 0 olarak sabit.\\nIO36 (SW2) yalniz pull-up; ikinci buton yok. IO38 (3V3 LED kapatma) bagli degil.',*g(28,190.5)); s.save('mcu.kicad_sch')
# ---- SURUCU
s=Sheet('surucu','Surucu: TMC2209 + MT6701'); s.txt('MOTOR SURUCU',*g(60,36.83)); s.sym('U2',*g(96.52,76.2)); s.sym('U6',*g(96.52,165.1)); s.txt('MUTLAK ENKODER (alt yuz, mil merkezi)',*g(60,137.16))
s.rows('MOTOR BESLEMESI',['C3','C4','C5'],*g(203.2,40.64)); s.rows('SARJ POMPASI / 5VOUT / VIO',['C6','C7','C8','C9'],*g(203.2,91.44)); s.rows('AKIM ALGILAMA',['R1','R2'],*g(203.2,154.94)); s.rows('UART / EN',['R3','R4'],*g(289.56,40.64)); s.rows('I2C + ENKODER',['R14','R15','C21'],*g(289.56,78.74))
s.txt('MOTOR SOKETI (JST PH 6)',*g(266.7,125.73)); s.sym('J4',*g(300,144.78))
s.note('0.1 ohm: tam olcek 1.92 A RMS. Yazilimda %52 = 1.0 A RMS.\\nMODE = CSN = 3V3: I2C modu, adres 0x06.\\nJ4: 1=A2 3=A1 4=B1 6=B2. Motor sargilari olcu aletiyle dogrulanacak.',*g(180,203.2)); s.save('surucu.kicad_sch')
# ---- HABERLESME
s=Sheet('haberlesme','Haberlesme: CAN, USB, AUX')
s.txt('CAN + 12V GIRIS / CIKIS (JST XH 4)',*g(30,36.83)); s.sym('J1',*g(60.96,52.07)); s.sym('J2',*g(60.96,82.55)); s.txt('CAN ALICI-VERICI (5V)',*g(106.68,36.83)); s.sym('U3',*g(139.7,60.96))
s.rows('3.3V UYARLAMA',['R10','R11','R12','C20'],*g(215.9,45.72)); s.rows('SONLANDIRMA (yalniz son kart)',['R13'],*g(215.9,113.03)); s.sym('JP1',*g(215.9,129.54)); s.txt('CAN ESD',*g(116,99.06)); s.sym('D4',*g(139.7,116.84))
s.txt('USB-C MODUL + ESD',*g(30,111.76)); s.sym('J5',*g(60.96,129.54)); s.sym('D5',*g(139.7,160.02))
s.txt('AUX (JST XH 3)',*g(281.94,36.83)); s.sym('J3',*g(314.96,52.07)); s.rows('AUX FILTRE',['R21','R20','C24'],*g(314.96,83.82)); s.sym('TP1',*g(314.96,129.54))
s.note('RXD 5V -> 3.2V bolucu (2.2k/3.9k). TXD pull-up 2.2k: ESP32 acilirken hat resesif kalir.\\nXH sirasi: 1 CANH, 2 CANL, 3 +12V, 4 GND. J1 ve J2 paraleldir.\\nUSB-C modul 12x15 mm, sirasi: V, D-, D+, G. CC direnci yok: USB-A - USB-C kablo.',*g(28,190.5)); s.save('haberlesme.kicad_sch')
assert all('path' in c for c in C.values()),[r for r,c in C.items() if 'path' not in c]
# ---- KOK
o=hdr(ROOT,'dizgi_v1 Yardimci Kart: hiyerarsi','A4')+'  (lib_symbols)\n'
for i,(k,n,fn,ds) in enumerate(SHEETS):
    x,y=40.64+(i%2)*116.84,50.8+(i//2)*50.8
    o+=f'  (text "{ds}" (at {x} {y+33.02} 0) {f1[:-1]} (justify left bottom)) (uuid {U("rt",k)}))\n'
    o+=f'  (sheet (at {x} {y}) (size 88.9 27.94) (fields_autoplaced)\n    (stroke (width 0.1524) (type solid)) (fill (color 0 0 0 0.0000))\n    (uuid {U("sheet",k)})\n    (property "Sheetname" "{n}" (at {x} {y-.7} 0) (effects (font (size 2 2)) (justify left bottom)))\n    (property "Sheetfile" "{fn}" (at {x} {y+28.6} 0) (effects (font (size 1.27 1.27)) (justify left top)))\n    (instances (project "yardimci_kart" (path "/{ROOT}" (page "{i+2}"))))\n  )\n'
o+='  (sheet_instances (path "/" (page "1")))\n)\n'; open(f'{PR}/yardimci_kart.kicad_sch','w').write(o)
# ---- proje sembol kutuphanesi
open(f'{PR}/yardimci.kicad_sym','w').write('(kicad_symbol_lib (version 20220914) (generator kicad_symbol_editor)\n'+''.join('  '+dump(SYMS[n],1)+'\n' for n in sorted(SYMS) if not n.startswith('P:'))+')\n')
open(f'{PR}/sym-lib-table','w').write('(sym_lib_table\n  (version 7)\n  (lib (name "yardimci")(type "KiCad")(uri "${KIPRJMOD}/yardimci.kicad_sym")(options "")(descr "dizgi_v1 yardimci kart sembolleri"))\n)\n')
json.dump({r:c['path'] for r,c in C.items()},open('build/paths.json','w'))
