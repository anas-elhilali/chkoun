#!/bin/bash
# go.sh "clip clip ..." name [step] : checks for each clip at the same time, then draft front and side sheets, two clips at a time
cd "$(dirname "$0")"; mkdir -p _work
for c in $1; do ./b.sh clip=$c check >_work/$2_$c.txt & done; wait
for v in side front; do ( for c in $1; do ./b.sh clip=$c $v step=${3:-3} res=45 spp=4 out=$2_$c >_work/$2_${c}_$v.log; /c/Users/anasl/anaconda3/python.exe sheet.py _work/$2_$c $v _work/$2_${c}_$v.png ${3:-3} "$c - $v" 200; done ) & done; wait
grep -h "Error" -A3 _work/$2_*.log; for c in $1; do echo "== $c"; grep -v "INTER\|KNEE\|HAND\|sole, worst\|IN THE AIR\|LOOP" _work/$2_$c.txt; done
