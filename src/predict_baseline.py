import argparse
import joblib
import pandas as pd


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="data/models/baseline_rf.joblib")
    parser.add_argument("--input", default="data/features/feature_table.csv")
    args = parser.parse_args()

    bundle = joblib.load(args.model)
    clf = bundle["model"]
    columns = bundle["columns"]

    df = pd.read_csv(args.input)
    X = df.reindex(columns=columns).fillna(0)
    pred = clf.predict(X)

    for apk, label in zip(df["apk_name"], pred):
        print(f"{apk}: {label}")


if __name__ == "__main__":
    main()
