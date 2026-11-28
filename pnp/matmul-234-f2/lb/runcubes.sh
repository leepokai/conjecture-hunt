#!/bin/bash
# usage: runcubes.sh m p r nmax tag "encoder flags" jobs timeout [proof]
m=$1; p=$2; r=$3; nmax=$4; tag=$5; flags=$6; J=${7:-8}; TO=${8:-3600}; PROOF=$9
D=runs/$tag; mkdir -p $D; rm -f $D/results.txt
python3 cubes.py $r $nmax > $D/cubes.txt
xargs -P $J -I{} ./solve_cube.sh $m $p $r {} $D "$flags" $TO $PROOF < $D/cubes.txt
