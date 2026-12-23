#!/bin/sh
# P18: record one 8D world at fluctuation G, read its layout with time_axis.py, keep only the numbers.
# Usage: sh p18_world.sh G SEED OUTDIR
set -e
G=$1; S=$2; OUT=$3; LAB=$(dirname "$0")
W=$OUT/w_${G}_${S}.bin
/tmp/k8d -s $S -t 6000 -v 0.07 -g $G -D 1000 -e 100 -f $W > /dev/null
python3 $LAB/time_axis.py $W > $OUT/r_${G}_${S}.txt
rm -f $W
