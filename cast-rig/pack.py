# blender -b --factory-startup --python pack.py -- out.glb   : all characters built so far + skeleton + nine clips in one file
import bpy,sys,os
H=os.path.dirname(os.path.abspath(__file__));out=os.path.abspath(sys.argv[sys.argv.index('--')+1])
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.fps=30
with bpy.data.libraries.load(os.path.join(H,'..','townspeople-anim','townspeople_clips.blend')) as(x,y):y.objects=['Townsperson'];y.actions=list(x.actions)
arm=y.objects[0];acts=list(y.actions);sc.collection.objects.link(arm);arm.parent=None;arm.matrix_world.identity();arm.animation_data_clear()
for b in arm.pose.bones:b.matrix_basis.identity()
mt=bpy.data.materials.new('person')
for i in range(7):
    f=os.path.join(H,'out','c%d.blend'%(i+1))
    if not os.path.exists(f):print('MISSING',f);continue
    with bpy.data.libraries.load(f) as(x,y):y.objects=['c%d'%i]
    o=y.objects[0];sc.collection.objects.link(o);o.data.validate();o.data.materials.clear();o.data.materials.append(mt);o.parent=arm;m=o.modifiers.new('A','ARMATURE');m.object=arm;o.data.color_attributes.active_color=o.data.color_attributes['Col']
    print(o.name,len(o.data.polygons))
# one track per clip, so every clip is exported under its own name
arm.animation_data_create()
for a in acts:
    if a.name not in('idle','walk','run','start','stop','turn_left','turn_right','look_around','caught'):continue
    t=arm.animation_data.nla_tracks.new();t.name=a.name;s=t.strips.new(a.name,0,a);s.name=a.name;t.mute=False
    for fc in a.layers[0].strips[0].channelbags[0].fcurves:
        for m in list(fc.modifiers):fc.modifiers.remove(m)
    s.action_frame_start=0;s.action_frame_end=a.frame_end;print(a.name,a.frame_end)
kw=dict(filepath=out,export_format='GLB',export_yup=True,export_animations=True,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_optimize_animation_size=False,export_skins=True,export_influence_nb=4,export_def_bones=False,export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_active_vertex_color_when_no_material=True,export_materials='PLACEHOLDER',export_texcoords=True,export_normals=True,export_tangents=False)
p=bpy.ops.export_scene.gltf.get_rna_type().properties.keys();bpy.ops.export_scene.gltf(**{k:v for k,v in kw.items() if k in p})
print('WROTE',out,os.path.getsize(out))
