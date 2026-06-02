import argparse
from utils import read_jsonl, write_jsonl


def heuristic_summary(row):
    permissions = row.get("permissions", [])
    urls = row.get("urls", [])
    suspicious = row.get("suspicious_terms", [])
    sensitive_api = row.get("sensitive_api_calls", [])

    parts = []
    if permissions:
        parts.append("The app requests permissions such as " + ", ".join(permissions[:10]) + ".")
    if sensitive_api:
        parts.append("It uses sensitive APIs including " + ", ".join(sensitive_api[:10]) + ".")
    if urls:
        parts.append("It communicates with remote URLs/domains found in resources.")
    if suspicious:
        parts.append("Resource strings contain suspicious terms such as " + ", ".join(suspicious) + ".")
    if not parts:
        parts.append("The extracted strings do not clearly describe sensitive behavior.")
    return " ".join(parts)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="data/features/raw_features.jsonl")
    parser.add_argument("--output", default="data/features/features_with_summary.jsonl")
    args = parser.parse_args()

    rows = []
    for row in read_jsonl(args.input):
        row["strings_summary"] = heuristic_summary(row)
        rows.append(row)

    write_jsonl(args.output, rows)
    print(f"Saved summaries to {args.output}")


if __name__ == "__main__":
    main()
