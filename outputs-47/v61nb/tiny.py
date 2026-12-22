"""Tiny random Qwen2 with the real tokenizer, only to exercise the notebook's training/sampling code. Written with Claude."""
import sys
from transformers import AutoConfig, AutoModelForCausalLM, AutoTokenizer
n="Qwen/Qwen2.5-Coder-1.5B-Instruct"
c=AutoConfig.from_pretrained(n); c.hidden_size=64;c.intermediate_size=128;c.num_hidden_layers=2;c.num_attention_heads=4;c.num_key_value_heads=2
c.layer_types=c.layer_types[:2] if getattr(c,"layer_types",None) else None
AutoModelForCausalLM.from_config(c).save_pretrained(sys.argv[1]); AutoTokenizer.from_pretrained(n).save_pretrained(sys.argv[1])
