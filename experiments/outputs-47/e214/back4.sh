#!/bin/bash
# the jobs for the short descriptions, the small judges and the rule choice wait in hold4/ until the last experiment for the exact descriptions has started, then they go back under the same names
cd "$(dirname "$0")"; until grep -q "gpuq: 02c6e1zzw1bzjhebz_long294_xlab0 on GPU" run214.log; do sleep 3; done
mv -v hold4/* q/; echo "$(date '+%m-%d %H:%M') queue: the held jobs (E311, E308, LoRA, E307, E240, E284, E291) are back" >> ../status.log
