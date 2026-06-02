# LLM-MalDetect

Dự án phát hiện malware Android bằng static analysis + LLM text representation.

## Pipeline

```text
APK
 -> APKTool decode
 -> Extract permissions / API calls / strings
 -> Build feature table
 -> Mutual Information top-k features
 -> Build prompt dataset
 -> Baseline ML
 -> QLoRA fine-tuning trên GPU
```

## Cài đặt

```bash
pip install -r requirements.txt
```

Cài APKTool riêng rồi đảm bảo lệnh `apktool` chạy được trong terminal.

## Chạy pipeline CPU

```bash
python src/apk_decode.py --input data/raw_apk --output data/decoded
python src/extract_all.py --decoded data/decoded --labels data/labels.csv --output data/features/raw_features.jsonl
python src/string_summarizer.py --input data/features/raw_features.jsonl --output data/features/features_with_summary.jsonl
python src/build_feature_table.py --input data/features/raw_features.jsonl --output data/features/feature_table.csv
python src/feature_selection_mi.py --input data/features/feature_table.csv --top_k 300 --output data/features/top_features.json
python src/build_prompt_dataset.py --features data/features/features_with_summary.jsonl --top_features data/features/top_features.json --output data/prompts/dataset.jsonl
python src/train_baseline.py --input data/features/feature_table.csv --model rf
```

## File label

Tạo `data/labels.csv`:

```csv
apk_name,label
sample1,benign
sample2,malicious
```

`apk_name` nên trùng tên folder sau khi decode.
