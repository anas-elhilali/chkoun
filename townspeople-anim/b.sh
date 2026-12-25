#!/bin/bash
cd "$(dirname "$0")"; "/c/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b --factory-startup --python make.py -- "$@" 2>&1 | grep -v "^Fra\|Saved:\|^Time\|^$\|Blender quit\|^Blender 5"
