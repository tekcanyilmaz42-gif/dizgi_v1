import pcbnew,os,re,shutil,math,sys
from design import *
from pcbnew import FromMM as mm, VECTOR2I
KF='/usr/share/kicad/footprints/'; PR='yardimci_kart'; LIB=PR+'/yardimci.pretty'
OX,OY=100,60
SRC={'R_':'Resistor_SMD','C_':'Capacitor_SMD','CP_':'Capacitor_SMD','LED_':'LED_SMD','SW_':'Button_Switch_SMD','D_':'Diode_SMD','SOT':'Package_TO_SOT_SMD','SOIC':'Package_SO','L_':'Inductor_SMD','JST_':'Connector_JST','PinH':'Connector_PinHeader_2.54mm','Test':'TestPoint'}
def libs():
    os.makedirs(LIB,exist_ok=True); os.makedirs(PR+'/3d',exist_ok=True)
    for c in C.values():
        f=c['fp']; dst=f'{LIB}/{f}.kicad_mod'
        for p,l in SRC.items():
            if f.startswith(p): shutil.copy(f'{KF}{l}.pretty/{f}.kicad_mod',dst)
    p=f'{LIB}/JST_XH_B3B-XH-A_1x03_P2.50mm_Vertical.kicad_mod'; t=open(p).read()   # courtyard payi 0.5 -> 0.25 mm
    t='\n'.join(re.sub(r'-2\.95\b','-2.7',l).replace(' -2.85)',' -2.6)').replace(' 3.9)',' 3.65)').replace('7.95 ','7.7 ') if 'CrtYd' in l else l for l in t.split('\n')); open(p,'w').write(t)
    e='/home/claude/ref/esp/'
    t=open(e+'footprints/Espressif.pretty/ESP32-S3-MINI-1.kicad_mod').read()
    t=re.sub(r'\$\{KICAD8_3RD_PARTY\}/3dmodels/com_github_espressif_kicad-libraries/espressif.3dshapes','${KIPRJMOD}/3d',t)
    out='';k=0
    for m in re.finditer(r'\n\s*\(fp_line',t):      # kart kenarina denk gelen ipek cizgileri cikar
        i=t.index('(',m.start());d=0;q=i
        while True:
            d+=(t[q]=='(')-(t[q]==')');q+=1
            if d==0: break
        s=t[i:q]; ys=[float(v) for v in re.findall(r'\((?:start|end) \S+ ([-\d.]+)\)',s)]
        if 'F.SilkS' in s and min(ys)<-12.5: out+=t[k:m.start()];k=q
    t=out+t[k:]
    open(LIB+'/ESP32-S3-MINI-1.kicad_mod','w').write(t)
    shutil.copy(e+'3dmodels/espressif.3dshapes/ESP32-S3-MINI-1.STEP',PR+'/3d/')
    # TMC2209: termal ped 3.7 mm, viasiz surum (vialar kart tarafinda)
    t=open(KF+'Package_DFN_QFN.pretty/QFN-28-1EP_5x5mm_P0.5mm_EP3.75x3.75mm.kicad_mod').read()
    n='QFN-28-1EP_5x5mm_P0.5mm_EP3.7x3.7mm_TMC2209'
    t=t.replace('QFN-28-1EP_5x5mm_P0.5mm_EP3.75x3.75mm.wrl','QFN-28-1EP_5x5mm_P0.5mm_EP3.35x3.35mm.wrl').replace('QFN-28-1EP_5x5mm_P0.5mm_EP3.75x3.75mm"',n+'"',1).replace('(size 3.75 3.75)','(size 3.7 3.7)')
    open(f'{LIB}/{n}.kicad_mod','w').write(t)
    # USB-C modul: PCB 12 x 13.8 x 1.0 mm, soketle boy 15 mm; delik 1.0 mm; delik-arka kenar 1.5 mm (varsayim)
    s='(footprint "USB_C_Modul_4P_12x15mm" (version 20221018) (generator yk)\n (layer "F.Cu")\n (descr "USB Type-C 4 pin baglanti karti, V D- D+ G, yatay, kart icinde, header ile 2.5 mm yukarida")\n (attr through_hole)\n'
    s+=' (fp_text reference "REF**" (at 3.81 4.6) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))\n (fp_text value "USB_C_Modul" (at 3.81 6) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))\n (fp_text user "USB-C MODUL" (at 3.81 9) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))\n'
    for i,(nm) in enumerate(['V','D-','D+','G']):
        s+=f' (pad "{i+1}" thru_hole {"rect" if i==0 else "circle"} (at {2.54*i:.2f} 0) (size 1.7 1.7) (drill 1.0) (layers "*.Cu" "*.Mask"))\n'
        s+=f' (fp_text user "{nm}" (at {2.54*i:.2f} 1.75) (layer "F.SilkS") (effects (font (size 0.9 0.9) (thickness 0.14))))\n'
    def box(x0,y0,x1,y1,l,w): return ''.join(f' (fp_line (start {a} {b}) (end {c} {d}) (stroke (width {w}) (type solid)) (layer "{l}"))\n' for a,b,c,d in((x0,y0,x1,y0),(x1,y0,x1,y1),(x1,y1,x0,y1),(x0,y1,x0,y0)))
    s+=box(-2.19,-1.5,9.81,12.3,'F.Fab',0.1)+box(-0.66,6.15,8.28,13.5,'F.Fab',0.1)+box(-2.3,-1.9,9.92,13.8,'F.CrtYd',0.05)+box(-2.19,-1.5,9.81,12.3,'F.SilkS',0.12)
    s+=box(-0.66,12.3,8.28,13.5,'F.SilkS',0.12)
    s+=' (model "${KIPRJMOD}/3d/USB_C_Modul_12x15.step" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))\n)\n'
    open(LIB+'/USB_C_Modul_4P_12x15mm.kicad_mod','w').write(s)
    p=f'{LIB}/JST_PH_B6B-PH-K_1x06_P2.00mm_Vertical.kicad_mod'; t=open(p).read()
    t='\n'.join(re.sub(r'(-2\.45|12\.45|-2\.2|3\.3)\b',lambda m:{'-2.45':'-2.2','12.45':'12.2','-2.2':'-1.95','3.3':'3.05'}[m[1]],l) if 'CrtYd' in l else l for l in t.split('\n')); open(p,'w').write(t)
    import glob
    for m in glob.glob(LIB+'/*.kicad_mod'):
        t=open(m).read(); t=re.sub(r'\$\{KICAD[67]_3DMODEL_DIR\}([^"]*)\.wrl',r'${KICAD10_3DMODEL_DIR}\1.step',t); open(m,'w').write(t)
    shutil.copy(KF+'MountingHole.pretty/MountingHole_3.2mm_M3_ISO7380.kicad_mod',LIB)
    shutil.copy(KF+'Fiducial.pretty/Fiducial_1mm_Mask2mm.kicad_mod',LIB)
def P(x,y): return VECTOR2I(mm(OX+x),mm(OY+y))
def place(b,nets=True):
    N={}
    def net(n):
        if n not in N: N[n]=pcbnew.NETINFO_ITEM(b,n); b.Add(N[n])
        return N[n]
    for ref,c in C.items():
        fp=pcbnew.FootprintLoad(LIB,c['fp']); assert fp,c['fp']
        fp.SetFPID(pcbnew.LIB_ID('yardimci',c['fp'])); fp.SetReference(ref); fp.SetValue(c['val'])
        x,y,a,s=c['pos']; b.Add(fp); fp.SetPosition(P(x,y))
        if s=='B': fp.Flip(P(x,y),False)
        fp.SetOrientationDegrees(a)
        for p in fp.Pads():
            n=c['pins'].get(p.GetNumber())
            if n: p.SetNet(net(n))
    for i,(x,y) in enumerate(HOLES):
        fp=pcbnew.FootprintLoad(LIB,'MountingHole_3.2mm_M3_ISO7380'); fp.SetFPID(pcbnew.LIB_ID('yardimci','MountingHole_3.2mm_M3_ISO7380')); fp.SetReference(f'H{i+1}'); b.Add(fp); fp.SetPosition(P(x,y))
    return N
def outline(b,r=1.5):
    def ln(a,c):
        s=pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(P(*a)); s.SetEnd(P(*c)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(.1)); b.Add(s)
    pts=[(r,0),(W-r,0),(W,r),(W,H-r),(W-r,H),(r,H),(0,H-r),(0,r)]   # koseler 45 derece pah
    for i in range(8): ln(pts[i],pts[(i+1)%8])
def new():
    b=pcbnew.BOARD(); b.SetCopperLayerCount(4); return b
