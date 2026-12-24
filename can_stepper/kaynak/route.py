import subprocess,math,json,sys,os,random
SEED=os.environ.get('SEED','0'); RND=random.Random(int(SEED)); TAG='' if SEED=='0' else '_'+SEED
from collections import defaultdict
import pcbnew
from board import *
# --- ic guc katmani (In2) bolgeleri: 3V3 ustte, 12V altta; koseler 45 derece
Z3=[(0.8,6.4),(49.2,6.4),(49.2,20.6),(43.4,20.6),(39.4,24.6),(38.0,26.0),(16.6,26.0),(11.6,21.0),(0.8,21.0)]
Z12=[(0.8,21.6),(11.35,21.6),(16.35,26.6),(38.25,26.6),(43.65,21.2),(49.2,21.2),(49.2,48.2),(48.2,49.2),(1.8,49.2),(0.8,48.2)]
ANT=(16.6,-1,33.4,5.75)   # anten: hicbir katmanda bakir yok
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
    L=['size 50 50']; r=1.5; o=[(r,0),(W-r,0),(W,r),(W,H-r),(W-r,H),(r,H),(0,H-r),(0,r)]
    L.append('out 8 '+' '.join(f'{x} {y}' for x,y in o))
    for z in(Z3,Z12): L.append(f'zone {len(z)} '+' '.join(f'{x} {y}' for x,y in z))
    for x,y in HOLES: L.append(f'keepc 3 {x} {y} 3.25')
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
    # --- elle konan izler/vialar: TMC termal ped + GND pinleri, ESP termal ped
    fixS=[]; fixV=[]
    tx,ty=C['U2']['pos'][:2]
    for i in(-1.2,0,1.2):
        for j in(-1.2,0,1.2): fixV.append(('GND',tx+i,ty+j))
    for p in('3','7','9','10','13','18','20'):
        q=pads[('U2',p)]
        if abs(q['y']-ty)>2: e=(q['x'],ty+math.copysign(1.5,q['y']-ty))
        else: e=(tx+math.copysign(1.5,q['x']-tx),q['y'])
        fixS+= [('GND',0,s,0.2) for s in route_45((q['x'],q['y']),e)]
    for i,j in((-1.65,1.65),(1.65,1.65),(0,0),(1.65,-1.65),(-1.65,-1.65)): fixV.append(('GND',25+i,12.8+j))
    # motor guc cikisi: elle secilmis noktalar, yine route_45 ile cizilir
    manual=set()
    def pc(r,p): q=pads[(r,p)]; return (q['x'],q['y'])
    def run(net,pts,ws,first=None,lay=0):
        k=0
        for a,c in zip(pts,pts[1:]):
            for sgm in route_45(a,c,(first or {}).get(k,'duz')): fixS.append((net,lay,sgm,ws[k]))
            k+=1
    for net,pin,jp in(('OA1','24','3'),('OB1','26','4')):
        a=pc('U2',pin); j=pc('J4',jp); run(net,[a,(a[0],39.65),j],[.3,.8])
    for net,pin,jp,s in(('OA2','21','1',-1),('OB2','1','6',1)):
        a=pc('U2',pin); j=pc('J4',jp); y=a[1]; xh=tx+s*3.5; xv=tx+s*4.6; run(net,[a,(xh,y),(xh+s*.4,y+.4),(xv,y+1.1),(xv,j[1]-abs(j[0]-xv)),j],[.3,.3,.8,.8,.8])
    for net,pin,r in(('BRA','23','R1'),('BRB','27','R2')): run(net,[pc('U2',pin),pc(r,'1')],[.3])
    for pin,c,s in(('22','C4',-1),('28','C5',1)):
        v=pc(c,'1'); g=pc(c,'2'); run('+12V',[pc('U2',pin),v],[.25]); run('+12V',[v,(v[0],38.5),(v[0]+s*.775,38.5)],[.5,.5]); fixV+=[('+12V',v[0],38.5),('+12V',v[0]+s*.775,38.5)]
        run('GND',[g,(g[0],38.5)],[.4]); fixV.append(('GND',g[0],38.5))
    for r,s in(('R1',1),('R2',-1)):
        g=pc(r,'2'); run('GND',[g,(g[0],44.6),(g[0]+s*.8,44.6)],[.6,.5]); fixV+=[('GND',g[0],44.6),('GND',g[0]+s*.8,44.6)]
    run('CPO',[pc('U2','4'),pc('C6','2')],[.25]); run('CPI',[pc('U2','5'),pc('C6','1')],[.25])
    a=pc('U2','6'); g=pc('C7','1'); xx=tx+2.9; run('VCP',[a,(xx,a[1]),(xx+a[1]-g[1],g[1]),g],[.25]*3)
    a,c=pc('U5','1'),pc('U5','3'); run('+5V',[a,(a[0]-.61,a[1]),(a[0]-1.01,a[1]+.4),(c[0]-1.01,c[1]-.4),(c[0]-.61,c[1]),c],[.25]*5)
    # CAN cifti: alt katman, viasiz, paralel (aralik 0.45 mm)
    h1,h2,l1,l2=pc('J1','1'),pc('J2','1'),pc('J1','2'),pc('J2','2'); yl=h1[1]+.45; d=l1[1]-yl
    run('CANH',[h1,h2],[.25],lay=1); run('CANL',[l1,(l1[0]+d,yl),(l2[0]-d,yl),l2],[.25]*3,lay=1)
    manual={'CANH','CANL','CPO','CPI','VCP','OA1','OB1','OA2','OB2','BRA','BRB'}
    for n,l,(a,c),w in fixS: L.append(f'seg {nid(n)} {l} {a[0]} {a[1]} {c[0]} {c[1]} {w}')
    for n,x,y in fixV: L.append(f'via {nid(n)} {x} {y}')
    # --- istekler
    WD={'+5V':(.5,.25,1.4),'VIN_BUCK':(.5,.3,1.2),'SW':(.6,.35,1.5),'VUSB':(.4,.3,1.),'OA1':(.8,.3,1.9),'OA2':(.8,.3,1.9),'OB1':(.8,.3,1.9),'OB2':(.8,.3,1.9),
        'BRA':(.6,.3,1.9),'BRB':(.6,.3,1.9),'CANH':(.25,.25,0),'CANL':(.25,.25,0),'+3V3':(.3,.2,1.2),'+12V':(.5,.25,1.4),'GND':(.4,.2,1.0),'BST':(.3,.25,1.),'VCP':(.25,.2,1.),'5VOUT':(.3,.2,1.2),'CPO':(.25,.2,1.),'CPI':(.25,.2,1.)}
    PR={'OA1':0,'OB1':0,'OA2':1,'OB2':1,'BRA':0,'BRB':0,'SW':2,'BST':2,'VIN_BUCK':2,'CPO':1,'CPI':1,'VCP':1,'5VOUT':2,'USB_DP':3,'USB_DN':3,'+5V':5,'CANH':4,'CANL':4}
    RQ=[]
    def req(net,t,a,c=0,w=None,zone=-1,pr=0,lays=3):
        ww=w or WD.get(net,(.2,.2,0)); RQ.append(dict(net=net,t=t,a=a['id'],b=c['id'] if t==0 else 0)); L.append(f"req {nid(net)} {t} {a['id']} {RQ[-1]['b']} {ww[0]} {ww[1]} {ww[2]} {lays} {zone} {pr*(1 if SEED=='0' else RND.uniform(.75,1.35)) if pr>100 else pr}")
    def drop(k,n=1,w=None):
        p=pads[k]; z={'GND':-1,'+3V3':0,'+12V':1}[p['net']]
        for i in range(n): req(p['net'],1,p,w=w,zone=z,pr=3000+i*200+p['id']*.01)
    def link(a,c,w=None,pr=None,lays=3):
        p,q=pads[a],pads[c]; assert p['net']==q['net'],(a,c,p['net'],q['net']); d=math.hypot(p['x']-q['x'],p['y']-q['y']); req(p['net'],0,p,q,w=w,pr=(PR.get(p['net'],6)*1000+d) if pr is None else pr,lays=lays)
    # GND: yalniz akim tasiyan / ayristirma noktalari; kalan GND pedleri ust dolguya baglanir (finish.py yalitik kalanlari tamamlar)
    for k,n in {('C1','2'):2,('C3','2'):1,('D3','2'):2,('C10','2'):1,('C11','2'):1,('U4','1'):1,('C13','2'):1,('U3','2'):1,('U5','2'):1,('D4','3'):1,('C18','2'):1,('C8','2'):1}.items(): drop(k,n)
    for k in(('D5','2'),('U1','63'),('U1','64')): p=pads[k]; req('GND',1,p,w=(.2,.2,0),pr=900+p['id']*.01)
    for k,n in {('C1','1'):2,('C3','1'):1,('D3','1'):2,('C7','2'):1,('D1','2'):1}.items(): drop(k,n)
    for k in(('C18','1'),('C16','1'),('R4','2'),('R7','1'),('R24','1'),('R15','2'),('R17','2'),('R10','2'),('R16','2'),('U6','1'),('U6','8')): drop(k,2 if k[0]=='C16' else 1)
    link(('U2','15'),('C9','1'),pr=1500); link(('C9','1'),('R15','2')); link(('R14','2'),('R15','2'),pr=1300); link(('R18','2'),('R17','2'),pr=1300); link(('C21','1'),('U6','1'),pr=1300)
    drop(('J3','1')); link(('R21','1'),('R15','2'))
    link(('U1','3'),('C18','1'),w=(.4,.3,1.),pr=1200); link(('C18','1'),('C17','1'),w=(.4,.3,.8),pr=1200); link(('R19','2'),('C17','1'),pr=1200); link(('U5','5'),('C16','1'),w=(.6,.4,1.2),pr=1200); link(('U6','1'),('U6','2'),pr=1200)
    link(('R5','1'),('D3','1'),w=(.2,.2,0))
    link(('U3','7'),('J2','1')); link(('U3','6'),('J2','2')); link(('D4','1'),('J2','1')); link(('D4','2'),('J2','2')); link(('JP1','1'),('D4','1')); link(('R13','2'),('D4','2'))
    # diger aglar: en kisa agac (pedden pede)
    by=defaultdict(list)
    for k,p in pads.items():
        if p['net'] and k!=('U5','3') and p['net'] not in('GND','+3V3','+12V') and p['net'] not in manual: by[p['net']].append((k,p))
    for n,ps in by.items():
        ed=sorted((math.hypot(p['x']-q['x'],p['y']-q['y']),i,j) for i,(k,p) in enumerate(ps) for j,(m,q) in enumerate(ps) if i<j); par=list(range(len(ps)))
        def f(i):
            while par[i]!=i: i=par[i]
            return i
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
