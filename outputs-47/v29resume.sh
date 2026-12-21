#!/bin/bash
# V29: start the Q91 prompt-screening workers only after reproduce (E190) and all V30 workers have finished.
# 12-20: waits for chain31.sh (V31 -> V32 grid -> V32, the REPRODUCE.md method) to end; v30pipe.sh was replaced by V31.
# 12-20 17:50: exact-line match: a 13:42 status note containing the marker text started Q91 early.
# 12-20 12:50: V30 b4/b8 runs went OOM at 3 workers/GPU; reruns at 1 worker/GPU (slot 4) add 2 more END lines -> wait for 8.
O=/home/S115065538/nthu-nlp-hw4-codegen/outputs-47
until grep -q "REPRO END" $O/status.log && grep -qE "^[0-9T:+-]+ CHAIN31 END$" $O/status.log && [ $(grep -c "V30 GPU. slot . END" $O/status.log) -ge 8 ]; do sleep 120; done
echo "$(date -Is) V29 resuming Q91 prompt workers after V30" >> $O/status.log
cd $O; nohup bash queue91_contract.sh 0 >> queue91.nohup.log 2>&1 &
nohup bash queue91_contract.sh 1 >> queue91.nohup.log 2>&1 &
wait
