import argparse
import json
from utils import read_jsonl, write_jsonl


def load_top_features(path):
    with open(path, "r", encoding="utf-8") as f:
        items = json.load(f)
    return [x["feature"] for x in items]


def feature_present(row, feature):
    if ":" not in feature:
        return False
    field, value = feature.split(":", 1)
    return value in set(row.get(field, []) or [])


def build_prompt(row, selected_features):
    active = [f for f in selected_features if feature_present(row, f)]
    active_clean = [
        x.replace("permissions:", "permission:")
         .replace("api_calls:", "api:")
         .replace("sensitive_api_calls:", "sensitive_api:")
         .replace("intent_actions:", "intent:")
        for x in active[:300]
    ]

    summary = row.get("strings_summary")
    if not summary:
        permissions = ", ".join(row.get("permissions", [])[:20])
        apis = ", ".join(row.get("sensitive_api_calls", [])[:20])
        summary = f"The app requests {permissions}. Sensitive APIs include {apis}."

    feature_text = "\n".join("- " + x for x in active_clean)

    prompt = (
        "You are playing a malware label guessing game.\n\n"
        "Android application analysis report:\n\n"
        "Selected static features:\n"
        f"{feature_text}\n\n"
        "Behavior summary from strings and resources:\n"
        f"{summary}\n\n"
        "Task:\n"
        "Guess whether this Android application is malicious or benign.\n\n"
        "Answer only one word: malicious or benign.\n\n"
        "Answer:\n"
    )
    return prompt


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--features", default="data/features/features_with_summary.jsonl")
    parser.add_argument("--top_features", default="data/features/top_features.json")
    parser.add_argument("--output", default="data/prompts/dataset.jsonl")
    args = parser.parse_args()

    selected = load_top_features(args.top_features)
    rows = []

    for row in read_jsonl(args.features):
        if row.get("label") not in ["benign", "malicious"]:
            continue
        rows.append({
            "apk_name": row["apk_name"],
            "prompt": build_prompt(row, selected),
            "completion": row["label"],
            "label": row["label"]
        })

    write_jsonl(args.output, rows)
    print(f"Saved prompt dataset: {args.output}, rows={len(rows)}")


if __name__ == "__main__":
    main()
