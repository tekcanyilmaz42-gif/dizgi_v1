import bpy,pickle,sys,math,os
from mathutils import Vector
O=pickle.load(open('build/'+sys.argv[1],'rb')); SEC=sys.argv[2].split(','); N=int(sys.argv[3]); RW,RH=int(sys.argv[4]),int(sys.argv[5])
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; M={}
def mat(tur,rk,ad):
    k='genel'
    if tur in('vida','pul') or (max(rk)-min(rk)<.06 and rk[0]>.5 and tur!='fiş' and 'LED' not in ad and 'Tabla'!=ad and tur not in('baskı','kablo','kart') and 'şerid' not in ad): k='metal'
    if tur=='kart' and rk==(.55,.56,.58): k='metal'
    if 'ortum' in ad and tur=='kablo' or ad=='Koruma camı': k='saydam'
    if rk==(.8,.62,.25): k='metal'
    if 'plaka' in ad.lower() or 'tepsisi' in ad and 'Zincir' in ad: k='mat metal'
    if ad=='Tabla': rk=(.42,.44,.47)
    if ad=='Üst kamera braketi': pass
    if (k,rk) in M: return M[k,rk]
    m=bpy.data.materials.new(str(len(M))); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; lin=[c**2.2 for c in rk]; b.inputs['Base Color'].default_value=(*lin,1)
    b.inputs['Roughness'].default_value={'metal':.28,'mat metal':.42,'saydam':.12}.get(k,.55 if tur!='kablo' else .4)
    if 'metal' in k: b.inputs['Metallic'].default_value=1
    if k=='saydam': b.inputs['Transmission Weight'].default_value=.85; b.inputs['Base Color'].default_value=(.8,.92,1,1); b.inputs['IOR'].default_value=1.35
    M[k,rk]=m; return m
for ad,tur,rk,p,t in O:
    if not t: continue
    me=bpy.data.meshes.new(ad); me.from_pydata([(a/100,b/100,c/100) for a,b,c in p],[],t); me.materials.append(mat(tur,tuple(rk),ad)); o=bpy.data.objects.new(ad,me); sc.collection.objects.link(o)
    me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(32))
pl=bpy.data.meshes.new('z'); pl.from_pydata([(-60,-60,-.7),(60,-60,-.7),(60,60,-.7),(-60,60,-.7)],[],[(0,1,2,3)]); zm=bpy.data.materials.new('z'); zm.use_nodes=True; zb=zm.node_tree.nodes['Principled BSDF']; zb.inputs['Base Color'].default_value=(.62,.63,.65,1); zb.inputs['Roughness'].default_value=.7; pl.materials.append(zm); sc.collection.objects.link(bpy.data.objects.new('z',pl))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.85,.9,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
def isik(p,g,s,h=(0,0,1)):
    l=bpy.data.lights.new('l','AREA'); l.energy=g; l.size=s; o=bpy.data.objects.new('l',l); o.location=p; o.rotation_euler=(Vector(h)-Vector(p)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
isik((-7,-8,11),1500,5); isik((9,-3,7),600,5); isik((0,10,9),700,6)
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; c.clip_end=200
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=N; sc.cycles.use_denoising=True; sc.cycles.max_bounces=5; sc.cycles.use_adaptive_sampling=True; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.35
sc.render.resolution_x=RW; sc.render.resolution_y=RH; sc.render.image_settings.file_format='PNG'; sc.render.threads_mode='AUTO'
V={'genel':((-7.2,-8.6,7.2),(0,.35,.75),45),'arka':((5.8,10.2,6.6),(0,.5,.75),45),'kafa':((-3.2,-4.6,3.2),(-.85,-.55,1.75),70),'elek':((-1.6,6.6,4.2),(-.6,2.7,.3),52),'zincir':((-6.6,3.0,3.4),(-2.4,.5,1.2),50),'vida':((-1.6,-4.4,2.7),(-.7,-.4,1.9),105),'ust':((0,.3,16),(0,.45,0),50)}
if len(sys.argv)>6: exec(sys.argv[6])
for s in SEC:
    a,b,f=V[s]; co.location=a; co.rotation_euler=(Vector(b)-Vector(a)).to_track_quat('-Z','Y').to_euler(); c.lens=f; sc.render.filepath=os.path.abspath(f'build/r_{s}.png'); bpy.ops.render.render(write_still=True)
