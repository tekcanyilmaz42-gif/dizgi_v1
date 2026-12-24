import subprocess,math,json,sys,os,random
SEED=os.environ.get('SEED','0'); RND=random.Random(int(SEED)); TAG='' if SEED=='0' else '_'+SEED
from collections import defaultdict
import pcbnew
from board import *
# --- ic guc katmani (In2) bolgeleri: 3V3 ustte, 12V altta; koseler 45 derece
ANT=(ANTX[0],-1,ANTX[1],5.75)   # anten: hicbir katmanda bakir yok
def route_45(a,b,first='duz'):
    """TEK iz cizicisi. a->b: hizaliysa 1 segment, degilse 1 duz + 1 adet 45 derece segment (tek kose, 135)."""
    (x0,y0),(x1,y1)=a,b; dx,dy=x1-x0,y1-y0; ax,ay=abs(dx),abs(dy); e=1e-6
    if ax<e or ay<e or abs(ax-ay)<e: return [(a,b)]
    d=min(ax,ay); sx=math.copysign(1,dx); sy=math.copysign(1,dy)
    if first=='capraz': k=(x0+sx*d,y0+sy*d)
    elif ax>ay: k=(x1-sx*d,y0)
    else: k=(x0,y1-sy*d)
    return [(a,k),(k,b)]
def build():
    b=new(); place(b); outline(b); return b
def main(seed=0):
    b=build(); nets={}; nid=lambda n:nets.setdefault(n,len(nets)+1)
    L=[f'size {W:g} {H:g}']; r=1.5; o=[(r,0),(W-r,0),(W,r),(W,H-r),(W-r,H),(r,H),(0,H-r),(0,r)]
    L.append('out 8 '+' '.join(f'{x} {y}' for x,y in o))
    for z in(Z3,Z12): L.append(f'zone {len(z)} '+' '.join(f'{x} {y}' for x,y in z))
    for x,y in HOLES: L.append(f'keepc 3 {x} {y} 3.45')
    L.append('keepr 3 %g %g %g %g'%ANT)
    pads={}; PL=[]
    tomm=lambda v:v/1e6
    for f in b.GetFootprints():
        for p in f.Pads():
            if not p.GetNumber(): continue
            bb=p.GetBoundingBox(); c=p.GetPosition(); lay=(1 if p.IsOnLayer(pcbnew.F_Cu) else 0)|(2 if p.IsOnLayer(pcbnew.B_Cu) else 0)
            if not lay: continue
            circ=int(p.GetShape()==pcbnew.PAD_SHAPE_CIRCLE); smd=int(p.GetAttribute()==pcbnew.PAD_ATTRIB_SMD)
            n=nid(p.GetNetname() or f'nc_{f.GetReference()}_{p.GetNumber()}')
            rec=dict(net=p.GetNetname(),x=tomm(c.x)-OX,y=tomm(c.y)-OY,lay=lay,smd=smd,id=len(PL),ref=f.GetReference(),num=p.GetNumber())
            L.append(f"pad {n} {lay} {tomm(bb.GetLeft())-OX:.5f} {tomm(bb.GetTop())-OY:.5f} {tomm(bb.GetRight())-OX:.5f} {tomm(bb.GetBottom())-OY:.5f} {rec['x']:.5f} {rec['y']:.5f} {circ} {smd}")
            PL.append(rec); pads.setdefault((rec['ref'],rec['num']),rec)
    for n,p in POUR: L.append(f'keepn 1 {nid(n)} {len(p)} '+' '.join(f'{x} {y}' for x,y in p))
    fixS=[]; fixV=[]; manual=set()
    def pc(r,p): q=pads[(r,p)]; return (q['x'],q['y'])
    def run(net,pts,ws,first=None,lay=0):
        for k,(a,c) in enumerate(zip(pts,pts[1:])):
            for sgm in route_45(a,c,(first or {}).get(k,'duz')): fixS.append((net,lay,sgm,ws[min(k,len(ws)-1)]))
    ex,ey=C['U3']['pos'][:2]
    for i,j in((-1.65,1.65),(1.65,1.65),(0,0),(1.65,-1.65),(-1.65,-1.65)): fixV.append(('GND',ex+i,ey+j))
    def pv(ref,pin,net,off,w=1.0):   # pedin yanina guc viasi: her via kendi duz iziyle
        x,y=pc(ref,pin)
        for dx,dy,ox,oy in off: run(net,[(x+ox,y+oy),(x+dx,y+dy)],[w]); fixV.append((net,x+dx,y+dy))
    # guc GND/12V vialari: yalniz akim tasiyan pedlerde
    pv('D4','2','GND',[(-2.2,1.0,0,1.0),(-2.2,-1.0,0,-1.0),(2.2,0,0,0)])
    pv('C6','2','GND',[(-2.0,0,0,0),(2.0,0,0,0)])
    pv('C3','2','GND',[(-1.3,0,0,0)]); pv('C4','2','GND',[(-1.3,0,0,0)])
    x,y=pc('C3','1'); x2,y2=pc('C4','1'); run('+12V',[pc('U1','7'),(pc('U1','7')[0],y)],[.6]); q=pc('C10','2'); run('SW6',[q,(pc('L2','2')[0],q[1])],[.6]); run('+12V',[(x,y),(x2,y2)],[1.2])
    pv('C4','1','+12V',[(0,1.6,0,0),(-1.2,1.6,-1.2,1.6)][:1]); fixV+= [('+12V',x2-1.0,y2+1.6),('+12V',x2+1.0,y2+1.6)]; run('+12V',[(x2-1.0,y2+1.6),(x2,y2+1.6)],[.8]); run('+12V',[(x2,y2+1.6),(x2+1.0,y2+1.6)],[.8])
    for n,l,(a,c),w in fixS: L.append(f'seg {nid(n)} {l} {a[0]} {a[1]} {c[0]} {c[1]} {w}')
    for n,x,y in fixV: L.append(f'via {nid(n)} {x} {y}')
    # --- istekler
    WD={'+5V':(.6,.3,1.4),'+12V':(.5,.25,1.4),'V12_M':(.25,.2,1.),'SW6':(.6,.35,1.5),'BST6':(.3,.25,1.),'BOOT5':(.3,.25,1.),'VUSB':(.4,.3,1.),'V5L':(.5,.3,1.2),'+6V':(.6,.25,1.4),'V6_D':(1.,.6,1.6),'V_POMPA':(1.,.6,1.6),
        'PUMP_N':(1.,.5,1.6),'VALVE_N':(.6,.5,1.6),'V_LED':(.8,.5,1.6),'LEDT_N':(.8,.5,1.6),'LEDB_N':(.8,.5,1.6),'+3V3':(.3,.2,1.2),'GND':(.4,.2,1.0),'CANH':(.25,.25,0),'CANL':(.25,.25,0),'PG':(.25,.25,0)}
    PR={'SW6':0,'BST6':1,'BOOT5':0,'USB_DP':2,'USB_DN':2,'CANH':1,'CANL':1,'PUMP_N':2,'VALVE_N':2,'V_POMPA':2,'V6_D':2,'LEDT_N':2,'LEDB_N':2,'V5L':4,'+5V':5,'V_LED':4,'FB5':3,'FB6':3}
    RQ=[]
    def req(net,t,a,c=0,w=None,zone=-1,pr=0,lays=3):
        ww=w or WD.get(net,(.2,.2,0)); RQ.append(dict(net=net,t=t,a=a['id'],b=c['id'] if t==0 else 0)); L.append(f"req {nid(net)} {t} {a['id']} {RQ[-1]['b']} {ww[0]} {ww[1]} {ww[2]} {lays} {zone} {pr*(1 if SEED=='0' else RND.uniform(.75,1.35)) if pr>100 else pr}")
    def drop(k,n=1,w=None):
        p=pads[k]; z={'GND':-1,'+3V3':0,'+12V':1}[p['net']]
        for i in range(n): req(p['net'],1,p,w=w,zone=z,pr=3000+i*200+p['id']*.01)
    def link(a,c,w=None,pr=None,lays=3):
        p,q=pads[a],pads[c]; assert p['net']==q['net'],(a,c,p['net'],q['net']); d=math.hypot(p['x']-q['x'],p['y']-q['y']); req(p['net'],0,p,q,w=w,pr=(PR.get(p['net'],6)*1000+d) if pr is None else pr,lays=lays)
    # GND: yalniz akim tasiyan / ayristirma noktalari; kalan GND pedleri ust dolguya baglanir (finish.py yalitik kalanlari tamamlar)
    for k,n in {('C8','2'):1,('U2','1'):1,('C12','2'):1,('C13','2'):1,('Q2','2'):2,('Q3','2'):1,('Q4','2'):1,('Q5','2'):1,('D3','2'):2,('D7','2'):1,('U4','2'):1,('D8','3'):1,('C15','2'):1,('D1','2'):1}.items(): drop(k,n)
    for k in(('U3','63'),('U3','64')): p=pads[k]; req('GND',1,p,w=(.2,.2,0),pr=900+p['id']*.01)
    for k,n in {('C8','1'):2,('R11','1'):1,('R25','1'):1}.items(): drop(k,n)
    link(('C8','1'),('C9','1'),w=(.6,.4,1.2),pr=1000); link(('C9','1'),('U2','3'),w=(.6,.4,1.2),pr=1000)
    for k in(('C15','1'),('C18','1'),('R6','2'),('R29','1'),('R8','2'),('D9','2')): drop(k,2 if k[0]=='C18' else 1)
    link(('U3','3'),('C15','1'),w=(.4,.3,1.),pr=1200); link(('C15','1'),('C14','1'),w=(.4,.3,.8),pr=1200); link(('R7','2'),('C14','1'),pr=1200); link(('U4','5'),('C18','1'),w=(.6,.4,1.2),pr=1200)
    grp0={('C10','2'):99,('L2','2'):99}
    # guc dolgusu icindeki pedler zaten bagli: agac onlari tek dugum sayar
    grp=dict(grp0)
    for k,p in pads.items():
        for i,(n,pl) in enumerate(POUR):
            if n==p['net'] and p['lay']&1 and inpoly(pl,p['x'],p['y']): grp[k]=i
    # diger aglar: en kisa agac (pedden pede)
    by=defaultdict(list)
    for k,p in pads.items():
        if p['net'] and p['net'] not in('GND','+3V3','+12V') and p['net'] not in manual: by[p['net']].append((k,p))
    for n,ps in by.items():
        ed=sorted((math.hypot(p['x']-q['x'],p['y']-q['y']),i,j) for i,(k,p) in enumerate(ps) for j,(m,q) in enumerate(ps) if i<j); par=list(range(len(ps)))
        def f(i):
            while par[i]!=i: i=par[i]
            return i
        g0={}
        for i,(k,p) in enumerate(ps):
            if k in grp: par[f(i)]=f(g0.setdefault(grp[k],i))
        for d,i,j in ed:
            if f(i)!=f(j): par[f(i)]=f(j); link(ps[i][0],ps[j][0])
    open(f'build/in{TAG}.txt','w').write('\n'.join(L)+'\n')
    r=subprocess.run(['./router',f'build/in{TAG}.txt',f'build/out{TAG}.txt',sys.argv[1] if len(sys.argv)>1 else '900'],capture_output=True,text=True); print('\n'.join(r.stderr.splitlines()[-25:]))
    paths={};pieces=defaultdict(list);fails=[]
    for l in open(f'build/out{TAG}.txt'):
        t=l.split()
        if t[0]=='fail': fails.append(int(t[1]))
        if t[0]=='path': v=list(map(float,t[3:])); paths[int(t[1])]=[tuple(v[i:i+4]) for i in range(0,len(v),4)]
        if t[0]=='seg': pieces[int(t[1])].append((int(t[2]),*map(float,t[3:])))
    inv=[p for p in PL]
    for i in fails:
        q=RQ[i]; a=PL[q['a']]; c=PL[q['b']] if q['t']==0 else None; print('EKSIK',q['net'],a['ref'],a['num'],'->',(c['ref'],c['num']) if c else 'via')
    NI={n.GetNetname():n for n in b.GetNetInfo().NetsByName().values()}
    def seg(net,l,a,c,w):
        if math.dist(a,c)<1e-4: return
        t=pcbnew.PCB_TRACK(b); t.SetStart(P(*a)); t.SetEnd(P(*c)); t.SetWidth(mm(w)); t.SetLayer(pcbnew.F_Cu if l==0 else pcbnew.B_Cu); t.SetNet(NI[net]); b.Add(t)
    def via(net,x,y):
        v=pcbnew.PCB_VIA(b); v.SetPosition(P(x,y)); v.SetDrill(mm(.3)); v.SetWidth(mm(.5)); v.SetNet(NI[net]); b.Add(v)
    for n,l,(a,c),w in fixS: seg(n,l,a,c,w)
    for n,x,y in fixV: via(n,x,y)
    def inter(p,d,q,e):
        k=d[0]*e[1]-d[1]*e[0]; s=((q[0]-p[0])*e[1]-(q[1]-p[1])*e[0])/k; return (p[0]+s*d[0],p[1]+s*d[1])
    ncorner=0
    for i,pt in paths.items():
        q=RQ[i]; A=PL[q['a']]; B=PL[q['b']] if q['t']==0 else None
        for p in pt:
            if p[3]>0: via(q['net'],p[0],p[1])
        runs=[];cur=[pt[0]]
        for p in pt[1:]:
            cur.append(p)
            if p[3]>0: runs.append(cur);cur=[p]
        if len(cur)>1: runs.append(cur)
        for ri,run in enumerate(runs):
            l=int(run[0][2]); g=[(p[0],p[1]) for p in run]; n=len(g)-1
            D=[((g[k+1][0]-g[k][0])/math.dist(g[k],g[k+1]),(g[k+1][1]-g[k][1])/math.dist(g[k],g[k+1])) for k in range(n)]
            s=(A['x'],A['y']) if ri==0 else g[0]; e=((B['x'],B['y']) if math.dist(g[-1],(B['x'],B['y']))<.075 else g[-1]) if(ri==len(runs)-1 and B) else g[-1]
            new_=[None]*(n+1); base=[list(g[k]) for k in range(n)]
            if n==1:
                d=D[0]; 
                fixed_s=ri>0; fixed_e=not(ri==len(runs)-1 and B)
                ref=g[-1] if fixed_e else s
                pr=lambda p:(ref[0]+((p[0]-ref[0])*d[0]+(p[1]-ref[1])*d[1])*d[0],ref[1]+((p[0]-ref[0])*d[0]+(p[1]-ref[1])*d[1])*d[1])
                new_=[pr(s),pr(e)] if not fixed_e else [pr(s),g[-1]]
            else:
                base[0]=s; base[-1]=e; new_[0]=s; new_[-1]=e
                for k in range(1,n): new_[k]=inter(base[k-1],D[k-1],base[k],D[k])
            # cizim: ardisik segment ciftleri route_45 ile
            segs=[];k=0
            while k<n:
                if k+1<n:
                    f='duz' if min(abs(D[k][0]),abs(D[k][1]))<1e-6 else 'capraz'
                    out=route_45(new_[k],new_[k+2],f)
                    if len(out)==2 and math.dist(out[0][1],new_[k+1])<2e-3: segs+=out;k+=2;continue
                segs+=route_45(new_[k],new_[k+1]);k+=1
            assert len(segs)==n,(q,segs)
            ncorner+=n-1
            for k in range(n):
                a,c=segs[k]; o=g[k]; Ls=math.dist(a,c)
                pc=[x for x in pieces[i] if x[0]==l and all(abs((x[j]-o[0])*D[k][1]-(x[j+1]-o[1])*D[k][0])<1e-6 and -1e-6<=(x[j]-o[0])*D[k][0]+(x[j+1]-o[1])*D[k][1]<=math.dist(g[k],g[k+1])+1e-6 for j in(1,3))]
                pc.sort(key=lambda x:(x[1]-o[0])*D[k][0]+(x[2]-o[1])*D[k][1]); assert pc,(q,k)
                prev=a
                for j,x in enumerate(pc):
                    t=(x[3]-o[0])*D[k][0]+(x[4]-o[1])*D[k][1]; t=max(0.01,min(t,Ls-0.01)); end=c if j==len(pc)-1 else (a[0]+t*D[k][0],a[1]+t*D[k][1])
                    seg(q['net'],l,prev,end,x[5]); prev=end
    print('istek',len(RQ),'eksik',len(fails),'kose',ncorner)
    b.Save(f'build/routed{TAG}.kicad_pcb'); nv=sum(t.GetClass()=='PCB_VIA' for t in b.GetTracks()); print('SONUC',SEED,len(fails),nv,ncorner); json.dump(dict(fails=len(fails),via=nv,kose=ncorner),open(f'build/r{TAG}.json','w'))
    return b
if __name__=='__main__': main()
