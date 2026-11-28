#!/bin/bash
# long-shot search for a rank-25 scheme of <2,4,4> over F2 (best known 26)
cd "$(dirname "$0")"
for seed in 101 102 103 104; do
  ./flipgraph 2 4 4 25 ${1:-7200} $seed ${2:-20000000} > runs/244_seed$seed.out 2> runs/244_seed$seed.err &
done
wait
grep -h best_rank runs/244_seed*.out
