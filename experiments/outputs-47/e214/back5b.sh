#!/bin/bash
# replaces back5.sh (12-24 11:39): the slower sources of programs (E298, E294 in hold5/; E315c, E297, E295 in hold9/) wait until the comparisons with the first sources (part92) have started, then they go back under the same names
cd "$(dirname "$0")"; until grep -q "gpuq: 02c6e1zzw1bzjhebz_direct292_xlab2_part92 on GPU" run214.log; do sleep 3; done
mv -v hold5/* hold9/* q/; echo "$(date '+%m-%d %H:%M') queue: E298, E294, E315c, E297 and E295 are back" >> ../status.log
