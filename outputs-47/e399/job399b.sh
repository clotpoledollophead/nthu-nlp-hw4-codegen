#!/bin/bash
# E399, second stage (rules 1 and 2 are passed): the quick comparison sees up to four calls for all test tasks and the labelled tasks with exact descriptions; then the slower look for the comparisons that are newly close. SKIP=_dw: the slower looks that E396 asks at the same time on the other GPU are left to it. Written with Claude.
unset ASK399; export SKIP=_dw
../v89nb/other89.sh _c4b ../e399/src399.py "test style" "with_rules without_rules think last_line"
