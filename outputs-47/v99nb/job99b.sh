#!/bin/bash
# The few slower looks that the notebook version of E396 needs and the experiment did not ask: there the pool of examples left out two exact descriptions (240 of 242). Starts when the runs of E396 have ended. Written with Claude.
for N in 02c6e1zzw1bzjhea_zb_qa99g_look396c 02c6e1zzw1bzjhea_zb_qa99h_look396d; do until grep -q "gpuq: $N exit" run214.log; do sleep 5; done; done
unset ASK396 ASK399 SKIP
../v89nb/other89.sh _v99b ../v99nb/try99b.py "test" "think last_line precedent_q35_think precedent_last_line"
