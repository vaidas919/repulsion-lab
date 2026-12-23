#!/bin/sh
# P17: record one world, read its lineage tree with lineage.py, keep only the numbers.
# Usage: sh p17_world.sh SIZE SEED OUTDIR
set -e
N=$1; S=$2; OUT=$3; LAB=$(dirname "$0")
W=$OUT/w_${N}_${S}.bin
/tmp/k$N -s $S -t 1000 -v 0.07 -z 0 -g 0.5 -w -D 1000 -2 0.07 -k 2 -e 10 -f $W > /dev/null
python3 $LAB/lineage.py $W $N > $OUT/r_${N}_${S}.txt
rm -f $W
