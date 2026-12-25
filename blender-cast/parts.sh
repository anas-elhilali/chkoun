#!/bin/bash
# build the given characters in parallel: ./parts.sh 1 2 3
cd "$(dirname "$0")"; for i in "$@"; do bash r.sh $i "" "" "" "" out/parts/c$i.blend & done; wait
