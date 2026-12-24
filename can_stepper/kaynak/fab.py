import csv,os,subprocess,collections,zipfile
from design import C
O='yardimci_kart/'; os.makedirs(O+'gerber',exist_ok=True); B=O+'yardimci_kart.kicad_pcb'
L='F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts'
subprocess.run(['kicad-cli','pcb','export','gerbers',B,'-o',O+'gerber/','-l',L,'--subtract-soldermask'],check=True,capture_output=True)
subprocess.run(['kicad-cli','pcb','export','drill',B,'-o',O+'gerber/','--format','excellon','--excellon-separate-th','--excellon-units','mm'],check=True,capture_output=True)
subprocess.run(['kicad-cli','sch','export','pdf',O+'yardimci_kart.kicad_sch','-o',O+'yardimci_kart_sema.pdf'],check=True,capture_output=True)
g=collections.OrderedDict()
for r,c in C.items():
    if c['mount']=='YOK': continue
    g.setdefault((c['val'],c['fp'],c['mpn'],c['lcsc'],c['mount']),[]).append(r)
w=csv.writer(open(O+'yardimci_kart_BOM.csv','w',encoding='utf-8-sig',newline='')); w.writerow(['Comment','Designator','Footprint','LCSC Part #','Manufacturer Part','Quantity','Montaj'])
for (v,f,m,l,t),rs in g.items(): w.writerow([v,','.join(rs),f,l,m,len(rs),'SMD' if t=='SMD' else 'Elle (THT)'])
import pcbnew
b=pcbnew.LoadBoard(B); w=csv.writer(open(O+'yardimci_kart_CPL.csv','w',newline='')); w.writerow(['Designator','Val','Package','Mid X','Mid Y','Rotation','Layer'])
o=b.GetDesignSettings().GetAuxOrigin(); n=0
for f in sorted(b.GetFootprints(),key=lambda f:f.GetReference()):
    r=f.GetReference()
    if r in C and C[r]['mount']=='SMD':
        p=f.GetPosition(); w.writerow([r,C[r]['val'],C[r]['fp'],f'{(p.x-o.x)/1e6:.3f}mm',f'{(o.y-p.y)/1e6:.3f}mm',f.GetOrientationDegrees()%360,'bottom' if f.IsFlipped() else 'top']); n+=1
z=zipfile.ZipFile(O+'yardimci_kart_gerber.zip','w',zipfile.ZIP_DEFLATED)
for x in sorted(os.listdir(O+'gerber')): z.write(O+'gerber/'+x,x)
z.close(); print(len(g),'BOM satiri',sum(map(len,g.values())),'parca, CPL',n,sorted(os.listdir(O+'gerber')))
