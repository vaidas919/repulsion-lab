#!/bin/sh
# P11: record one world, measure it with the existing scripts, keep only the numbers.
# Usage: p11_world.sh SIZE CONFIG SEED OUTDIR      CONFIG: coupled | nested | apart
set -e
N=$1; CFG=$2; S=$3; OUT=$4; LAB=$(dirname "$0")
case $CFG in
  coupled) FL="-k 2" ;;
  nested)  FL="-k 2 -H" ;;
  apart)   FL="-k 0 -n" ;;
esac
W=$OUT/w_${N}_${CFG}_${S}.bin
/tmp/k$N -s $S -t 6000 -v 0.07 -z 0 -g 0.5 -w -D 1000 -2 0.07 $FL -e 10 -f $W > /dev/null
R=$OUT/r_${N}_${CFG}_${S}.txt
python3 $LAB/crystal.py $W $N 2>/dev/null | grep -v "^ " > $R
if [ $CFG = apart ]; then python3 $LAB/crossover.py $W $N 2>/dev/null | grep -v "^ " >> $R
else python3 $LAB/aligned.py $W $N 2>/dev/null | grep -v "^ " >> $R; fi
rm -f $W
