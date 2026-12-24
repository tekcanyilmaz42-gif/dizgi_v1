import sys,json,math,os,shutil
import pcbnew
from board import *
import route
from route import Z3,Z12
def zone(b,net,layers,pts,pri=0,name='',clr=.2,solid=False):
    z=pcbnew.ZONE(b); z.SetLayerSet(layers) if isinstance(layers,pcbnew.LSET) else z.SetLayer(layers)
    o=z.Outline(); o.NewOutline(); [o.Append(P(*q)) for q in pts]
    z.SetNet(b.FindNet(net)); z.SetAssignedPriority(pri); z.SetZoneName(name); z.SetLocalClearance(mm(clr)); z.SetMinThickness(mm(.2))
    z.SetThermalReliefGap(mm(.25)); z.SetThermalReliefSpokeWidth(mm(.6 if solid else .35)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); b.Add(z); return z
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
    k=pcbnew.ZONE(b); k.SetIsRuleArea(True); k.SetDoNotAllowCopperPour(True); k.SetDoNotAllowTracks(True); k.SetDoNotAllowVias(True); k.SetDoNotAllowPads(False); k.SetDoNotAllowFootprints(False); k.SetZoneName('ANTEN')
    ls=pcbnew.LSET(); [ls.addLayer(l) for l in(pcbnew.F_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu,pcbnew.B_Cu)]; k.SetLayerSet(ls)
    o=k.Outline(); o.NewOutline(); [o.Append(P(*q)) for q in((16.6,0),(33.4,0),(33.4,5.3),(16.6,5.3))]; b.Add(k)
    b.GetLayerID; b.SetLayerName(pcbnew.In1_Cu,'In1.GND'); b.SetLayerName(pcbnew.In2_Cu,'In2.PWR')
    for f in b.GetFootprints():
        for p in f.Pads():
            if (f.GetReference(),p.GetNumber()) in(('U2','29'),('U1','61')): p.SetZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    paths=json.load(open('build/paths.json'))
    for fp in b.GetFootprints():
        r=fp.GetReference()
        if r in paths: fp.SetPath(pcbnew.KIID_PATH(paths[r]))
        else: fp.SetAttributes(pcbnew.FP_BOARD_ONLY|pcbnew.FP_EXCLUDE_FROM_POS_FILES|pcbnew.FP_EXCLUDE_FROM_BOM)
        if r=='TP1': fp.SetAttributes(pcbnew.FP_EXCLUDE_FROM_POS_FILES|pcbnew.FP_EXCLUDE_FROM_BOM)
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
        if x<.9 or y<.9 or x>49.1 or y>49.1 or x+y<3 or (50-x)+(50-y)<3 or x+50-y<3 or 50-x+y<3: return False
        if 16.2<x<33.8 and y<6: return False
        if any(math.hypot(x-hx,y-hy)<3.6 for hx,hy in HOLES): return False
        if any(q[0]-.25-m<x<q[2]+.25+m and q[1]-.25-m<y<q[3]+.25+m for q,m in ob): return False
        return all(sd(x,y,s)>=.25+.2 for s in segs) and all(math.hypot(x-a,y-c)>=.75 for a,c in vs)
    def addv(x,y):
        v=pcbnew.PCB_VIA(b); v.SetPosition(P(x,y)); v.SetDrill(mm(.3)); v.SetWidth(mm(.5)); v.SetNet(gn); b.Add(v); vs.append((x,y))
    # az sayida dikis: yalniz kose ve kenarlarda, yaklasik 12 mm aralikla
    for x0,y0 in[(3,3),(3,12.5),(47,3),(47,9),(2.5,36),(4,46),(30,47.5),(37.8,43.5),(25,31),(44,18.8)]:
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
    for s,x,y,z in [('H',7.05,21.25,.8),('L',7.05,23.75,.8),('3V3',41.45,43.3,.7),('G',43.95,43.4,.7),('S',46.45,43.4,.7),('ID',47.5,14.4,.9),('BOOT',12.4,.75,.7),('RESET',37.6,.75,.7),('LED1',2.6,12.75,.7)]:
        T.append(text(b,s,x,y,z))
    jx=C['J4']['pos'][0]; ux,uy=C['J5']['pos'][:2]; ax=C['J3']['pos'][0]
    for s,x,y,z,a in [('dizgi_v1',25,9.2,1.6,0),('YARDIMCI KART v1.1',25,11.4,1.3,0),('CANBUS + TMC2209 + ESP32-S3',25,13.3,1.0,0),
        ('CANH',7.6,20.2,.8,0),('CANL',7.6,24.3,.8,0),('+12V',7.6,26.25,.8,0),('GND',7.6,28.75,.8,0),('CAN GIRIS',5.2,17.4,1.0,0),('CANH',43.3,20.2,.8,0),('CANL',43.2,24.3,.8,0),('+12V',43.9,26.25,.8,0),('GND',43.4,28.75,.8,0),('CAN CIKIS',44.8,17.4,1.0,0),
        ('AUX',ax+2.5,41.4,1.0,0),('3V3',ax,44.1,.8,0),('G',ax+2.5,44.1,.8,0),('SIG',ax+5,44.4,.8,0),('MOTOR',jx+5,41.6,1.0,0),('A2',jx,44.0,.9,0),('A1',jx+4,43.6,.9,0),('B1',jx+6,43.6,.9,0),('B2',jx+10,44.0,.9,0),
        ('USB-C MODUL',ux+3.81,39.2,1.0,0),('V',ux,37.5,.9,0),('D-',ux+2.54,37.5,.9,0),('D+',ux+5.08,37.5,.9,0),('G',ux+7.62,37.5,.9,0),('MIKNATIS',25,30.6,1.0,0)]: text(b,s,x,y,z,B,a)
    # referanslar: bos yer aranir, yoksa Fab katmanina
    pd={l:[bbox(p) for f in b.GetFootprints() for p in f.Pads() if p.IsOnLayer(l)] for l in(pcbnew.F_Cu,pcbnew.B_Cu)}
    used={F:[bbox(t) for t in T],B:[bbox(t) for t in b.GetDrawings() if t.GetLayer()==B]}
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
    tb=b.GetTitleBlock(); tb.SetTitle('dizgi_v1 Yardimci Kart (CANBUS Stepper)'); tb.SetDate('2026-12-24'); tb.SetRevision('1.1')
    ds=b.GetDesignSettings(); ds.SetAuxOrigin(P(0,H)); ds.m_TrackMinWidth=mm(.2); ds.m_MinClearance=mm(.13); ds.m_ViasMinSize=mm(.5); ds.m_MinThroughDrill=mm(.3); ds.m_ViasMinAnnularWidth=mm(.1); ds.m_CopperEdgeClearance=mm(.3); ds.m_HoleToHoleMin=mm(.25); ds.m_HoleClearance=mm(.2)
    f=f'{PR}/yardimci_kart.kicad_pcb'
    b.Save(f); t=open(f).read(); t=__import__('re').sub(r'\$\{KICAD[67]_3DMODEL_DIR\}([^"]*)\.wrl',r'${KICAD10_3DMODEL_DIR}\1.step',t).replace('EP3.75x3.75mm.step','EP3.35x3.35mm.step'); open(f,'w').write(t); pro(); open(PR+'/fp-lib-table','w').write('(fp_lib_table\n  (version 7)\n  (lib (name "yardimci")(type "KiCad")(uri "${KIPRJMOD}/yardimci.pretty")(options "")(descr "dizgi_v1 yardimci kart ayak izleri"))\n)\n'); return f
def pro():
    j=json.load(open('/mnt/user-data/uploads/dizgi_v1/kontrol_karti/kontrol_karti.kicad_pro')); r=j['board']['design_settings']['rules']
    r.update(min_clearance=.13,min_copper_edge_clearance=.3,min_hole_clearance=.2,min_hole_to_hole=.25,min_through_hole_diameter=.3,min_track_width=.2,min_via_annular_width=.1,min_via_diameter=.5,min_text_height=.6)
    j['board']['design_settings']['drc_exclusions']=[]; j['meta']['filename']='yardimci_kart.kicad_pro'
    d=dict(j['net_settings']['classes'][0]); d.update(name='Default',clearance=.13,track_width=.2,via_diameter=.5,via_drill=.3); j['net_settings']['classes']=[d]; j['net_settings']['netclass_patterns']=[]; j['net_settings']['netclass_assignments']=None
    json.dump(j,open(f'{PR}/yardimci_kart.kicad_pro','w'),indent=2)
if __name__=='__main__': main()
