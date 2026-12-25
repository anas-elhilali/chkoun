# blender -b --python make.py -- [check] [side|front|three ...] [step=3] [res=100] [out=folder] [save]
import bpy,sys,os,math
sys.dont_write_bytecode=True; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import rig,motion,importlib; from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; opt=dict(x.split('=') for x in a if '=' in x); from clips import get,CLIPS,joins; walk=get(opt.get('clip','walk'))   # the clip being shown
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.fps=walk.FPS; sc.frame_start=0; sc.frame_end=walk.N-1
rig_par={b[0]:b[1] for b in rig.bones()}; arm,B=rig.build(); motion.bake(arm,walk)
mover=bpy.data.objects.new('Mover',None); sc.collection.objects.link(mover)      # preview only: carries the walker at game speed
root=getattr(walk,'root',None) or (lambda t:(t*walk.V,0,0))
cambase=bpy.data.objects.new('CamBase',None); sc.collection.objects.link(cambase)     # follows the walk but not the turning
for t in range(walk.N+1):
    f,x,y=root(t); mover.location=cambase.location=(x,-f,0); mover.rotation_euler=(0,0,math.radians(y)); mover.keyframe_insert('location',frame=t); mover.keyframe_insert('rotation_euler',frame=t); cambase.keyframe_insert('location',frame=t)
_h=.01
for o in(mover,cambase):
    for fc in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        val=(lambda t,i=fc.array_index:(lambda r:(r[1],-r[0],0)[i])(root(t))) if fc.data_path=='location' else (lambda t,i=fc.array_index:(0,0,math.radians(root(t)[2]))[i])
        for k in fc.keyframe_points:
            t=k.co.x; v=k.co.y; sa=(v-val(t-_h))/_h; sb=(val(t+_h)-v)/_h; k.interpolation='BEZIER'; k.handle_left_type=k.handle_right_type='FREE'; k.handle_left=(t-1/3,v-sa/3); k.handle_right=(t+1/3,v+sb/3)
arm.parent=mover
def at(t): sc.frame_set(int(math.floor(t)),subframe=t%1)
if 'check' in a:
    import json; dg=bpy.context.evaluated_depsgraph_get; out={}; W0=lambda t:__import__('mathutils').Matrix.Translation((root(t)[1],-root(t)[0],0))@__import__('mathutils').Matrix.Rotation(math.radians(root(t)[2]),4,'Z')
    soles={s:next(o for o in B.objs if o.name==walk.NAME[s]+'Sole') for s in 'LR'}
    rows=[]; T=[i/4 for i in range(0,walk.N*4+1)]
    for t in T:
        at(t); d=dg(); r={'t':t}
        for s in 'LR':
            o=soles[s].evaluated_get(d); me=o.to_mesh(); r[s]=[tuple(o.matrix_world@v.co) for v in me.vertices]; o.to_mesh_clear(); r[s+'p']=walk.foot(s,t)[6]
        r['m']={b.name:b.matrix.copy() for b in arm.pose.bones}; rows.append(r)
    for s in 'LR':
        slide=0;low=9;clear=9;slides=[];hits=[]
        for p,q in zip(rows,rows[1:]):
            low=min(low,min(v[2] for v in q[s]))
            if p[s+'p'] and q[s+'p']:
                # the sole points really touching the ground in both samples
                c=[i for i in range(len(q[s])) if max(p[s][i][2],q[s][i][2])<.0025]
                if not c: continue
                m=max(math.dist(p[s][i][:2],q[s][i][:2]) for i in c); slides.append((m*1000,q['t']))
            elif not q[s+'p'] and not p[s+'p']: clear=min(clear,min(v[2] for v in q[s])); hits.append((q['t'],round(min(v[2] for v in q[s])*1000)))
        print(f'FOOT {s}: worst movement of touching sole {max(slides)[0]:.2f} mm per quarter frame at t={max(slides)[1]}, mean {sum(x for x,_ in slides)/len(slides):.2f}; lowest point {low*1000:.1f} mm; swing clearance min {clear*1000:.1f} mm'); print('  low swing samples',[h for h in hits if h[1]<4])
    print('  touching sole, worst mm per quarter frame by foot done')
    from mathutils.bvhtree import BVHTree
    ob={o.name:o for o in B.objs}; hit={}
    for t in range(walk.N):
        at(t); d=dg(); T={n:BVHTree.FromObject(ob[n],d) for n in('LeftShoe','RightShoe','coat','LeftPalm','RightPalm','LeftFinger','RightFinger','LeftTrouser','RightTrouser','head')}
        for x,y in(('LeftShoe','RightShoe'),('LeftPalm','coat'),('RightPalm','coat'),('LeftFinger','coat'),('RightFinger','coat'),('LeftTrouser','RightShoe'),('RightTrouser','LeftShoe'),('LeftPalm','LeftTrouser'),('LeftPalm','head'),('RightPalm','head'),('LeftFinger','head'),('RightFinger','head'),('RightPalm','RightTrouser')):
            k=len(T[x].overlap(T[y]))
            if k: hit.setdefault(x+'/'+y,[]).append((t,k))
    for s in 'LR':     # planted toe joint, first flat contact to lift-off
        worst=0; run=[]
        for r in rows+[None]:
            if r and r[s+'p'] and walk.foot(s,r['t'])[3]<=0: run.append((W0(r['t'])@r['m'][walk.NAME[s]+'Toes']).translation)
            else:
                if run: worst=max(worst,max((p-run[0]).length for p in run))
                run=[]
        print(f'PLANTED TOE {s}: drifts {worst*1000:.2f} mm in total while on the ground')
    print('IN THE AIR: %.0f%% of the loop'%(100*sum(not r['Lp'] and not r['Rp'] for r in rows[:-1])/len(rows[:-1])))
    print('PARTS TOUCHING (frame, faces):',hit or 'none')
    J=[]
    for b in bones_ if 0 else [x for x in rows[0]['m'] if x!='Root']:
        Q=[(rows[(i*4)%(walk.N*4)]['m'][rig_par[b]].inverted()@rows[(i*4)%(walk.N*4)]['m'][b]).to_quaternion() for i in range(walk.N+(2 if getattr(walk,'LOOP',True) else 0))]
        w=[Q[i].rotation_difference(Q[i+1]) for i in range(len(Q)-1)]; ax=[Vector(q.axis)*((q.angle+math.pi)%(2*math.pi)-math.pi) for q in w]
        J.append(max((math.degrees((ax[i+1]-ax[i]).length),i+1,b) for i in range(len(ax)-1)))
    print('SHARPEST CHANGES deg/frame^2 (frame, bone):',[(round(x),i,b) for x,i,b in sorted(J,reverse=True)[:9]])
    if walk.TITLE in CLIPS:
        for j in joins(walk.TITLE): print('JOIN',j)
    e=max((rows[0]['m'][b]-rows[-1]['m'][b])[i][j] for b in rows[0]['m'] for i in range(4) for j in range(4)); print('LOOP seam error',e)
    print('REACH overstretch while planted:',sorted(set(motion.warn),key=lambda x:-x[2])[:8])
    if not hasattr(walk,'hip_yaw'): sys.exit()
    F=lambda f:[f(t/10) for t in range(0,walk.N*10)]
    import numpy as np
    def lag(x,y): x=np.array(x)-np.mean(x);y=np.array(y)-np.mean(y); return max(range(0,60),key=lambda k:abs(np.dot(np.roll(x,k),y)))/10
    yaw=lambda n:(lambda t:math.degrees((lambda m:math.atan2(m[1][0],m[0][0]))(walk.pose(t)[0][n])))
    pit=lambda n:(lambda t:math.degrees((lambda m:math.atan2(m[2][1],m[2][2]))(walk.pose(t)[0][n])))
    hy,cy,ey=F(yaw('Hips')),F(yaw('Chest')),F(yaw('Head'))
    print('yaw range hips %.1f chest %.1f head %.1f; hips/chest correlation %.2f; head yaw lag %.1f frames; head nod after hip drop %.1f frames'%(np.ptp(hy),np.ptp(cy),np.ptp(ey),np.corrcoef(hy,cy)[0,1],lag(cy,ey),lag(F(walk.hip_z),F(pit('Head')))))
    z=F(walk.hip_z); print('hips height range %.3f; lows'%np.ptp(z),[ (i/10,round(z[i],3)) for i in range(len(z)) if z[i]<=z[i-1] and z[i]<z[(i+1)%len(z)]],'highs',[(i/10,round(z[i],3)) for i in range(len(z)) if z[i]>=z[i-1] and z[i]>z[(i+1)%len(z)]])
    for s in 'LR':
        K=[]
        for r in rows[:-1:4]:
            m=r['m'];n=walk.NAME[s]; u=(m[n+'UpperLeg'].col[1].xyz).angle(m[n+'LowerLeg'].col[1].xyz); K.append(round(math.degrees(u)))
        print('KNEE',s,K)
        print('HAND drag',s,[round(math.degrees((r['m'][walk.NAME[s]+'LowerArm'].col[1].xyz).angle(r['m'][walk.NAME[s]+'Hand'].col[1].xyz))) for r in rows[:-1:4]])
    ip=set(k.interpolation for f in arm.animation_data.action.layers[0].strips[0].channelbags[0].fcurves for k in f.keyframe_points); print('INTERPOLATION',ip)
views=[x for x in a if x in('side','front','three')]
if views or 'save' in a:
    for v in('BLENDER_EEVEE','BLENDER_EEVEE_NEXT'):
        try: sc.render.engine=v;break
        except TypeError:pass
    sc.eevee.taa_render_samples=int(opt.get('spp',24)); sc.view_settings.view_transform='AgX' if 0 else 'Standard'
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.42,.55,.60,1); bg.inputs[1].default_value=.75
    def light(n,loc,e,size,col):
        l=bpy.data.lights.new(n,'AREA'); l.energy=e; l.size=size; l.color=col; o=bpy.data.objects.new(n,l); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector((0,0,.9))-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.parent=cambase
    light('key',(-2.6,-3.0,3.6),230,1.6,(1,.93,.82)); light('fill',(3,-2.2,1.8),70,3,(.75,.88,1)); light('rim',(1.5,3,3),160,1.5,(.8,.95,1))
    # ground: about 0.4 m tiles, sized so the pattern repeats exactly once per loop
    me=bpy.data.meshes.new('ground'); v=[];f=[];mi=[]; g=walk.N*walk.V/(2*round(walk.N*walk.V/.85)) if getattr(walk,'LOOP',True) and walk.V else .425
    for i in range(-14,14):
        for j in range(-44,26):
            k=len(v); v+=[(i*g,j*g,0),(i*g+g,j*g,0),(i*g+g,j*g+g,0),(i*g,j*g+g,0)]; f.append((k,k+1,k+2,k+3)); mi.append((i+j)%2)
    me.from_pydata(v,[],f); me.materials.append(rig.mat('t1','4f8a86',.9,0)); me.materials.append(rig.mat('t2','68a39c',.9,0))
    for p,m in zip(me.polygons,mi):p.material_index=m
    go=bpy.data.objects.new('Ground',me); sc.collection.objects.link(go)
    cams={}
    for n,d in(('side',(-1,0,.10)),('front',(0,-1,.10)),('three',(-.62,-.78,.36))):
        c=bpy.data.cameras.new(n); c.lens=85; o=bpy.data.objects.new('Cam_'+n,c); sc.collection.objects.link(o); D=Vector(d).normalized(); tgt=Vector((0,0,.90)); o.location=tgt+D*6.3; o.rotation_euler=(-D).to_track_quat('-Z','Y').to_euler(); o.parent=cambase; cams[n]=o
    sc.render.resolution_x=560; sc.render.resolution_y=800; sc.render.resolution_percentage=int(opt.get('res',100)); sc.camera=cams['side']
    if 'save' in a:
        cur=arm.animation_data.action
        for c in('walk','run',*CLIPS):
            if c!=walk.TITLE: motion.bake(arm,get(c))
        arm.animation_data.action=cur; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H,'townspeople_clips.blend'))
    step=float(opt.get('step',3)); O=os.path.join(H,'_work',opt.get('out','r')); os.makedirs(O,exist_ok=True)
    for n in views:
        sc.camera=cams[n]; t=float(opt.get('from',0)); i=round(t/step)
        while t<walk.N-1e-6:
            at(t); sc.render.filepath=os.path.join(O,f'{n}_{i:03d}.png'); bpy.ops.render.render(write_still=True); t+=step;i+=1
