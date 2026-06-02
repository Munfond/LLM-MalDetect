import argparse
import json
from pathlib import Path
import pandas as pd
from sklearn.feature_selection import mutual_info_classif
from sklearn.preprocessing import LabelEncoder


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="data/features/feature_table.csv")
    parser.add_argument("--top_k", type=int, default=300)
    parser.add_argument("--output", default="data/features/top_features.json")
    args = parser.parse_args()

    df = pd.read_csv(args.input)
    y = LabelEncoder().fit_transform(df["label"])
    feature_cols = [c for c in df.columns if c not in ["apk_name", "label"]]

    X = df[feature_cols].fillna(0)
    scores = mutual_info_classif(X, y, discrete_features=True, random_state=42)

    ranked = sorted(zip(feature_cols, scores), key=lambda x: x[1], reverse=True)
    top = [{"feature": f, "mi": float(s)} for f, s in ranked[:args.top_k]]

    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(top, f, ensure_ascii=False, indent=2)

    print(f"Saved top {len(top)} features to {args.output}")
    for item in top[:20]:
        print(item)


if __name__ == "__main__":
    main()
