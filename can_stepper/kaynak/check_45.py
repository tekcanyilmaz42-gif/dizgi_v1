#!/usr/bin/env python3
"""check_45: .kicad_pcb icindeki izleri denetler. Kullanim: python check_45.py kart.kicad_pcb   (KiCad gerektirmez)
Reddedilenler: (1) 0/45/90/135 disi aci, (2) 135 olmayan kose, (3) merdiven (1.0 mm altinda art arda iki kisa segment),
(4) yay, (5) ped/via disinda acik uc veya T birlesimi, (6) ayni ped/via'dan 90 dereceden dar aciyla cikan iki iz."""
import re,sys,math
from collections import defaultdict
t=open(sys.argv[1],encoding='utf-8').read()
def num(s,k): m=re.search(r'\(%s ([-\d.]+) ([-\d.]+)'%k,s); return float(m[1]),float(m[2])
def blocks(name):
    for m in re.finditer(r'\n\s*\(%s\b'%name,t):
        i=t.index('(',m.start()); d=0; k=i; q=False
        while True:
            c=t[k]
            if c=='"' and t[k-1]!='\\': q=not q
            if not q: d+=(c=='(')-(c==')')
            k+=1
            if d==0: break
        yield t[i:k]
seg=[]
for s in blocks('segment'): seg.append((num(s,'start'),num(s,'end'),re.search(r'\(layer "([^"]+)"',s)[1],re.search(r'\(net "?([^)"]+)',s)[1],float(re.search(r'\(width ([\d.]+)',s)[1])))
arcs=len(re.findall(r'\n\s*\(arc\b',t)); vias=[num(s,'at') for s in blocks('via')]; pads=[]
for f in blocks('footprint'):
    m=re.search(r'\n\s*\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)',f); fx,fy,fr=float(m[1]),float(m[2]),float(m[3] or 0); a=math.radians(fr)
    for p in re.finditer(r'\(pad "[^"]*" \S+ \S+\s*\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)\s*\(size ([-\d.]+) ([-\d.]+)\)',f):
        x,y=float(p[1]),float(p[2]); pads.append((fx+x*math.cos(a)+y*math.sin(a),fy-x*math.sin(a)+y*math.cos(a),math.radians(float(p[3] or 0)),float(p[4])/2,float(p[5])/2))
def node(P):
    for k,v in enumerate(vias):
        if math.dist(P,v)<.05: return ('v',k)
    for k,(x,y,r,w,h) in enumerate(pads):
        dx,dy=P[0]-x,P[1]-y; u=dx*math.cos(r)-dy*math.sin(r); v=dx*math.sin(r)+dy*math.cos(r)
        if abs(u)<=w+.01 and abs(v)<=h+.01: return ('p',k)
err=[('YAY',arcs)] if arcs else []; ends=defaultdict(list); nd=defaultdict(list)
for i,(a,b,l,n,w) in enumerate(seg):
    d=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))%45
    L=math.dist(a,b)
    if min(d,45-d)>max(.05,math.degrees(2e-6/L)): err.append(('ACI %.3f'%d,a,b,l,n))
    for p,q in((a,b),(b,a)): ends[(round(p[0],3),round(p[1],3),l)].append((i,p,q))
def ang(x,y,q,q2): return math.degrees(abs(math.atan2((q[0]-x)*(q2[1]-y)-(q[1]-y)*(q2[0]-x),(q[0]-x)*(q2[0]-x)+(q[1]-y)*(q2[1]-y))))
corner=0; adj=defaultdict(list)
for (x,y,l),v in ends.items():
    k=node((x,y))
    if len(v)==2 and abs(ang(x,y,v[0][2],v[1][2])-180)<.2: continue
    if k:
        merkez = k[0]=='v' or math.dist((x,y),pads[k[1]][:2])<.08
        if merkez or len(v)!=2: nd[((x,y),l)]+=[(i,p,q) for i,p,q in v]; continue
    if len(v)==1: err.append(('ACIK UC/T',(x,y),l,seg[v[0][0]][3])); continue
    if len(v)>2: err.append(('T BIRLESIM',(x,y),l,seg[v[0][0]][3])); continue
    (i,p,q),(j,p2,q2)=v; A=ang(x,y,q,q2); corner+=1; adj[i].append(j); adj[j].append(i)
    if abs(A-135)>.2: err.append(('KOSE %.1f'%A,(x,y),l,seg[i][3]))
for (k,l),v in nd.items():
    for a in range(len(v)):
        for b in range(a):
            (i,p,q),(j,p2,q2)=v[a],v[b]
            if i==j: continue
            u=(q[0]-p[0],q[1]-p[1]); w=(q2[0]-p2[0],q2[1]-p2[1]); A=math.degrees(abs(math.atan2(u[0]*w[1]-u[1]*w[0],u[0]*w[0]+u[1]*w[1])))
            if A<89.8: err.append(('DAR ACI %.0f'%A,p,l,seg[i][3]))
Ln=lambda i:math.dist(seg[i][0],seg[i][1]); kisa={i for i in adj if len(adj[i])==2 and Ln(i)<1.0}
for i in kisa:
    if any(j in kisa for j in adj[i]): err.append(('MERDIVEN',seg[i][0],seg[i][2],seg[i][3]))
for e in err: print(*e)
print(f'{len(seg)} segment, {arcs} yay, {len(vias)} via, {corner} kose, ihlal: {len(err)}'); sys.exit(bool(err))
