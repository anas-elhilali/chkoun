# Development stand-in for game/people.glb: the clip file's plain body as c0..c6 on one skeleton.
# blender -b ../../townspeople-anim/townspeople_clips.blend --python standin_export.py
import bpy, os
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'game','people.glb')
COATS=["248d87","ecae46","e37b54","41699d","b85858","eddeb8","173449"]
TRIMS=["ffce64","835931","ffe4a1","b4ede0","ffcc8f","218580","ffd14d"]
KIND={'skin':1.0,'nose':1.0,'lip':1.0,'coat':.8,'trim':.8,'trousers':.8,'hair':.6,'shoe':.4,'sole':.4,'white':0.0,'dark':0.0}
def lin(h): return [(c/12.92 if c<=.04045 else((c+.055)/1.055)**2.4) for c in(int(h[i:i+2],16)/255 for i in(0,2,4))]
arm=bpy.data.objects['Townsperson']
arm.animation_data.action=None
world=arm.matrix_world.copy(); arm.parent=None; arm.matrix_world.identity()
for p in arm.pose.bones: p.matrix_basis.identity()
parts=[o for o in bpy.data.objects if o.type=='MESH' and o.parent==arm]
for o in [o for o in bpy.data.objects if o!=arm and o not in parts]: bpy.data.objects.remove(o)
for a in [a for a in bpy.data.actions if a.name in('CamBaseAction','MoverAction')]: bpy.data.actions.remove(a)
# remember which material each vertex came from before joining
for o in parts:
    me=o.data; n=me.materials[0].name
    at=me.attributes.new('mi','INT','POINT')
    for d in at.data: d.value=list(KIND).index(n)
bpy.ops.object.select_all(action='DESELECT')
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active=parts[0]; bpy.ops.object.join()
body=bpy.context.view_layer.objects.active
dec=body.modifiers.new('d','DECIMATE'); dec.ratio=.3
bpy.ops.object.modifier_move_to_index(modifier=dec.name,index=0)
bpy.ops.object.modifier_apply(modifier=dec.name)
me=body.data
names=list(KIND); vn=[names[d.value] for d in me.attributes['mi'].data]
me.attributes.remove(me.attributes['mi'])
base={n:list(bpy.data.materials[n].diffuse_color)[:3] for n in names}
while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
uv=me.uv_layers.new(name='UVMap'); uv2=me.uv_layers.new(name='UV2')
for l in me.loops:
    p=me.vertices[l.vertex_index].co
    uv.data[l.index].uv=(p.x,1-p.z)
    uv2.data[l.index].uv=(-p.y,1-min(1.0,.55+p.z*.4))
col=me.color_attributes.new('col','FLOAT_COLOR','POINT')
me.color_attributes.active_color=col
m=bpy.data.materials.new('person'); m.use_nodes=True; t=m.node_tree
bsdf=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED')
src=t.nodes.new('ShaderNodeVertexColor'); src.layer_name='col'
t.links.new(src.outputs['Color'],bsdf.inputs['Base Color']); t.links.new(src.outputs['Alpha'],bsdf.inputs['Alpha'])
me.materials.clear(); me.materials.append(m)
for f in me.polygons: f.material_index=0
body.name='c0'; bodies=[body]
for i in range(1,7):
    c=body.copy(); c.data=body.data.copy(); c.name='c%d'%i; bpy.context.collection.objects.link(c); bodies.append(c)
for i,o in enumerate(bodies):
    d=o.data.color_attributes['col'].data
    for k,n in enumerate(vn):
        c=lin(COATS[i]) if n=='coat' else lin(TRIMS[i]) if n=='trim' else base[n]
        if n in('coat','trim','trousers','hair','shoe','sole','white','dark','lip','nose','skin'): d[k].color=(c[0],c[1],c[2],KIND[n])
    o.data.name=o.name
bpy.context.scene.render.fps=30
bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',export_animations=True,export_animation_mode='ACTIONS',
    export_force_sampling=True,export_optimize_animation_size=False,export_anim_slide_to_zero=True,
    export_texcoords=True,export_normals=True,export_vertex_color='MATERIAL',export_skins=True,export_yup=True,export_apply=False)
print('STANDIN',OUT,os.path.getsize(OUT),len(me.polygons))
