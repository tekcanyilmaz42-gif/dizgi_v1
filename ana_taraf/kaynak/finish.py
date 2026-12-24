import sys,json,math,os,shutil
import pcbnew
from board import *
import route
def zone(b,net,layers,pts,pri=0,name='',clr=.2,solid=False):
    z=pcbnew.ZONE(b); z.SetLayerSet(layers) if isinstance(layers,pcbnew.LSET) else z.SetLayer(layers)
    o=z.Outline(); o.NewOutline(); [o.Append(P(*q)) for q in pts]
    z.SetNet(b.FindNet(net)); z.SetAssignedPriority(pri); z.SetZoneName(name); z.SetLocalClearance(mm(clr)); z.SetMinThickness(mm(.2))
    z.SetThermalReliefGap(mm(.25)); z.SetThermalReliefSpokeWidth(mm(solid if solid not in(True,False) else .6 if solid else .35)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); b.Add(z); return z
def text(b,s,x,y,size=.8,layer=pcbnew.F_SilkS,ang=0,th=None):
    t=pcbnew.PCB_TEXT(b); t.SetText(s); t.SetPosition(P(x,y)); t.SetLayer(layer); t.SetTextSize(pcbnew.VECTOR2I(mm(size),mm(size))); t.SetTextThickness(mm(th or max(.12,size*.15))); t.SetTextAngleDegrees(ang)
    if layer==pcbnew.B_SilkS: t.SetMirrored(True)
    b.Add(t); return t
def bbox(o): r=o.GetBoundingBox(); return (r.GetLeft()/1e6-OX,r.GetTop()/1e6-OY,r.GetRight()/1e6-OX,r.GetBottom()/1e6-OY)
def hit(a,c,m=0.): return a[0]<c[2]+m and c[0]<a[2]+m and a[1]<c[3]+m and c[1]<a[3]+m
def main():
    b=pcbnew.LoadBoard(os.environ.get('ROUTED','build/routed.kicad_pcb'))
    if False: sys.exit('eksik yol var')
    for g in list(b.GetDrawings()):
        if g.GetLayer()==pcbnew.Edge_Cuts: b.Delete(g)
    outline(b,1.1)
    e=.4; c=1.5+.2; full=[(c,e),(W-c,e),(W-e,c),(W-e,H-c),(W-c,H-e),(c,H-e),(e,H-c),(e,c)]
    zone(b,'GND',pcbnew.F_Cu,full,0,'GND_UST'); zone(b,'GND',pcbnew.In1_Cu,full,0,'GND_IC',solid=True); zone(b,'GND',pcbnew.B_Cu,full,0,'GND_ALT',solid=True)
    zone(b,'+3V3',pcbnew.In2_Cu,Z3,1,'3V3_IC'); zone(b,'+12V',pcbnew.In2_Cu,Z12,1,'12V_IC',solid=True)
    for i,(n,p) in enumerate(POUR): zone(b,n,pcbnew.F_Cu,p,10+i,f'GUC_{n}',clr=.25,solid=1.6)
    k=pcbnew.ZONE(b); k.SetIsRuleArea(True); k.SetDoNotAllowCopperPour(True); k.SetDoNotAllowTracks(True); k.SetDoNotAllowVias(True); k.SetDoNotAllowPads(False); k.SetDoNotAllowFootprints(False); k.SetZoneName('ANTEN')
    ls=pcbnew.LSET(); [ls.addLayer(l) for l in(pcbnew.F_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu,pcbnew.B_Cu)]; k.SetLayerSet(ls)
    o=k.Outline(); o.NewOutline(); [o.Append(P(*q)) for q in((ANTX[0],0),(ANTX[1],0),(ANTX[1],5.3),(ANTX[0],5.3))]; b.Add(k)
    b.GetLayerID; b.SetLayerName(pcbnew.In1_Cu,'In1.GND'); b.SetLayerName(pcbnew.In2_Cu,'In2.PWR')
    for f in b.GetFootprints():
        for p in f.Pads():
            if (f.GetReference(),p.GetNumber()) in(('U1','9'),('U3','61'),('D4','1'),('L1','1'),('L1','2'),('C6','1'),('L2','1'),('Q1','2'),('Q1','3'),('D4','2')): p.SetZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    paths=json.load(open('build/paths.json'))
    for fp in b.GetFootprints():
        r=fp.GetReference()
        if r in paths: fp.SetPath(pcbnew.KIID_PATH(paths[r]))
        else: fp.SetAttributes(pcbnew.FP_BOARD_ONLY|pcbnew.FP_EXCLUDE_FROM_POS_FILES|pcbnew.FP_EXCLUDE_FROM_BOM)
    # GND dikis vialari
    ob=[]
    for f in b.GetFootprints():
        for p in f.Pads(): ob.append((bbox(p),.22))
    segs=[(t.GetStart().x/1e6-OX,t.GetStart().y/1e6-OY,t.GetEnd().x/1e6-OX,t.GetEnd().y/1e6-OY,t.GetWidth()/2e6) for t in b.GetTracks() if t.GetClass()=='PCB_TRACK']
    vs=[(t.GetPosition().x/1e6-OX,t.GetPosition().y/1e6-OY) for t in b.GetTracks() if t.GetClass()=='PCB_VIA']
    def sd(px,py,s):
        x0,y0,x1,y1,w=s; dx,dy=x1-x0,y1-y0; l=dx*dx+dy*dy; t=max(0,min(1,((px-x0)*dx+(py-y0)*dy)/l)) if l else 0; return math.hypot(px-x0-t*dx,py-y0-t*dy)-w
    n=0; gn=b.FindNet('GND')
    def legal(x,y):
        if x<.9 or y<.9 or x>W-.9 or y>H-.9 or x+y<3 or (W-x)+(H-y)<3 or x+H-y<3 or W-x+y<3: return False
        if ANTX[0]-.4<x<ANTX[1]+.4 and y<6: return False
        if any(n!='GND' and (inpoly(p,x,y) or min(sd(x,y,(*p[i-1],*p[i],0)) for i in range(len(p)))<.55) for n,p in POUR): return False
        if any(math.hypot(x-hx,y-hy)<3.6 for hx,hy in HOLES): return False
        if any(q[0]-.25-m<x<q[2]+.25+m and q[1]-.25-m<y<q[3]+.25+m for q,m in ob): return False
        return all(sd(x,y,s)>=.25+.2 for s in segs) and all(math.hypot(x-a,y-c)>=.75 for a,c in vs)
    def addv(x,y):
        v=pcbnew.PCB_VIA(b); v.SetPosition(P(x,y)); v.SetDrill(mm(.3)); v.SetWidth(mm(.5)); v.SetNet(gn); b.Add(v); vs.append((x,y))
    # az sayida dikis: yalniz kose ve kenarlarda, yaklasik 12 mm aralikla
    for x0,y0 in[(20,3),(42,3),(2.5,28),(2.5,68),(20,28),(48,48),(98,22),(98,43),(98,68),(80,54),(70,44),(28,12),(10,38),(56,45),(30,40),(24,20)]:
        c=[(math.hypot(dx,dy),x0+dx,y0+dy) for dx in[k*.25 for k in range(-8,9)] for dy in[k*.25 for k in range(-8,9)] if legal(x0+dx,y0+dy)]
        if c: _,x,y=min(c); addv(x,y); n+=1
    print('dikis via',n)
    # yalitik GND dolgu adalari: icinde GND via/THT olmayan her adaya bir via
    def gpts(): return [(t.GetPosition().x,t.GetPosition().y) for t in b.GetTracks() if t.GetClass()=='PCB_VIA' and t.GetNetname()=='GND']+[(p.GetPosition().x,p.GetPosition().y) for fp in b.GetFootprints() for p in fp.Pads() if p.GetNetname()=='GND' and p.GetAttribute()==pcbnew.PAD_ATTRIB_PTH]
    for it in range(4):
        pcbnew.ZONE_FILLER(b).Fill(b.Zones()); add=0
        for z in b.Zones():
            if z.GetIsRuleArea() or z.GetNetname()!='GND' or z.GetFirstLayer() not in(pcbnew.F_Cu,pcbnew.B_Cu): continue
            ps=z.GetFilledPolysList(z.GetFirstLayer()); G=gpts()
            for k in range(ps.OutlineCount()):
                o=ps.Outline(k); one=pcbnew.SHAPE_POLY_SET(); one.AddOutline(o)
                for h in range(ps.HoleCount(k)): one.AddHole(ps.Hole(k,h))
                if any(o.PointInside(pcbnew.VECTOR2I(*g),mm(.3)) and one.Collide(pcbnew.VECTOR2I(*g),mm(.45)) for g in G): continue
                bb=o.BBox(); x0,y0,x1,y1=bb.GetLeft()/1e6-OX,bb.GetTop()/1e6-OY,bb.GetRight()/1e6-OX,bb.GetBottom()/1e6-OY; best=None
                y=y0
                while y<=y1:
                    x=x0
                    while x<=x1:
                        if legal(x,y) and one.Contains(P(x,y)): 
                            d=math.hypot(x-(x0+x1)/2,y-(y0+y1)/2)
                            if best is None or d<best[0]: best=(d,x,y)
                        x+=.1
                    y+=.1
                if best: addv(round(best[1],2),round(best[2],2)); add+=1
                else: print('ada icin yer yok',z.GetZoneName(),[round(v,1) for v in(x0,y0,x1,y1)])
        print('ada via',add)
        if not add: break
    # ipek baski
    F,B=pcbnew.F_SilkS,pcbnew.B_SilkS; T=[]
    def lab(ref,names,dy,z=.8,L=None,dx=0):
        for i,nm in enumerate(names):
            if not nm: continue
            for f in b.GetFootprints():
                if f.GetReference()==ref:
                    q=[p for p in f.Pads() if p.GetNumber()==str(i+1)][0].GetPosition(); x,y=q.x/1e6-OX,q.y/1e6-OY
            for l in ((F,B) if L is None else (L,)): T.append(text(b,nm,x+dx,y+dy,z,l))
    for ref,nm,dy in[('J7',['+','-'],-3.4),('J8',['+','-'],-3.4),('J9',['+','-'],-3.4),('J10',['+','-'],-3.4)]: lab(ref,nm,dy,1.0,B)
    lab('J6',['5V','GND','OUT'],-3.4); lab('J3',['CANH','','+12V',''],3.5,.7); lab('J3',['','CANL','','GND'],4.4,.7)
    lab('JP1',['6V','','12V'],-2.4); lab('JP2',['5V','','12V'],-2.4); lab('J4',['+5V','GND'],6.0)
    lab('J5',['V','D-','D+','G'],0,.9,B,2.0); lab('M1',['VCC','TX','RX','GND'],1.9,.8,B); lab('M1',['','','','','CANH',''],-2.6,.75,B); lab('M1',['','','','','','CANL'],-3.8,.75,B)
    for s_,x,y,z,l,a in [('+',11.65,11.5,1.0,F,0),('-',11.65,16.6,1.0,F,0),('12V GIRIS 10A',6.6,21.4,1.0,F,0),('ACIL STOP (NC)',66,68.0,.9,F,0),('10A',20.5,16.1,1.1,F,0),('MOTOR 3A',62.5,58.9,1.0,F,0),
        ('+ POMPA -',14.45,79.4,.8,F,0),('+ VALF 6V -',23.45,79.4,.8,F,0),('+ LED UST -',32.45,79.4,.8,F,0),('+ LED ALT -',41.45,79.4,.8,F,0),('BASINC',52.5,79.4,.8,F,0),('CAN + 12V',80.9,70.2,.8,F,0),('POMPA SECIM',16.7,61.2,.8,F,0),('LED SECIM',37.0,65.3,.8,F,0),
        ('Pi 4  5V 5A',55.0,3.6,.8,F,0),('BOOT',62.4,2.6,.8,F,0),('RESET',96.6,14.6,.8,F,0),('12V',33.6,17.3,.8,F,0),('MOTOR',65.0,57.6,.8,F,0),('5V',50.0,37.2,.8,F,0),('6V',3.4,42.6,.8,F,0),
        ('dizgi_v1',14.5,29.5,2.6,F,0),('ANA TARAF KARTI v1.0',14.5,33.2,1.3,F,0),('CAN KOPRUSU + 5V + 6V + VAKUM',14.5,35.4,.9,F,0),
        ('dizgi_v1  ANA TARAF KARTI v1.0',50,40.5,1.8,B,0),('12V GIRIS: ust +, alt -',18,24.0,1.0,B,0)]: T.append(text(b,s_,x,y,z,l,a))
    # referanslar: bos yer aranir, yoksa Fab katmanina
    pd={l:[bbox(p) for f in b.GetFootprints() for p in f.Pads() if p.IsOnLayer(l)] for l in(pcbnew.F_Cu,pcbnew.B_Cu)}
    used={L_:[bbox(t) for t in T if t.GetLayer()==L_] for L_ in(F,B)}
    gr={F:[],B:[]}
    for f in b.GetFootprints():
        for g in f.GraphicalItems():
            if g.GetLayer() in gr:
                if g.GetClass()=='MTEXT' and 'Antenna' in g.GetText(): continue
                gr[g.GetLayer()].append(bbox(g))
    hid=0
    for f in sorted(b.GetFootprints(),key=lambda f:-f.GetArea()):
        r=f.Reference(); L=B if f.IsFlipped() else F; cu=pcbnew.B_Cu if f.IsFlipped() else pcbnew.F_Cu
        f.Value().SetVisible(False)
        if f.GetReference()[0]=='H': r.SetVisible(False); continue
        q=[g for g in(f.GetCourtyard(pcbnew.B_CrtYd if f.IsFlipped() else pcbnew.F_CrtYd),)][0].BBox(); x0,y0,x1,y1=q.GetLeft()/1e6-OX,q.GetTop()/1e6-OY,q.GetRight()/1e6-OX,q.GetBottom()/1e6-OY
        cx,cy=(x0+x1)/2,(y0+y1)/2; done=False
        for z in(.8,.7,.6):
            r.SetTextSize(pcbnew.VECTOR2I(mm(z),mm(z))); r.SetTextThickness(mm(.12 if z>.6 else .1)); r.SetLayer(L); r.SetVisible(True)
            for ang in(0,90):
                r.SetTextAngle(pcbnew.EDA_ANGLE(ang,pcbnew.DEGREES_T)); r.SetKeepUpright(True); r.SetPosition(P(cx,cy)); bb=bbox(r); w,h=bb[2]-bb[0],bb[3]-bb[1]
                cand=[(cx,y0-h/2+.12),(cx,y1+h/2-.12),(x0-w/2+.1,cy),(x1+w/2-.1,cy),(cx,cy)]+[(cx+d,yy) for d in(-1,1) for yy in(y0-h/2+.12,y1+h/2-.12)]+[(xx,cy+d) for d in(-1,1) for xx in(x0-w/2+.1,x1+w/2-.1)]
                for (px,py) in cand:
                    r.SetPosition(P(px,py)); bb=bbox(r)
                    if bb[0]<.4 or bb[1]<.4 or bb[2]>W-.4 or bb[3]>H-.4: continue
                    if any(hit(bb,o,.02) for o in pd[cu]) or any(hit(bb,o,.08) for o in used[L]) or any(hit(bb,o,.0) for o in gr[L]): continue
                    if any(math.hypot((bb[0]+bb[2])/2-hx,(bb[1]+bb[3])/2-hy)<2.6 for hx,hy in HOLES): continue
                    done=True; break
                if done: break
            if done: break
        if not done: r.SetLayer(pcbnew.B_Fab if f.IsFlipped() else pcbnew.F_Fab); r.SetPosition(P(cx,cy)); r.SetTextAngle(pcbnew.EDA_ANGLE(0,pcbnew.DEGREES_T)); hid+=1
        else: used[L].append(bbox(r))
    print('Fab katmanina alinan referans',hid)
    tb=b.GetTitleBlock(); tb.SetTitle('dizgi_v1 Ana Taraf Karti (CAN koprusu + guc + vakum)'); tb.SetDate('2026-12-24'); tb.SetRevision('1.0')
    ds=b.GetDesignSettings(); ds.SetAuxOrigin(P(0,H)); ds.m_TrackMinWidth=mm(.2); ds.m_MinClearance=mm(.13); ds.m_ViasMinSize=mm(.5); ds.m_MinThroughDrill=mm(.3); ds.m_ViasMinAnnularWidth=mm(.1); ds.m_CopperEdgeClearance=mm(.3); ds.m_HoleToHoleMin=mm(.25); ds.m_HoleClearance=mm(.2)
    f=f'{PR}/ana_taraf.kicad_pcb'
    b.Save(f); t=open(f).read(); t=__import__('re').sub(r'\$\{KICAD[67]_3DMODEL_DIR\}([^"]*)\.wrl',r'${KICAD10_3DMODEL_DIR}\1.step',t); open(f,'w').write(t); pro(); open(PR+'/fp-lib-table','w').write('(fp_lib_table\n  (version 7)\n  (lib (name "ana_taraf")(type "KiCad")(uri "${KIPRJMOD}/ana_taraf.pretty")(options "")(descr "dizgi_v1 ana taraf karti ayak izleri"))\n)\n'); return f
def pro():
    j=json.load(open('/mnt/user-data/uploads/dizgi_v1/kontrol_karti/kontrol_karti.kicad_pro')); r=j['board']['design_settings']['rules']
    r.update(min_clearance=.13,min_copper_edge_clearance=.3,min_hole_clearance=.2,min_hole_to_hole=.25,min_through_hole_diameter=.3,min_track_width=.2,min_via_annular_width=.1,min_via_diameter=.5,min_text_height=.6)
    j['board']['design_settings']['drc_exclusions']=[]; j['meta']['filename']='ana_taraf.kicad_pro'
    d=dict(j['net_settings']['classes'][0]); d.update(name='Default',clearance=.13,track_width=.2,via_diameter=.5,via_drill=.3); j['net_settings']['classes']=[d]; j['net_settings']['netclass_patterns']=[]; j['net_settings']['netclass_assignments']=None
    json.dump(j,open(f'{PR}/ana_taraf.kicad_pro','w'),indent=2)
if __name__=='__main__': main()
