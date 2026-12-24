#!/bin/bash
# The judge with precedents (E338) goes first on the practice set, because the rule for the short descriptions depends on it: the extra programs (E359) and the author questions (E333) wait in hold15/ until it has started, then they return to the queue (12-25 04:00). Written with Claude.
cd "$(dirname "$0")"
until ls taken | grep -q "z4qb_prec338p" || [ $(ls q | grep -c "zb_q\|zb_r") = 0 ]; do sleep 2; done
for f in hold15/*; do [ -e "$f" ] && mv "$f" q/ && echo "$(date '+%m-%d %H:%M') back in the queue: $(basename $f)"; done
