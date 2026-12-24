#!/bin/bash
# Returns the six smaller jobs of hold12/ to the queue as soon as the mock exam (E350) and the practice-set jobs have started, or when the queue would otherwise run into the later rounds (12-25 01:03). Written with Claude.
cd "$(dirname "$0")"
until ls taken | grep -q "z4qf_finish334p" || ls taken | grep -q "z4x_author348_q35"; do sleep 3; done
for f in hold12/*; do [ -e "$f" ] && mv "$f" q/ && echo "$(date '+%m-%d %H:%M') back in the queue: $(basename $f)"; done
