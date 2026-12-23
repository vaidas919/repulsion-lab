#!/bin/sh
# P19: one 8D world with no fluctuation of its own, fed from outside; read its layout and its births.
# Usage: sh p19_world.sh KIND SEED OUTDIR      KIND: real (feed.f32) | shuffled (feed_shuffled.f32)
set -e
K=$1; S=$2; OUT=$3; LAB=$(dirname "$0")
if [ "$K" = real ]; then F=$OUT/feed.f32; else F=$OUT/feed_shuffled.f32; fi
W=$OUT/w_${K}_${S}.bin
/tmp/k8f -s $S -t 6000 -v 0.07 -g 0 -D 1000 -F $F -e 100 -f $W > /dev/null
python3 $LAB/time_axis.py $W > $OUT/r_${K}_${S}.txt
python3 -c "
import numpy as np, sys
d=np.fromfile('$W',np.float32).reshape(-1,4**8+1); a=d[:,1:]>=0
b=np.zeros(len(d)); b[1:]=(a[1:]&~a[:-1]).sum(1); np.save('$OUT/births_${K}_${S}.npy',b)"
rm -f $W
