# LLM-Based SSH Honeypot

An intelligent SSH honeypot powered by a fine-tuned Llama-3 model.

## Features

- SSH server using Paramiko
- Credential logging
- Command logging
- LLM-generated Linux terminal responses
- LoRA/QLoRA fine-tuning
- Evaluation using:
  - Cosine Similarity
  - Jaro-Winkler Similarity
  - Levenshtein Distance

## Datasets

- Cowrie Logs
- MITRE Bash
- NL2Bash
- Linux Man Pages

## Technologies

- Python
- Paramiko
- Hugging Face Transformers
- Llama-3
- LoRA
- QLoRA
- FlashAttention-2
- Google Colab