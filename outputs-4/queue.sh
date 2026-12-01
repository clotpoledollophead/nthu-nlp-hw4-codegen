#!/bin/bash
# Queue: version 4 (9B at T=1.0, reusing version 3's 7B answers), then version 5 (call arguments in prompt).
ROOT=/home/S115065538/nthu-nlp-hw4-codegen
$ROOT/outputs-4/run.sh
$ROOT/outputs-5/run.sh
echo "$(date '+%F %T') QUEUE FINISHED"
