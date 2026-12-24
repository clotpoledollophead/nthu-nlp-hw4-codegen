#!/bin/bash
# The training of the 2B judge and its thinking test go after every run that can change the next version: they wait in hold13 and return to the queue (same names) once the last run of the second round has started. Written with Claude.
cd "$(dirname "$0")"
until grep -q "gpuq: 02c6e1zzw1bzjhebz_long294_xlab0 on GPU" run214.log; do sleep 5; done
mv hold13/02* q/ && date && echo "returned the 2B jobs to the queue"
