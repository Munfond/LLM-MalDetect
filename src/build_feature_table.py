import argparse
from collections import Counter
import pandas as pd
from utils import read_jsonl


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="data/features/raw_features.jsonl")
    parser.add_argument("--output", default="data/features/feature_table.csv")
    parser.add_argument("--max_features", type=int, default=5000)
    args = parser.parse_args()

    rows = list(read_jsonl(args.input))
    vocab_counter = Counter()

    feature_fields = [
        "permissions",
        "api_calls",
        "sensitive_api_calls",
        "intent_actions",
        "suspicious_terms",
        "urls",
        "ips"
    ]

    for row in rows:
        for field in feature_fields:
            for x in row.get(field, []) or []:
                vocab_counter[f"{field}:{x}"] += 1

    vocab = [x for x, _ in vocab_counter.most_common(args.max_features)]

    table = []
    for row in rows:
        item = {
            "apk_name": row["apk_name"],
            "label": row.get("label")
        }

        features = set()
        for field in feature_fields:
            for x in row.get(field, []) or []:
                features.add(f"{field}:{x}")

        for feat in vocab:
            item[feat] = 1 if feat in features else 0

        item["num_strings"] = row.get("num_strings", 0)
        item["num_api_calls"] = row.get("num_api_calls", 0)
        item["num_smali_files"] = row.get("num_smali_files", 0)

        table.append(item)

    df = pd.DataFrame(table)
    df = df.dropna(subset=["label"])
    df.to_csv(args.output, index=False)
    print(f"Saved table: {args.output}")
    print(df["label"].value_counts())


if __name__ == "__main__":
    main()
