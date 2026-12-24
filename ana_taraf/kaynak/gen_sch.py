import re,uuid,os,json,math
from design import C
PR='ana_taraf'; SL='/usr/share/kicad/symbols/'
NS=uuid.UUID('6f1f7b1e-0000-4000-8000-000000000002'); U=lambda *a:str(uuid.uuid5(NS,'|'.join(map(str,a))))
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
def modul():
    f='(effects (font (size 1.27 1.27)))'; h='(effects (font (size 1.27 1.27)) hide)'
    s=f'(symbol "TJA1050_MODUL" (in_bom yes) (on_board yes) (property "Reference" "M" (at 0 10.16 0) {f}) (property "Value" "TJA1050_MODUL" (at 0 -10.16 0) {f}) (property "Footprint" "" (at 0 0 0) {h}) (property "Datasheet" "https://protosupplies.com/product/tja1050-can-bus-transceiver-module/" (at 0 0 0) {h}) (symbol "TJA1050_MODUL_0_1" (rectangle (start -10.16 7.62) (end 10.16 -7.62) (stroke (width 0.254) (type default)) (fill (type background)))) (symbol "TJA1050_MODUL_1_1" '
    for n,nm,ty,x,y,a in((1,'VCC','power_in',-12.7,5.08,0),(2,'TX (giris)','input',-12.7,1.27,0),(3,'RX (cikis 5V)','output',-12.7,-1.27,0),(4,'GND','power_in',-12.7,-5.08,0),(5,'CANH','bidirectional',12.7,2.54,180),(6,'CANL','bidirectional',12.7,-2.54,180)):
        s+=f'(pin {ty} line (at {x} {y} {a}) (length 2.54) (name "{nm}" {f}) (number "{n}" {f})) '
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
    if n=='TJA1050_MODUL': return modul()
    if n=='TPS5450DDA': return getsym('Regulator_Switching','TPS5430DDA',n)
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
SHEETS=[('giris','Giris + Motor hatti','giris.kicad_sch','12V giris, koruma, acil stop, motor hatti'),('guc','5V ve 6V','guc.kicad_sch','Pi 4 icin 5V 5A, pompa ve valf icin 6V 2A'),('kopru','USB-CAN koprusu','kopru.kicad_sch','ESP32-S3, TJA1050 modulu, USB-C, olcum'),('cikis','Cikislar + basinc','cikis.kicad_sch','Pompa, valf, LED halkalari, XGZP6847A')]
def hdr(uid,title,paper): return f'(kicad_sch (version 20230121) (generator eeschema)\n  (uuid {uid})\n  (paper "{paper}")\n  (title_block (title "{title}") (date "2026-12-24") (rev "1.0") (company "dizgi_v1") (comment 1 "Ana taraf karti: CAN koprusu, 5V, 6V, vakum"))\n'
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
        t=f'  (symbol (lib_id "ana_taraf:{n}") (at {x:.2f} {y:.2f} {rot}) (unit 1)\n    (in_bom {"no" if c["mount"]=="YOK" else "yes"}) (on_board yes) (dnp no)\n    (uuid {uid})'+pr('Reference',ref,rx,ry)+pr('Value',c['val'],vx,vy)+pr('Footprint','ana_taraf:'+c['fp'],x,y,True)+pr('Datasheet','~',x,y,True)+pr('MPN',c['mpn'],x,y,True)+pr('LCSC',c['lcsc'],x,y,True)
        seen=set()
        for p in P:
            if p[0] in seen: continue
            seen.add(p[0]); t+=f'\n    (pin "{p[0]}" (uuid {U("pin",ref,p[0])}))'
        t+=f'\n    (instances (project "ana_taraf" (path "{s.path}" (reference "{ref}") (unit 1))))\n  )\n'; s.b.append(t)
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
        s.b.append(f'  (symbol (lib_id "power:{net}") (at {x:.2f} {y:.2f} {rot}) (unit 1)\n    (in_bom yes) (on_board yes) (dnp no)\n    (uuid {U("pw",s.key,s.pw)})\n    (property "Reference" "{ref}" (at {x:.2f} {y:.2f} 0) (effects (font (size 1.27 1.27)) hide))\n    (property "Value" "{net}" (at {vx:.2f} {vy:.2f} {0 if rot in(0,180) else 0}) {f1})\n    (property "Footprint" "" (at {x:.2f} {y:.2f} 0) (effects (font (size 1.27 1.27)) hide))\n    (property "Datasheet" "" (at {x:.2f} {y:.2f} 0) (effects (font (size 1.27 1.27)) hide))\n    (pin "1" (uuid {U("pwp",s.key,s.pw)}))\n    (instances (project "ana_taraf" (path "{s.path}" (reference "{ref}") (unit 1))))\n  )\n')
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
            d=cp(SYMS[n]); d[1]=f'"power:{n[2:]}"' if n.startswith('P:') else f'"ana_taraf:{n}"'; o+='    '+dump(d,2)+'\n'
        open(f'{PR}/{fn}','w').write(o+'  )\n'+''.join(s.b)+')\n')
G=2.54
def g(*v): return [round(a/1.27)*1.27 for a in v]
# ---- GIRIS
s=Sheet('giris','12V giris, acil stop, motor hatti')
s.txt('12V GIRIS',*g(30,36.83)); s.sym('J1',*g(60.96,48.26)); s.rows('ANA SIGORTA',['F1'],*g(127,48.26)); s.txt('TERS BAGLANTI KORUMASI',*g(180,36.83)); s.sym('Q1',*g(215.9,52.07)); s.rows('KAPI',['D2','R1'],*g(299.72,48.26)); s.rows('12V DEPO + TVS',['C1','D1'],*g(299.72,95.25)); s.rows('12V LED',['R25','DL1'],*g(215.9,95.25))
s.txt('ACIL STOP (NC): basilinca yalniz motor 12V kesilir',*g(30,111.76)); s.sym('J2',*g(60.96,125.73)); s.rows('MOTOR SIGORTASI',['F2'],*g(127,125.73)); s.rows('MOTOR HATTI DEPO + TVS',['C2','D3'],*g(215.9,142.24)); s.rows('MOTOR LED',['R26','DL2'],*g(299.72,142.24))
s.txt('GUC BAYRAKLARI',*g(30,165.1)); [s.flag(n,*g(38.1+i*20.32,180.34)) for i,n in enumerate(['V12_IN','V12_F','+12V','GND','V12_M'])]
s.note('F1 10 A: butun makine. F2 3 A: JST XH kontagi siniri, bes yardimci kartin motor akimi.\\nAcil stop Pi, ESP32, pompa ve valfi kapatmaz; durum ESTOP hattindan okunur.\\nTVS 15 V: 12 V sistem icindir, 24 V baglanmaz.',*g(28,205.74)); s.save('giris.kicad_sch')
# ---- GUC
s=Sheet('guc','5V 5A (Pi 4) ve 6V 2A (pompa, valf)')
s.txt('12V -> 5V BUCK (TPS5450, 500 kHz)',*g(30,36.83)); s.sym('U1',*g(60.96,58.42)); s.rows('GIRIS KONDANSATORLERI',['C3','C4'],*g(132.08,45.72)); s.rows('BOOT + SERBEST GECIS DIYODU',['C5','D4'],*g(132.08,83.82)); s.rows('CIKIS FILTRESI',['L1','C6','C7'],*g(213.36,45.72)); s.rows('GERI BESLEME 5.08V',['R2','R3'],*g(213.36,97.79)); s.txt('Pi 4 BESLEMESI (JST VH)',*g(276.86,36.83)); s.sym('J4',*g(314.96,48.26)); s.rows('5V LED',['R27','DL3'],*g(314.96,83.82))
s.txt('12V -> 6V BUCK (TPS54202)',*g(30,135.89)); s.sym('U2',*g(60.96,157.48)); s.rows('GIRIS KONDANSATORLERI',['C8','C9'],*g(132.08,144.78)); s.rows('BOOT + BOBIN',['C10','L2'],*g(132.08,182.88)); s.rows('CIKIS KONDANSATORLERI',['C12','C13'],*g(213.36,144.78)); s.rows('GERI BESLEME 6.01V',['R4','R5','C11'],*g(213.36,182.88)); s.rows('6V LED',['R28','DL4'],*g(314.96,144.78))
s.txt('GUC BAYRAKLARI',*g(281.94,182.88)); [s.flag(n,*g(292.1+i*20.32,198.12)) for i,n in enumerate(['+5V','+6V'])]
s.note('5V = 1.221 x (1 + 10k/3.16k) = 5.08 V.  6V = 0.596 x (1 + 100k/11k) = 6.01 V.\\nJ4: JST VH 2 pin -> USB-C fisli kablo ile Pi 4. En az AWG20, kisa kablo.',*g(28,220.98)); s.save('guc.kicad_sch')
# ---- KOPRU
s=Sheet('kopru','USB-CAN koprusu: ESP32-S3 + TJA1050 modulu','A2'); s.sym('U3',*g(127,99.06))
s.rows('ESP32 BESLEME VE RESET',['C14','C15','R6','C16','SW2'],*g(251.46,40.64)); s.rows('BOOT',['R7','SW1'],*g(251.46,116.84)); s.rows('LEDLER',['R30','DL6','R31','DL7','R29','DL5'],*g(251.46,154.94))
s.rows('12V OLCUMU (/11)',['R11','R12','C20'],*g(342.9,40.64)); s.rows('ACIL STOP / MOTOR 12V OLCUMU',['R13','R14','C21'],*g(342.9,91.44)); s.rows('BASINC: 5V -> 3.3V, FILTRE, KORUMA',['R15','R16','C22'],*g(342.9,142.24)); s.sym('D9',*g(342.9,190.5))
s.txt('CAN MODULU (LC TJA1050)',*g(408.94,36.83)); s.sym('M1',*g(454.66,53.34)); s.rows('3.3V UYARLAMA',['R8','R9','R10','C19'],*g(454.66,91.44)); s.txt('CAN ESD',*g(408.94,142.24)); s.sym('D8',*g(454.66,160.02)); s.txt('YARDIMCI KARTLARA 4 KABLO',*g(408.94,187.96)); s.sym('J3',*g(454.66,203.2))
s.txt('USB-C MODUL + ESD',*g(30,177.8)); s.sym('J5',*g(60.96,195.58)); s.sym('D7',*g(152.4,205.74)); s.rows('5V SECIMI (diyot OR)',['D5','D6'],*g(60.96,240.03)); s.txt('5V -> 3V3 LDO',*g(116,240.03)); s.sym('U4',*g(152.4,261.62)); s.rows('LDO KONDANSATORLERI',['C17','C18'],*g(251.46,261.62)); s.txt('BAYRAK',*g(320,240.03)); [s.flag(n,*g(330.2+i*20.32,254)) for i,n in enumerate(['V5L','VUSB'])]
s.note('Moduldeki 120 ohm hattin bu ucunu sonlandirir. Ikinci 120 ohm: zincirin son yardimci kartindaki JP1.\\nRXD 5V -> 3.2V bolucu (2.2k/3.9k). TXD pull-up 2.2k: ESP32 acilirken hat resesif kalir.\\nUSB 5V yalniz ESP32yi besler; Pi, sensor ve LED hattina gitmez.',*g(28,302.26)); s.save('kopru.kicad_sch')
# ---- CIKIS
s=Sheet('cikis','Cikislar ve basinc sensoru')
for i,(q,rg,rp,j,d,t) in enumerate([('Q2','R17','R18','J7','D11','POMPA (PWM)'),('Q3','R19','R20','J8','D12','VALF 6V'),('Q4','R21','R22','J9',None,'LED UST'),('Q5','R23','R24','J10',None,'LED ALT')]):
    x=50.8+i*91.44; s.rows(t,[rg,rp]+([d] if d else []),*g(x,45.72)); s.sym(q,*g(x,96.52)); s.sym(j,*g(x,129.54))
s.rows('POMPA: 6V YOLUNDA SERI DIYOT',['D10'],*g(50.8,177.8)); s.txt('POMPA GERILIM SECIMI',*g(119.38,168.91)); s.sym('JP1',*g(142.24,180.34)); s.txt('LED GERILIM SECIMI',*g(210.82,168.91)); s.sym('JP2',*g(233.68,180.34)); s.txt('BASINC SENSORU (JST XH 3)',*g(302.26,168.91)); s.sym('J6',*g(325.12,180.34)); s.rows('SENSOR BESLEME',['C23'],*g(325.12,213.36))
s.note('JP1 6V tarafi: 6 V - S2M diyot = yaklasik 5 V pompa. 12 V pompa icin jumper 12V tarafina alinir.\\nJ6: 1 +5V, 2 GND, 3 OUT (0.5-4.5 V). Valf 6 V; jumperi yoktur.',*g(28,228.6)); s.save('cikis.kicad_sch')
assert all('path' in c for c in C.values()),[r for r,c in C.items() if 'path' not in c]
# ---- KOK
o=hdr(ROOT,'dizgi_v1 Ana Taraf Karti: hiyerarsi','A4')+'  (lib_symbols)\n'
for i,(k,n,fn,ds) in enumerate(SHEETS):
    x,y=40.64+(i%2)*116.84,50.8+(i//2)*50.8
    o+=f'  (text "{ds}" (at {x} {y+33.02} 0) {f1[:-1]} (justify left bottom)) (uuid {U("rt",k)}))\n'
    o+=f'  (sheet (at {x} {y}) (size 88.9 27.94) (fields_autoplaced)\n    (stroke (width 0.1524) (type solid)) (fill (color 0 0 0 0.0000))\n    (uuid {U("sheet",k)})\n    (property "Sheetname" "{n}" (at {x} {y-.7} 0) (effects (font (size 2 2)) (justify left bottom)))\n    (property "Sheetfile" "{fn}" (at {x} {y+28.6} 0) (effects (font (size 1.27 1.27)) (justify left top)))\n    (instances (project "ana_taraf" (path "/{ROOT}" (page "{i+2}"))))\n  )\n'
o+='  (sheet_instances (path "/" (page "1")))\n)\n'; open(f'{PR}/ana_taraf.kicad_sch','w').write(o)
# ---- proje sembol kutuphanesi
open(f'{PR}/ana_taraf.kicad_sym','w').write('(kicad_symbol_lib (version 20220914) (generator kicad_symbol_editor)\n'+''.join('  '+dump(SYMS[n],1)+'\n' for n in sorted(SYMS) if not n.startswith('P:'))+')\n')
open(f'{PR}/sym-lib-table','w').write('(sym_lib_table\n  (version 7)\n  (lib (name "ana_taraf")(type "KiCad")(uri "${KIPRJMOD}/ana_taraf.kicad_sym")(options "")(descr "dizgi_v1 ana taraf karti sembolleri"))\n)\n')
json.dump({r:c['path'] for r,c in C.items()},open('build/paths.json','w'))
