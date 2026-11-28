#!/bin/bash
# check_proofs.sh dir : run drat-trim on every c_*.cnf / c_*.drat pair, log results + sha256 + sizes
D=$1; LOG=$D/proofcheck.txt; : > $LOG
for f in $D/c_*.cnf; do
  b=${f%.cnf}
  res=$(timeout 3600 ../ext/drat-trim/drat-trim $f $b.drat -t 3600 2>&1 | grep -E "^s (VERIFIED|NOT VERIFIED)|^c ERROR" | head -1)
  echo "$(basename $b) | $res | cnf $(shasum -a 256 $f | cut -c1-16) $(stat -f%z $f)B | drat $(shasum -a 256 $b.drat | cut -c1-16) $(stat -f%z $b.drat)B" >> $LOG
done
grep -c "s VERIFIED" $LOG; wc -l < $LOG
