"""Partition compound meshes using their original, unscaled Blender coordinates."""
from collections import defaultdict
import numpy as np

COMPOUNDS = ("library_lab_low_table","cafe_tea_table","cafe_floor_rugs","floor_lecture_games_mats","reception_desk","games_foosball","library_bookcase","library_wallshelf","library_table","library_lab_desk",
    "library_lab_trolley","library_lab_stacks","library_lab_spread","library_lab_cart",
    "library_lab_bench","library_lab_hood","cafe_table","cafe_btable","cafe_long_table",
    "cafe_display","cafe_cakestand","cafe_cups","cafe_bar_bits","lecture_games_wall_stuff",
    "lecture_games_side_stuff","lecture_games_umpire","lecture_games_board_extras",
    "court_score_table","lab_glass","lab_sink","lab_plain","lab_side_cabinet")


def pieces(points, ix):
    # Weld duplicate face normals at the same corner before finding connected shells.
    owner = {}
    parents = list(range(len(points)))
    def root(i):
        while parents[i] != i:
            parents[i] = parents[parents[i]]
            i = parents[i]
        return i
    for i, v in enumerate(np.round(points, 5)):
        parents[i] = owner.setdefault(tuple(v), i)
    for a,b,c in ix.reshape(-1,3).tolist():
        a = root(a)
        parents[root(b)] = parents[root(c)] = a
    groups = defaultdict(list)
    for i in ix.tolist():
        groups[root(i)].append(i)
    for group in groups.values():
        yield np.array(group, dtype=ix.dtype)


def label(n, mat, pts):
    lo, hi = pts.min(0), pts.max(0)
    x,h,z = map(float,(lo+hi)*.5)
    w,height,d = hi-lo
    xy = round(x,2),round(z,2)
    atom = xy + (round(h,3),)
    if n=="library_lab_low_table" and not mat.startswith("wood"):return "accessory",atom
    if n=="cafe_tea_table" and mat not in ("gold","brass","wood"):return "glass",xy
    if n=="cafe_floor_rugs":return "rug",int(x>-30),int(z>16.7)
    if n.startswith("floor_library_lab_rug"):return "rug"
    if n=="floor_lecture_games_mats":return "mat",int(x>33.6)
    if n=="games_foosball" and x>33.5:return "second"
    if n=="reception_desk":
        if mat=="dark":return "monitor",int(x>15)
        if mat in ("glow","lamp_green","brass"):return "lamp"
        if mat=="paper":return "paper"
    if n.startswith(("library_bookcase","library_wallshelf","library_lab_trolley")):
        if not mat.startswith("wood") and mat!="dark":
            if n.startswith("library_bookcase") and h>1.76:return "top book",xy
            return "book",atom
    elif n.startswith("library_table"):
        if mat in ("glow","lamp_green","brass"):return "lamp"
        if mat=="maroon" or mat=="paper" and z>0:return "atlas"
        if not mat.startswith("wood"):return "book",atom
    elif n=="library_lab_desk":
        if mat in ("dark","screen"):return "screen"
        if mat=="grey_light":return "keyboard"
        if mat in ("lamp_green","glow","brass"):return "bell" if x<.3 else "lamp"
        if mat in ("red","blue","teal","mustard","green"):return "book",atom
    elif n.startswith("library_lab_stacks"):return "book",atom
    elif n=="library_lab_spread_front" and x>.47:return mat
    elif n=="library_lab_cart":
        if mat in ("maroon","navy","green"):return "book",atom
        if lo[1]>.83 and mat!="white" and abs(x)<.48:return "model" if x<.15 else "flask"
    elif n.startswith(("cafe_table","cafe_btable","cafe_long_table")) and not n.endswith("_pot"):
        if mat in ("white","glass_blue","bread"):return "dish",xy
    elif n.startswith("cafe_cups"):return "cup",atom
    elif n.endswith("_tray"):
        if mat not in ("gold","brass"):return "glass",xy
    elif n.startswith("cafe_cakestand") and h>.23:return "pastry",xy
    elif n.startswith("cafe_display") and mat not in ("brass","wood_dark","glass") and w<.3:
        return "pastry",round(x/.225),round(z/.27)
    elif n=="cafe_bar_bits":return "till" if z>2 else ("jar",xy)
    elif n=="lecture_games_board_extras" and h<1.5:return "chalk",xy
    elif n=="lecture_games_wall_stuff":
        if h<.8 and w<.2:return "ball",xy
        if 32.8<x<34.45 and mat in ("black","red","wood_light"):return "bat",round(x,2),int(h>1.8)
    elif n=="lecture_games_side_stuff":
        if x>35:return "cooler"
        if mat!="wood":return "trophy",round(z,1)
    elif n=="lecture_games_umpire" and h>.77:return "score",round(x,2)
    elif n=="court_score_table" and h>.789:return "desk accessory",round(x,2)
    elif n.startswith(("lab_glass","lab_side_cabinet_L")) and lo[1]>.942:
        if mat in ("white","library_lab_chrome") and (w>.25 or height>.5):return
        if z<-.07:return "test tubes" if mat=="wood_light" else ("tube",xy)
        return "vessel",round(x,2),int(h>1.36)+int(h>1.75)
    elif n in ("lab_plain","lab_side_cabinet_R") and lo[1]>.942:
        return "equipment",int(x>-.2)+int(x>.45)
    elif n.startswith("lab_sink") or n=="lab_side_cabinet_R2":
        if lo[1]>.942 and abs(x)>.45:return "glass",xy
    elif n=="library_lab_hood" and lo[1]>.965 and ("liq_" in mat or mat in ("library_lab_clear","white")) and w<.4:
        return "vessel",xy
    elif n.startswith("library_lab_bench"):
        if "_racks_" in n and z<-.13:return "flask",xy
        if "_burner_" in n and abs(x)>.16 and "library_lab_" in mat:return "beaker",xy
        if "_chem_" in n and h<.36 and mat in ("library_lab_clear","library_lab_liq_pink"):return "flask"
        if "_notes_" in n and mat=="blue":return "pen"
        if "_slides_" in n and mat!="wood_light":return "slide",round(x,2)
        if "_racks_" in n and abs(z)<.02 and mat!="wood_light":return "tube",xy
    return None


def split(n, mat, points, ix):
    if not n.startswith(COMPOUNDS+("floor_library_lab_rug",)) and not n.endswith("_tray"):
        yield None,ix
        return
    groups=defaultdict(list)
    for part in pieces(points,ix):
        groups[label(n,mat,points[part])].append(part)
    for key, group in groups.items():
        yield key,np.concatenate(group)
