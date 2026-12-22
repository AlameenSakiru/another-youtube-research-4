#!/bin/bash
# sheets.sh <video> <film-slug> [frames per quarter]  -> A.jpg / B.jpg previews, four processes
cd "$(dirname "$0")"; export NUMBA_NUM_THREADS=1; S=$TILT_WORK/$2; N=${3:-16}; mkdir -p $S
D=$(python3 -c "import make,sys; F=[f for f in make.load('$1') if f.slug=='$2'][0]; F.timeline; print(int(F.dur*10))" 2>/dev/null)
for i in 0 1 2 3; do python3 make.py $1 sheet film=$2 $EXTRA out=$S/s$i.jpg n=$N cols=${COLS_:-4} w=${W_:-480} t0=$(python3 -c "print($i*$D/40+0.6)") t1=$(python3 -c "print(($i+1)*$D/40)") 2>&1 | grep -v -i font | grep -v "^sheet" | tail -4 & done; wait
python3 -c "
import cv2,numpy as np
S='$S/'; a=[cv2.imread(S+f's{i}.jpg') for i in range(4)]
for n,p in (('A',a[:2]),('B',a[2:])): cv2.imwrite(S+n+'.jpg',cv2.resize(np.vstack(p),None,fx=.78,fy=.78,interpolation=cv2.INTER_AREA))"
