# Chạy file này trên Kaggle/RunPod có GPU.
# Input cần có: data/prompts/dataset.jsonl

import json
from datasets import Dataset
from transformers import AutoModelForCausalLM, AutoTokenizer, TrainingArguments
from peft import LoraConfig
from trl import SFTTrainer

MODEL_NAME = "Qwen/Qwen2.5-7B-Instruct"
DATA_PATH = "/kaggle/input/llm-maldetect/dataset.jsonl"

rows = []
with open(DATA_PATH, "r", encoding="utf-8") as f:
    for line in f:
        r = json.loads(line)
        text = r["prompt"] + r["completion"]
        rows.append({"text": text})

dataset = Dataset.from_list(rows).train_test_split(test_size=0.1, seed=42)

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME, trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    MODEL_NAME,
    load_in_4bit=True,
    device_map="auto",
    trust_remote_code=True
)

lora_config = LoraConfig(
    r=16,
    lora_alpha=32,
    lora_dropout=0.1,
    bias="none",
    task_type="CAUSAL_LM",
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj"]
)

args = TrainingArguments(
    output_dir="./llm-maldetect-qwen-lora",
    per_device_train_batch_size=1,
    gradient_accumulation_steps=8,
    learning_rate=2e-4,
    num_train_epochs=3,
    logging_steps=10,
    save_steps=200,
    eval_steps=200,
    evaluation_strategy="steps",
    fp16=True,
    report_to="none"
)

trainer = SFTTrainer(
    model=model,
    tokenizer=tokenizer,
    train_dataset=dataset["train"],
    eval_dataset=dataset["test"],
    dataset_text_field="text",
    max_seq_length=2048,
    peft_config=lora_config,
    args=args
)

trainer.train()
trainer.save_model("./llm-maldetect-qwen-lora-final")
