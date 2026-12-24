import pcbnew,os,re,shutil,math,sys
from design import *
from pcbnew import FromMM as mm, VECTOR2I
KF='/usr/share/kicad/footprints/'; PR='ana_taraf'; NK='ana_taraf'; LIB=PR+'/ana_taraf.pretty'
OX,OY=60,50
SRC={'R_':'Resistor_SMD','C_':'Capacitor_SMD','CP_Elec':'Capacitor_SMD','CP_Radial':'Capacitor_THT','LED_':'LED_SMD','SW_':'Button_Switch_SMD','D_':'Diode_SMD','SOT':'Package_TO_SOT_SMD','TO-252':'Package_TO_SOT_SMD','TI_SO':'Package_SO','L_':'Inductor_SMD','JST_':'Connector_JST','PinH':'Connector_PinHeader_2.54mm','Terminal':'TerminalBlock_Phoenix','Fuseh':'Fuse'}
def libs():
    os.makedirs(LIB,exist_ok=True); os.makedirs(PR+'/3d',exist_ok=True)
    for c in C.values():
        f=c['fp']; dst=f'{LIB}/{f}.kicad_mod'
        for p,l in SRC.items():
            if f.startswith(p): shutil.copy(f'{KF}{l}.pretty/{f}.kicad_mod',dst)
    for f in('ESP32-S3-MINI-1','USB_C_Modul_4P_12x15mm'): shutil.copy(f'../yk/yardimci_kart/yardimci.pretty/{f}.kicad_mod',LIB)
    for f in('ESP32-S3-MINI-1.STEP','USB_C_Modul_12x15.step'): shutil.copy(f'../yk/yardimci_kart/3d/{f}',PR+'/3d/')
    # LC TJA1050 modulu: 22 x 11.5 mm; kontrol ucu 1x4, veri yolu ucu 1x2, siralar arasi 19.05 mm (fotograftan 18.9-19.2). CAN tarafi yarik delik: +-0.7 mm tolerans
    s='(footprint "TJA1050_Modul_22x11.5mm" (version 20221018) (generator yk)\n (layer "F.Cu")\n (descr "LC Teknoloji TJA1050 CAN modulu, 22x11.5 mm, header ile 2.5 mm yukarida; CANH/CANL delikleri yarik")\n (attr through_hole)\n'
    s+=' (fp_text reference "REF**" (at -3.81 5.2) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))\n (fp_text value "TJA1050_Modul" (at -3.81 7) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))\n (fp_text user "TJA1050 MODUL" (at -3.81 9.2) (layer "F.SilkS") (effects (font (size 0.95 0.95) (thickness 0.15))))\n'
    for i,nm in enumerate(['VCC','TX','RX','GND']):
        s+=f' (pad "{i+1}" thru_hole {"rect" if i==0 else "circle"} (at {-2.54*i:.2f} 0) (size 1.7 1.7) (drill 1.0) (layers "*.Cu" "*.Mask"))\n (fp_text user "{nm}" (at {-2.54*i:.2f} 1.8) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))\n'
    for n,x,nm in((5,-2.54,'H'),(6,-5.08,'L')):
        s+=f' (pad "{n}" thru_hole oval (at {x} 19.05) (size 1.8 3.2) (drill oval 1.0 2.4) (layers "*.Cu" "*.Mask"))\n (fp_text user "CAN{nm}" (at {-1.2 if n==5 else -6.42} 16.6) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))\n'
    def box(x0,y0,x1,y1,l,w): return ''.join(f' (fp_line (start {a} {b}) (end {c} {d}) (stroke (width {w}) (type solid)) (layer "{l}"))\n' for a,b,c,d in((x0,y0,x1,y0),(x1,y0,x1,y1),(x1,y1,x0,y1),(x0,y1,x0,y0)))
    s+=box(-9.56,-1.35,1.94,20.65,'F.Fab',.1)+box(-9.56,-1.35,1.94,20.65,'F.SilkS',.12).replace('(start 1.94 20.65) (end -9.56 20.65)','(start 1.94 20.65) (end -1.3 20.65)')+' (fp_line (start -6.4 20.65) (end -9.56 20.65) (stroke (width .12) (type solid)) (layer "F.SilkS"))\n'+box(-9.66,-1.45,2.04,20.75,'F.CrtYd',.05)
    s+=' (model "${KIPRJMOD}/3d/TJA1050_Modul.step" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))\n)\n'
    open(LIB+'/TJA1050_Modul_22x11.5mm.kicad_mod','w').write(s)
    import glob
    for m in glob.glob(LIB+'/*.kicad_mod'):
        t=open(m).read(); t=re.sub(r'\$\{KICAD[67]_3DMODEL_DIR\}([^"]*)\.wrl',r'${KICAD10_3DMODEL_DIR}\1.step',t); open(m,'w').write(t)
    shutil.copy(KF+'MountingHole.pretty/MountingHole_3.2mm_M3_ISO7380.kicad_mod',LIB)
def P(x,y): return VECTOR2I(mm(OX+x),mm(OY+y))
def place(b,nets=True):
    N={}
    def net(n):
        if n not in N: N[n]=pcbnew.NETINFO_ITEM(b,n); b.Add(N[n])
        return N[n]
    for ref,c in C.items():
        fp=pcbnew.FootprintLoad(LIB,c['fp']); assert fp,c['fp']
        fp.SetFPID(pcbnew.LIB_ID(NK,c['fp'])); fp.SetReference(ref); fp.SetValue(c['val'])
        x,y,a,s=c['pos']; b.Add(fp); fp.SetPosition(P(x,y)); fp.SetOrientationDegrees(a)
        for p in fp.Pads():
            n=c['pins'].get(p.GetNumber())
            if n: p.SetNet(net(n))
    for i,(x,y) in enumerate(HOLES):
        fp=pcbnew.FootprintLoad(LIB,'MountingHole_3.2mm_M3_ISO7380'); fp.SetFPID(pcbnew.LIB_ID(NK,'MountingHole_3.2mm_M3_ISO7380')); fp.SetReference(f'H{i+1}'); b.Add(fp); fp.SetPosition(P(x,y))
    return N
def outline(b,r=1.5):
    def ln(a,c):
        s=pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(P(*a)); s.SetEnd(P(*c)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(.1)); b.Add(s)
    pts=[(r,0),(W-r,0),(W,r),(W,H-r),(W-r,H),(r,H),(0,H-r),(0,r)]   # koseler 45 derece pah
    for i in range(8): ln(pts[i],pts[(i+1)%8])
def new():
    b=pcbnew.BOARD(); b.SetCopperLayerCount(4); return b
def inpoly(p,x,y):
    c=False; j=len(p)-1
    for i in range(len(p)):
        if (p[i][1]>y)!=(p[j][1]>y) and x<(p[j][0]-p[i][0])*(y-p[i][1])/(p[j][1]-p[i][1])+p[i][0]: c=not c
        j=i
    return c
