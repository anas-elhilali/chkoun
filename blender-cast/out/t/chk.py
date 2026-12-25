import bpy
for c in bpy.context.scene.collection.children:
    o=c.objects;print('CHK',c.name,len(o),'objs',sum(len(x.data.polygons) for x in o if x.type=='MESH'),'faces','pivot' if any('HEAD' in x.name for x in o) else '-','nomat',[x.name for x in o if x.type=='MESH' and not x.data.materials[0]])
print('CHK mats',len(bpy.data.materials),[m.name for m in bpy.data.materials if m.name[-4:-3]=='.'],'cam',bpy.context.scene.camera.name)
