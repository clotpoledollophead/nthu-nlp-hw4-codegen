#!/bin/bash
# E298 and E294 wait until both halves of E292 on the test have started
cd "$(dirname "$0")"; for i in 0 1; do until grep -q "gpuq: 02c6e1zzw1bzjhebz_direct292_test$i on GPU" run214.log; do sleep 3; done; done
mv -v hold5/* q/
