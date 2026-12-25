# Cast brief
Goal: rebuild the 7 cartoon characters of out/ref.png (2000x711) in Blender, as close to the picture as possible.
out/refA.png (chars 1-3), refB.png (3-5; its x = (px-580)*2), refC.png (5-7; x = (px-1100)*2) are 2x zooms (refA x = px*2, all y = py*2).
- `sculpt.py` = toolkit (READ IT FULLY; shared, DO NOT EDIT). `build.py` = materials, lights, camera, render (DO NOT EDIT). `cast/c1.py` = finished example: copy its style.
- You write ONLY `cast/cN.py` for your characters: `from sculpt import *; import sculpt as S; NAME='N Name'; def build(): ...`. Prefix own materials 'cN '. Scratch images go in out/cN_*.png.
- W(px,py,depth) converts reference pixels to world (100 px = 1 unit; depth + = toward camera, characters face the camera at -Y). Measure positions from the reference and use them directly.
- Render: `bash r.sh N x0,x1,0,711 100 16 out/cN.png` (region in ref px; scale 150-200 with a tight region for face/hand closeups). About 20 s each. Look at the render next to the reference, fix, repeat: silhouette and pose first, then face expression, hands, then trims. Budget about 6-10 renders per character.
Notes:
- Head(nose_px, depth, size, yaw(+ = turned to viewer's right), roll(+ = top of head tips to viewer's left), ...). lidL/lidR=(height, arch), larger = more open; index L = viewer's left. gaze=(x,z). mouth=dict(x,z,w,c,h,t,teeth,both=True for full clenched grin); h<=.05 gives a closed-line mouth. ears=False under scarves. `lash=True` for women. h.strands for brows/moustache, h.shell for hair caps/beards/scarves on the head (off= thickness, region<0 is kept), parent=h.e plus HEAD-LOCAL coordinates for hats, hair, glasses, earrings; h.w2l() converts world to local.
- Garment rings are (py,cx,rx,ry) in px. theta 0 = front, + = viewer's right. ring=hem/belt, strip=theta/py path, across=px/py path on the front, slit=(theta,py_top,gap in radians at hem) for open coats. droop lowers the front hem.
- hand(wrist, d, n, L, thumb, curl...): d = wrist->knuckles, n = palm facing; if the thumb is on the wrong side flip the sign. Hands and forearms must sit in front of (larger depth than) whatever they overlap.
- Every part must touch its body: no floating or intersecting-looking pieces, no gaps at neck, wrists, ankles.
- Felt/clay look: chunky rounded forms, thin neat trims, thin stitches.
- Only use local files; start no other programs, delete nothing, do not use git.
Finish with a short report: what matches, what still differs.
