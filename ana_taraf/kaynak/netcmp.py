import pcbnew,xml.etree.ElementTree as E,sys
from collections import defaultdict
S={}
for n in E.parse('build/net.xml').getroot().iter('net'):
    for q in n.iter('node'): S[(q.get('ref'),q.get('pin'))]=n.get('name').lstrip('/')
P={}
for f in pcbnew.LoadBoard('ana_taraf/ana_taraf.kicad_pcb').GetFootprints():
    for p in f.Pads():
        if p.GetNumber(): P[(f.GetReference(),p.GetNumber())]=p.GetNetname()
bad=0
for k in sorted(set(S)|set(P)):
    a,b=S.get(k),P.get(k)
    if a and a.startswith('unconnected-'): a=''
    if (a or '')!=(b or ''): print(k,a,b); bad+=1
print('sema dugumu',len(S),'pcb pedi',len(P),'fark',bad)
