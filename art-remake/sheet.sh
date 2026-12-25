timeout 40 ../../../work/engine/Godot_v4.8-stable_win64_console.exe --path game --audio-driver Dummy --script ../gait.gd 2>&1 | grep -iE "error|at:" | head
"/c/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b --python-expr "
import bpy,numpy as np
a=[]
for x in ['walk_kid','walk_robe','run_kid','run_robe','walk_front','run_guard']:
    i=bpy.data.images.load(r'$(pwd -W)/shots/'+x+'.png');a.append(np.array(i.pixels[:]).reshape(i.size[1],i.size[0],4)[30:360])
o=np.concatenate([np.concatenate(a[:3][::-1],0),np.concatenate(a[3:][::-1],0)],1);im=bpy.data.images.new('s',o.shape[1],o.shape[0]);im.pixels=o.ravel().tolist();im.filepath_raw=r'$(pwd -W)/shots/gait.png';im.file_format='PNG';im.save()
" 2>&1 | grep -i error
