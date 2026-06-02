import argparse
import csv
from pathlib import Path
from tqdm import tqdm

from extract_manifest import extract_manifest
from extract_smali import extract_api_calls
from extract_resources import extract_resource_strings
from utils import write_jsonl


def load_labels(path):
    labels = {}
    if not path or not Path(path).exists():
        return labels
    with open(path, "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            labels[row["apk_name"]] = row["label"]
    return labels


def infer_label(path):
    parts = set(Path(path).parts)
    if "benign" in parts:
        return "benign"
    if "malware" in parts or "malicious" in parts:
        return "malicious"
    return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--decoded", default="data/decoded")
    parser.add_argument("--labels", default="data/labels.csv")
    parser.add_argument("--output", default="data/features/raw_features.jsonl")
    parser.add_argument("--max_strings", type=int, default=500)
    args = parser.parse_args()

    labels = load_labels(args.labels)
    decoded_dirs = [
        p for p in Path(args.decoded).rglob("*")
        if p.is_dir() and (p / "AndroidManifest.xml").exists()
    ]

    rows = []
    for d in tqdm(decoded_dirs):
        apk_name = d.name
        label = labels.get(apk_name) or infer_label(d)

        manifest = extract_manifest(d)
        smali = extract_api_calls(d)
        resources = extract_resource_strings(d, max_strings=args.max_strings)

        rows.append({
            "apk_name": apk_name,
            "decoded_dir": str(d),
            "label": label,
            **manifest,
            **smali,
            **resources
        })

    write_jsonl(args.output, rows)
    print(f"Saved {len(rows)} rows to {args.output}")


if __name__ == "__main__":
    main()
