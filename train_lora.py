# ============================================================
# LLM HONEYPOT - COLAB TRAINING NOTEBOOK
# Run each section as a separate cell in Google Colab
# GPU: Runtime → Change runtime type → T4 GPU (free) or A100
# ============================================================

# ============================================================
# CELL 1: Install Dependencies
# ============================================================
# !pip install -q transformers datasets peft trl bitsandbytes accelerate

# ============================================================
# CELL 2: Upload your dataset
# ============================================================
# from google.colab import files
# uploaded = files.upload()   # <-- upload honeypot_dataset.json here
# This will place it in /content/honeypot_dataset.json

# ============================================================
# CELL 3: HuggingFace Login (required for Llama 3 — gated model)
# Get your token from: https://huggingface.co/settings/tokens
# Make sure you've accepted the Llama 3 license at:
# https://huggingface.co/meta-llama/Meta-Llama-3-8B-Instruct
# ============================================================
# from huggingface_hub import login
# login()    # will prompt for your HF token

# ============================================================
# CELL 4: TRAINING
# ============================================================

import torch
import gc
import subprocess
from datasets import load_dataset
from transformers import (
    AutoModelForCausalLM, 
    AutoTokenizer, 
    BitsAndBytesConfig
)
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from trl import SFTTrainer, SFTConfig

# 0. Force clear GPU memory (prevents OOM on cell re-runs)
torch.cuda.empty_cache()
gc.collect()

# 1. Config
MODEL_ID = "meta-llama/Meta-Llama-3-8B-Instruct"
DATASET_FILE = "/content/honeypot_dataset.json"
OUTPUT_DIR = "/content/honeypot_llama3_lora"

print("\n[*] Loading Dataset...")
dataset = load_dataset("json", data_files=DATASET_FILE, split="train")

print("[*] Configuring 4-bit Quantization...")
bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.float16, 
    bnb_4bit_use_double_quant=True,
)

print("[*] Loading Model into GPU... (This takes a minute)")
model = AutoModelForCausalLM.from_pretrained(
    MODEL_ID,
    dtype=torch.float16, 
    quantization_config=bnb_config,
    device_map="auto"
)

tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
tokenizer.pad_token = tokenizer.eos_token
model = prepare_model_for_kbit_training(model)

print("[*] Setting up LoRA Adapters...")
lora_config = LoraConfig(
    r=8, 
    lora_alpha=16, 
    target_modules=["q_proj", "v_proj"], 
    lora_dropout=0.05, 
    bias="none", 
    task_type="CAUSAL_LM"
)
model = get_peft_model(model, lora_config)

print("[*] Initializing Trainer...")
training_args = SFTConfig(
    output_dir=OUTPUT_DIR,
    per_device_train_batch_size=1, 
    gradient_accumulation_steps=4,
    learning_rate=2e-4,
    logging_steps=10,
    max_steps=300, 
    save_steps=100,
    fp16=True, 
    bf16=False,
    optim="paged_adamw_8bit",
    report_to="none",
    gradient_checkpointing=True,
)

def formatting_func(example):
    return f"<|start_header_id|>user<|end_header_id|>\n\n{example['instruction']}\nCommand: {example['input']}<|eot_id|><|start_header_id|>assistant<|end_header_id|>\n\nOutput: {example['output']}<|eot_id|>"

trainer = SFTTrainer(
    model=model,
    train_dataset=dataset,
    processing_class=tokenizer, 
    args=training_args,
    formatting_func=formatting_func,
)

print("\n🚀 Starting Fine-Tuning! 🚀")
trainer.train()

print("\n[*] Saving Model...")
trainer.save_model(OUTPUT_DIR)
tokenizer.save_pretrained(OUTPUT_DIR)
print(f"✅ DONE! Model successfully saved to {OUTPUT_DIR}")

# ============================================================
# CELL 5: Download trained model from Colab to your machine
# ============================================================
# import shutil
# shutil.make_archive("/content/honeypot_model", "zip", OUTPUT_DIR)
# from google.colab import files
# files.download("/content/honeypot_model.zip")
