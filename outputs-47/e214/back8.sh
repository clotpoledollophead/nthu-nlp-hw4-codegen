#!/bin/bash
# E296 (descriptions read in a second language) waits until the practice set's comparisons have started
cd "$(dirname "$0")"; until grep -q "gpuq: 02c6e1zzw1bzjhea_zb_r_z4_prac308_c1 on GPU" run214.log; do sleep 3; done
mv -v hold8/* q/; echo "$(date '+%m-%d %H:%M') queue: E296 is back" >> ../status.log
