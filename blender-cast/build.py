# blender -b --python build.py -- [ids e.g. 1,3 | all] [region x0,x1,y0,y1 in reference px | full] [scale %] [samples] [out.png] [save.blend]
import bpy,sys,os,math,importlib,time
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);sys.dont_write_bytecode=True
import sculpt as S
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];a+=['']*9
ids=[1,2,3,4,5,6,7] if a[0] in('','all') else [int(i) for i in a[0].split(',')]
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;lin=S.lin
def mat(n,h,rough=.8,sheen=0,bump=0,scale=30,sss=0,attr=False,metal=0,emit=0,mott=0,stretch=None,coat=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;N=t.nodes;L=t.links;b=next(x for x in N if x.type=='BSDF_PRINCIPLED');I=b.inputs
    c=(*lin(h),1);I['Base Color'].default_value=c;I['Roughness'].default_value=rough;I['Metallic'].default_value=metal;I['Coat Weight'].default_value=coat;m.diffuse_color=c
    if sheen: I['Sheen Weight'].default_value=sheen;I['Sheen Roughness'].default_value=.45;I['Sheen Tint'].default_value=tuple(.5+.5*x for x in c[:3])+(1,)
    if sss: I['Subsurface Weight'].default_value=sss;I['Subsurface Radius'].default_value=(1,.35,.18);I['Subsurface Scale'].default_value=.07
    if emit: I['Emission Color'].default_value=c;I['Emission Strength'].default_value=emit
    if attr:
        v=N.new('ShaderNodeVertexColor');v.layer_name='Col';L.new(v.outputs['Color'],I['Base Color'])
    if bump or mott:
        tc=N.new('ShaderNodeTexCoord');src=tc.outputs['Object']
        if stretch: mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=stretch;L.new(src,mp.inputs['Vector']);src=mp.outputs['Vector']
        z=N.new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=scale;z.inputs['Detail'].default_value=4;z.inputs['Roughness'].default_value=.65;L.new(src,z.inputs['Vector'])
        if bump: B=N.new('ShaderNodeBump');B.inputs['Strength'].default_value=bump;B.inputs['Distance'].default_value=.03;L.new(z.outputs['Fac'],B.inputs['Height']);L.new(B.outputs['Normal'],I['Normal'])
        if mott:
            r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.3;r.color_ramp.elements[1].position=.7
            r.color_ramp.elements[0].color=tuple(x*(1-mott) for x in c[:3])+(1,);r.color_ramp.elements[1].color=tuple(min(1,x*(1+mott)) for x in c[:3])+(1,);L.new(z.outputs['Fac'],r.inputs['Fac']);L.new(r.outputs['Color'],I['Base Color'])
    S.MATS[n]=m
S.newmat=mat
def felt(n,h,**k): mat(n,h,**{**dict(rough=.9,sheen=.25,bump=.55,scale=42,mott=.12),**k})
S.felt=felt
mat('skin','c98a5e',rough=.5,sss=.25,attr=True,bump=.05,scale=40)
mat('teeth','f4efe4',rough=.3,sss=.1);mat('tongue','b4524c',rough=.45);mat('lipline','5a2418',rough=.6);mat('lip','b8694f',rough=.5)
mat('eyewhite','f6f3ec',rough=.18,coat=.6);mat('iris','33251f',rough=.2,coat=.6);mat('pupil','050506',rough=.15,coat=.6);mat('glint','ffffff',emit=2.5)
mat('lash','0d0b0d',rough=.6);mat('hair','26222a',rough=.6,sheen=.12,bump=.35,scale=22);mat('brow','241e22',rough=.75,bump=.3,scale=30);mat('whitehair','e9e6e0',rough=.8,sheen=.3,bump=.5,scale=30)
mat('goldmetal','e2a52e',rough=.32,metal=.75);mat('stitch_gold','dcb35a',rough=.8);mat('stitch_pale','ecc7ae',rough=.8)
for n,h in dict(cream='e6dccb',gold='dfa83a',navy='2b3040').items(): felt(n,h)
felt('shoe_yellow','e0a428',bump=.25,sheen=.1)
PARTS=a[6]=='parts'   # assemble characters already built by parts.sh
for i in ids if PARTS else []:
    f=os.path.join(H,'out','parts','c%d.blend'%i);nm=importlib.import_module('cast.c%d'%i).NAME
    with bpy.data.libraries.load(f,link=False) as (s,d): d.collections=[nm]
    sc.collection.children.link(d.collections[0])
    for m in list(bpy.data.materials):
        b0=m.name.rsplit('.',1)
        if len(b0)==2 and b0[1].isdigit() and b0[0] in bpy.data.materials: m.user_remap(bpy.data.materials[b0[0]]);bpy.data.materials.remove(m)
for i in [] if PARTS else ids:
    t=time.time();m=importlib.import_module('cast.c%d'%i);S.Ctx.name=m.NAME
    c=bpy.data.collections.new(m.NAME);sc.collection.children.link(c);S.Ctx.col=c
    r=bpy.data.objects.new(m.NAME+' ROOT',None);r.empty_display_size=.5;c.objects.link(r);S.Ctx.root=r;r.parent=None
    m.build();print('built',m.NAME,round(time.time()-t,1),'s',sum(len(o.data.polygons) for o in c.objects if o.type=='MESH'),'faces',flush=True)
# ---- set
st=bpy.data.collections.new('Set');sc.collection.children.link(st)
def ramp(n,stops,fac_fn,floor):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;t.nodes.clear();N=t.nodes;L=t.links;o=N.new('ShaderNodeOutputMaterial')
    g=N.new('ShaderNodeNewGeometry');s=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Position'],s.inputs[0]);mr=N.new('ShaderNodeMapRange')
    if not floor:
        L.new(s.outputs['Z'],mr.inputs['Value']);mr.inputs['From Min'].default_value=stops[0][0];mr.inputs['From Max'].default_value=stops[-1][0]
        r=N.new('ShaderNodeValToRGB');e=r.color_ramp.elements;span=stops[-1][0]-stops[0][0]
        for k,(z,h) in enumerate(stops):
            q=e[k] if k<2 else e.new(1);q.position=(z-stops[0][0])/span;q.color=(*lin(h),1)
        L.new(mr.outputs[0],r.inputs[0]);em=N.new('ShaderNodeEmission');L.new(r.outputs[0],em.inputs[0]);L.new(em.outputs[0],o.inputs[0])
    else:
        L.new(s.outputs['Y'],mr.inputs['Value']);mr.inputs['From Min'].default_value=.6;mr.inputs['From Max'].default_value=5
        d=N.new('ShaderNodeBsdfDiffuse');d.inputs[0].default_value=(*lin(stops),1);tr=N.new('ShaderNodeBsdfTransparent');mx=N.new('ShaderNodeMixShader')
        L.new(mr.outputs[0],mx.inputs[0]);L.new(d.outputs[0],mx.inputs[1]);L.new(tr.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],o.inputs[0])
    return m
def plane(n,v,m):
    me=bpy.data.meshes.new(n);me.from_pydata(v,[],[(0,1,2,3)]);me.materials.append(m);o=bpy.data.objects.new(n,me);st.objects.link(o);return o
b=plane('Backdrop',[(-22,12,-4),(22,12,-4),(22,12,11),(-22,12,11)],ramp('backdrop',[(-.6,'5a9290'),(1.0,'53908c'),(3.4,'2c6665'),(5.2,'183c40'),(7.4,'12262b')],None,False))
b.visible_diffuse=b.visible_glossy=b.visible_shadow=False
plane('Floor',[(-22,-30,0),(22,-30,0),(22,5.2,0),(-22,5.2,0)],ramp('floor','4f8482',None,True))
def sun(n,d,e,ang,c):
    l=bpy.data.lights.new(n,'SUN');l.energy=e;l.angle=math.radians(ang);l.color=c;o=bpy.data.objects.new(n,l);st.objects.link(o);o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler();o.location=(0,-8,12)
sun('Key',(.55,1,-.85),2.75,12,(1,.94,.85));sun('Fill',(-.9,.9,-.25),.45,50,(.85,.95,1))
sun('Rim L',(.95,-.75,-.45),3.4,22,(1,.84,.64));sun('Rim R',(-.95,-.75,-.45),3.4,22,(1,.84,.64))
w=bpy.data.worlds.new('World');sc.world=w;w.use_nodes=True;bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND');bg.inputs[0].default_value=(.78,.84,.86,1);bg.inputs[1].default_value=.34
cam=bpy.data.cameras.new('Camera');co=bpy.data.objects.new('Camera',cam);st.objects.link(co);co.location=(0,-44,3.225);co.rotation_euler=(math.pi/2,0,0);cam.sensor_width=36;cam.lens=36*44/20;cam.clip_end=200;sc.camera=co
R=sc.render;R.engine='CYCLES';R.resolution_x=2000;R.resolution_y=711;R.resolution_percentage=int(a[2] or 100);sc.view_settings.view_transform='Standard'
cy=sc.cycles;cy.samples=int(a[3] or 48);cy.use_denoising=True;cy.max_bounces=5
try:
    p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
    for d in p.devices: d.use=d.type=='OPTIX'
    cy.device='GPU'
except Exception as e: print('CPU render',e)
if a[1] not in('','full'):
    x0,x1,y0,y1=[float(i) for i in a[1].split(',')];R.use_border=R.use_crop_to_border=True
    R.border_min_x,R.border_max_x,R.border_min_y,R.border_max_y=x0/2000,x1/2000,1-y1/711,1-y0/711
if a[5]: 
    sb=(R.use_border,R.use_crop_to_border);R.use_border=R.use_crop_to_border=False;bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a[5]),compress=True);R.use_border,R.use_crop_to_border=sb
if a[4]: R.filepath=os.path.abspath(a[4]);bpy.ops.render.render(write_still=True)
