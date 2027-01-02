#!/bin/bash
# Puts held jobs back when others have started: W and KW after K; the longer-thinking tests (02d, 02e) after the readers. Written with Claude.
cd "$(dirname "$0")"; until [ -e taken/02i_K_orig_q35 ]; do sleep 3; done; mv hold/02g_W_orig_q35 hold/02h_KW_orig_q35 q/
until [ -e taken/02cd_nemo_orig ] && [ -e taken/02ce_r1_orig ] && [ -e taken/02f_twil_orig ]; do sleep 3; done; mv hold/02d_k16_q35 hold/02e_ES16_q35 q/; date +%T
