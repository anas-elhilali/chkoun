#!/bin/bash
# usage: bash part.sh <area> <view[,view]>   -> draft renders in _work/<view>.png, walk check. Max 2 builds run at once; others wait.
cd "$(dirname "$0")"
export CAMPUS_TEX="$(cygpath -m "$PWD")/_work/tex_$1"
while :; do
  for s in 1 2; do if mkdir "_work/slot$s" 2>/dev/null; then slot="_work/slot$s"; break 2; fi; done
  sleep 2
done
trap 'rmdir "$slot"' EXIT
"/c/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b --factory-startup --python build_map.py -- --parts "$1" --check --draft --render "$2" 2>&1 | grep -E "Error|Traceback|File |PART|WALK|STATS|RENDERED|GPU|line" | tail -30
