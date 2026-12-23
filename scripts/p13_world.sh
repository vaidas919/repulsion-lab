#!/bin/sh
# P13: record one world, measure rise and fall with mirror.py, keep only the numbers.
# Usage: sh p12_world.sh SIZE CONFIG SEED OUTDIR      CONFIG: coupled | apart
set -e
N=$1; CFG=$2; S=$3; OUT=$4; LAB=$(dirname "$0")
case $CFG in
  coupled) FL="-k 2" ;;
  apart)   FL="-k 0 -n" ;;
esac
W=$OUT/w_${N}_${CFG}_${S}.bin
/tmp/k$N -s $S -t 6000 -v 0.07 -z 0 -g 0.5 -w -D 1000 -2 0.07 $FL -e 10 -f $W > /dev/null
python3 $LAB/mirror.py $W $N 2>/dev/null > $OUT/r_${N}_${CFG}_${S}.txt
rm -f $W
