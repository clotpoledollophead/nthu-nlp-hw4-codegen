#!/bin/bash
# V92, early round: builds the notebook source (file $1) with every source of programs that is there so far. Base: 37 rules, results by hand that a program reproduces (E306, E325, E327).
# E328's two sources (types first; neutral names and C++) only when both are complete; anchor7b (E329) only if its strength was chosen and the test programs exist; the new judge text (E326) only if the file e326/passed exists (its gates are decided by hand). Written with Claude.
cd "$(dirname "$0")" || exit 1; P="names7b cpp7b"; B=cache/nb89_src_mend.py
[ -s ../e328/out_types.jsonl ] && [ -s ../e328/out_namescpp.jsonl ] && P="$P types7b namescpp7b"
s=$(cat ../e329/strength.txt 2> /dev/null); [ -n "$s" ] && [ -s ../e329/out_test.$s.jsonl ] && P="$P anchor7b"
[ -e ../e326/passed ] && { python3 var26.py $B cache/nb89_src_mendfacts.py || exit 1; B=cache/nb89_src_mendfacts.py; }
echo "base $B, parts: $P"; ../../.venv5/bin/python var17.py $B ${1:-cache/nb92_src_v.py} $P
