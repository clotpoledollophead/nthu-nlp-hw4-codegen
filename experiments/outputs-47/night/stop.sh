#!/bin/bash
# At 07:00 on 12-27: no new GPU jobs, and the jobs that the two queue loops are running are stopped (only processes below these two loops, which this project started). Written with Claude.
cd "$(dirname "$0")/.." || exit 1; Q0=905966; Q1=905970
descendants() { for c in $(pgrep -P $1); do descendants $c; echo $c; done; }
while [ "$(date +%m%d%H%M)" -lt 12270700 ]; do sleep 5; done
touch e214/stopq; P=$(descendants $Q0; descendants $Q1); [ -n "$P" ] && kill -TERM $P 2> /dev/null
echo "$(date '+%m-%d %H:%M') night: 07:00, queue stopped; jobs not started: $(ls e214/q | tr '\n' ' ')" | tee -a night/loop.log >> status.log
