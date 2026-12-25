#!/bin/bash
# ./m.sh N "rest,walk:0,run:8" "front,side" out/x.png [keep]   (keep = only render again, no rebuild)
cd "$(dirname "$0")"; "/c/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b --factory-startup --python make.py -- "$@" 2>&1 | grep -v "^Fra\|Saved:\|^Time\|^$\|Blender quit\|^Blender 5\|Deprec\|use_nodes\|^Info"
