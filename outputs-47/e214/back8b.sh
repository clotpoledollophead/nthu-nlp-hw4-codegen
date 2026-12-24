#!/bin/bash
# replaces back8.sh (12-24 11:41): E296 (descriptions read in a second language) belongs to the second round of new programs and comes back together with E294, E295, E297, E298 and E315c
cd "$(dirname "$0")"; until grep -q "gpuq: 02c6e1zzw1bzjhebz_direct292_xlab2_part92 on GPU" run214.log; do sleep 3; done
mv -v hold8/* q/; echo "$(date '+%m-%d %H:%M') queue: E296 is back" >> ../status.log
