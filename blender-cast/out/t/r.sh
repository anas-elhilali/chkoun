#!/bin/bash
# usage: ./r.sh ids region scale samples out [blend]
cd "$(dirname "$0")"
"/c/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b --python build.py -- "$@" 2>&1 | grep -v "^Fra\|^$\|Deprec\|use_nodes\|BlenderMCP\|^Blender\|^Time\|Fra:\|Sample" | tail -25
