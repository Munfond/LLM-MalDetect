import argparse
import joblib
import pandas as pd
from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score, f1_score
from sklearn.model_selection import train_test_split
from sklearn.svm import LinearSVC


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="data/features/feature_table.csv")
    parser.add_argument("--model", choices=["rf", "svm"], default="rf")
    parser.add_argument("--output_dir", default="data/models")
    args = parser.parse_args()

    df = pd.read_csv(args.input).dropna(subset=["label"])
    X = df.drop(columns=["apk_name", "label"]).fillna(0)
    y = df["label"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=42
    )

    if args.model == "rf":
        clf = RandomForestClassifier(
            n_estimators=300,
            n_jobs=-1,
            random_state=42,
            class_weight="balanced"
        )
    else:
        clf = LinearSVC(class_weight="balanced", random_state=42)

    clf.fit(X_train, y_train)
    pred = clf.predict(X_test)

    print("Accuracy:", accuracy_score(y_test, pred))
    print("F1 macro:", f1_score(y_test, pred, average="macro"))
    print(classification_report(y_test, pred))
    print("Confusion matrix:")
    print(confusion_matrix(y_test, pred))

    Path(args.output_dir).mkdir(parents=True, exist_ok=True)
    out = Path(args.output_dir) / f"baseline_{args.model}.joblib"
    joblib.dump({"model": clf, "columns": list(X.columns)}, out)
    print(f"Saved model to {out}")


if __name__ == "__main__":
    main()
