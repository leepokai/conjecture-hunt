#!/bin/bash
# solve_cube.sh m p r cube dir "flags" timeout [proof]
m=$1; p=$2; r=$3; c=$4; D=$5; flags=$6; TO=$7; PROOF=$8
f=$D/c_${c//,/_}
../.venv/bin/python enc2.py $m $p $r $c $f.cnf $flags > $f.info
s=$(date +%s)
if [ -n "$PROOF" ]; then
  timeout $TO ../ext/kissat/build/kissat -q --no-binary $f.cnf $f.drat > $f.out 2>&1
else
  timeout $TO ../ext/kissat/build/kissat -q $f.cnf > $f.out 2>&1
fi
e=$(date +%s)
echo "$c $(grep '^s ' $f.out | head -1) $((e - s))s" >> $D/results.txt
[ -z "$PROOF" ] && rm -f $f.cnf
true
