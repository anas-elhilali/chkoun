# blender -b --factory-startup --python make.py -- N [clip:frame,clip:frame,...] [views e.g. front,side,three,back] [out.png]
# Builds character N, saves out/cN.blend (one skinned mesh 'c<N-1>'), then renders a sheet of the given poses (rest = bind pose).
import bpy,sys,os,math,importlib,time
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);sys.dont_write_bytecode=True
a=sys.argv[sys.argv.index('--')+1:]+['']*5;I=int(a[0]);t0=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
import kit as K,numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
sc=bpy.context.scene;f=os.path.join(H,'out','c%d.blend'%I)
if 'keep' not in a:
    m=importlib.import_module('bodies.g%d'%I);col=bpy.data.collections.new('build');sc.collection.children.link(col);K.S.Ctx.col=col;K.S.Ctx.name='g%d'%I
    r=bpy.data.objects.new('root',None);col.objects.link(r);K.S.Ctx.root=r;K.base();m.build()
    V=[];F=[];C=[];KD=[];WT=[];N=[]
    for o,w,b in K.PARTS:
        me=o.data;M=o.matrix_world if o.parent is None or o.parent==r else None
        n=sum(len(p.vertices)-2 for p in me.polygons)
        if n>b*1.05:
            md=o.modifiers.new('d','DECIMATE');md.ratio=max(.004,b/n);md.use_collapse_triangulate=True
        bpy.context.view_layer.update();ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();me.calc_loop_triangles()
        co=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',co);co=co.reshape(-1,3);W=np.array(o.matrix_basis);co=(co@W[:3,:3].T+W[:3,3])*K.U
        ca=me.attributes.get('Col');cv=None
        if ca:cv=np.empty(len(me.vertices)*4);ca.data.foreach_get('color',cv);cv=cv.reshape(-1,4)[:,:3]
        base=len(V);V+=co.tolist();N+=[tuple(v.normal) for v in me.vertices]
        for t in me.loop_triangles:
            if t.area<1e-12:continue
            mt=o.data.materials[t.material_index] if o.data.materials else None;nm=next((k for k,v in K.S.MATS.items() if v==mt),mt.name);rgb,kd=K.MATK.get(nm,((1,0,1),.8))
            if o.name in K.PARTC:rgb,kd=K.PARTC[o.name],1.
            F.append([base+i for i in t.vertices])
            for i in t.vertices:C.append((*(cv[i] if cv is not None and kd==1. else rgb),kd))
        WT+=[w(Vector(p)) for p in co]
        ev.to_mesh_clear()
    # crevice shading: short rays over the hemisphere, smoothed
    V=np.array(V);N=np.array(N);tree=BVHTree.FromPolygons(V.tolist(),F);rng=np.random.default_rng(1);D=rng.normal(size=(20,3));D/=np.linalg.norm(D,axis=1)[:,None];ao=np.zeros(len(V))
    for i in range(len(V)):
        n=N[i];l=np.linalg.norm(n);n=n/l if l else np.array((0,0,1.));h=0;p=Vector(V[i]+n*.006)
        for d in D:
            d=d+n*1.01;d/=np.linalg.norm(d);r_=tree.ray_cast(p,Vector(d),.16)
            if r_[0] is not None:h+=1-(r_[3]/.16)**.5*.6
        ao[i]=1-h/len(D)
    s=ao.copy();c=np.ones(len(V))
    for t in F:
        q=ao[t].sum()
        for i in t:s[i]+=q-ao[i];c[i]+=2
    ao=np.clip(s/c,0,1)**1.2
    me=bpy.data.meshes.new('c%d'%(I-1));me.from_pydata(V.tolist(),[],F);me.polygons.foreach_set('use_smooth',[True]*len(F));me.update()
    at=me.color_attributes.new('Col','FLOAT_COLOR','CORNER');at.data.foreach_set('color',np.array(C).ravel());me.color_attributes.active_color=at;me.color_attributes.render_color_index=0
    vi=np.array([l.vertex_index for l in me.loops])
    for nm,u,v in(('rest',V[:,0],1-V[:,2]),('extra',V[:,1],1-ao)):      # the exporter stores 1-v
        uv=me.uv_layers.new(name=nm);uv.data.foreach_set('uv',np.stack([u[vi],v[vi]],1).ravel())
    ob=bpy.data.objects.new(me.name,me);sc.collection.objects.link(ob);groups={}
    for i,d in enumerate(WT):
        d=sorted(((x,b) for b,x in d.items() if x>.004),reverse=True)[:4];t=sum(x for x,_ in d)
        for x,b in d:(groups.get(b) or groups.setdefault(b,ob.vertex_groups.new(name=b))).add([i],x/t,'REPLACE')
    for o in list(col.objects):bpy.data.objects.remove(o)
    for c in list(bpy.data.collections):
        for o in list(c.objects):bpy.data.objects.remove(o)
        bpy.data.collections.remove(c)
    mt=bpy.data.materials.new('person');me.materials.append(mt)
    bpy.data.libraries.write(f,{ob},fake_user=True)
    z=V[:,2];print('BUILT',me.name,'tris',len(F),'verts',len(V),'height %.2f lowest %.3f'%(z.max(),z.min()),'%.0fs'%(time.time()-t0))
else:
    with bpy.data.libraries.load(f) as(x,y):y.objects=['c%d'%(I-1)]
    ob=y.objects[0];sc.collection.objects.link(ob);me=ob.data;mt=me.materials[0]
if a[1]:
    with bpy.data.libraries.load(os.path.join(H,'..','townspeople-anim','townspeople_clips.blend')) as(x,y):y.objects=['Townsperson'];y.actions=list(x.actions)
    arm=y.objects[0];sc.collection.objects.link(arm);arm.parent=None;arm.matrix_world=Matrix.Identity(4);md=ob.modifiers.new('A','ARMATURE');md.object=arm;arm.hide_render=True
    mt.use_nodes=True;t=mt.node_tree;p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED');v=t.nodes.new('ShaderNodeVertexColor');v.layer_name='Col'
    u=t.nodes.new('ShaderNodeUVMap');u.uv_map='extra';sx=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(u.outputs[0],sx.inputs[0]);mr=t.nodes.new('ShaderNodeMapRange');mr.inputs[3].default_value=1;mr.inputs[4].default_value=.45;t.links.new(sx.outputs[1],mr.inputs[0])
    mx=t.nodes.new('ShaderNodeVectorMath');mx.operation='SCALE';t.links.new(v.outputs[0],mx.inputs[0]);t.links.new(mr.outputs[0],mx.inputs[3]);t.links.new(mx.outputs[0],p.inputs['Base Color'])
    kr=t.nodes.new('ShaderNodeMapRange');kr.inputs[3].default_value=.15;kr.inputs[4].default_value=.9;t.links.new(v.outputs[1],kr.inputs[0]);t.links.new(kr.outputs[0],p.inputs['Roughness'])
    for e in('BLENDER_EEVEE','BLENDER_EEVEE_NEXT'):
        try:sc.render.engine=e;break
        except TypeError:pass
    sc.eevee.taa_render_samples=16;sc.view_settings.view_transform='Standard';w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND');bg.inputs[0].default_value=(.45,.6,.62,1);bg.inputs[1].default_value=.7
    for loc,e,c in(((-2.6,-3,3.6),240,(1,.93,.82)),((3,-2.2,1.8),70,(.8,.9,1)),((1.5,3,3),170,(1,.9,.75))):
        l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=1.6;l.color=c;o=bpy.data.objects.new('l',l);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector((0,0,1))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    g=bpy.data.meshes.new('g');g.from_pydata([(-9,-9,0),(9,-9,0),(9,9,0),(-9,9,0)],[],[(0,1,2,3)]);gm=bpy.data.materials.new('gm');gm.use_nodes=True;next(n for n in gm.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=(.08,.2,.2,1);g.materials.append(gm);go=bpy.data.objects.new('g',g);sc.collection.objects.link(go)
    cam=bpy.data.cameras.new('c');cam.lens=112;co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co;sc.render.resolution_x=480;sc.render.resolution_y=640
    views=(a[2] or 'front,side').split(',');poses=a[1].split(',');rows=[]
    D=dict(front=(0,-1,.12),side=(-1,-.05,.1),three=(-.62,-.78,.3),back=(.4,1,.25),face=(-.25,-1,.05),left=(1,-.05,.1))
    for vw in views:
        row=[]
        for ps in poses:
            if ps=='rest':arm.data.pose_position='REST'
            else:
                n,fr=ps.split(':');arm.data.pose_position='POSE';act=bpy.data.actions[n];arm.animation_data_create();arm.animation_data.action=act
                if act.slots:arm.animation_data.action_slot=act.slots[0]
                sc.frame_set(int(fr))
            d=Vector(D[vw]).normalized();tg=Vector((0,0,1.68 if vw=='face' else 1.05));co.location=tg+d*(3 if vw=='face' else 7.6);co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
            sc.render.filepath=os.path.join(H,'out','_%d.png'%I);bpy.ops.render.render(write_still=True);im=bpy.data.images.load(sc.render.filepath);px=np.array(im.pixels[:]).reshape(640,480,4);bpy.data.images.remove(im);row.append(px)
        rows.append(np.concatenate(row,1))
    o=np.concatenate(rows[::-1],0);im=bpy.data.images.new('s',o.shape[1],o.shape[0]);im.pixels=o.ravel().tolist();im.filepath_raw=os.path.abspath(a[3] or os.path.join(H,'out','c%d.png'%I));im.file_format='PNG';im.save()
