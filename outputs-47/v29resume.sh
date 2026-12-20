#!/bin/bash
# V29: start the Q91 prompt-screening workers only after reproduce (E190) and all six V30 workers have finished.
O=/home/S115065538/nthu-nlp-hw4-codegen/outputs-47
until grep -q "REPRO END" $O/status.log && [ $(grep -c "V30 GPU. slot . END" $O/status.log) -ge 6 ]; do sleep 120; done
echo "$(date -Is) V29 resuming Q91 prompt workers after V30" >> $O/status.log
cd $O; nohup bash queue91_contract.sh 0 >> queue91.nohup.log 2>&1 &
nohup bash queue91_contract.sh 1 >> queue91.nohup.log 2>&1 &
wait
