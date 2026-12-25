#!/bin/bash
# check.sh name "clips" : every check for each clip, all at the same time
cd "$(dirname "$0")"; for c in $2; do ./b.sh clip=$c check >_work/$1_$c.txt & done; wait
for c in $2; do echo "== $c"; grep "FOOT\|Error\|PARTS\|SHARP\|JOIN\|REACH\|PLANTED" _work/$1_$c.txt | sed 's/ per quarter frame//; s/worst movement of touching sole/slip/'; done
