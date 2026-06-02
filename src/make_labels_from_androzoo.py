import argparse
import pandas as pd


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--metadata", required=True, help="AndroZoo CSV metadata")
    parser.add_argument("--output", default="data/labels.csv")
    parser.add_argument("--malicious_threshold", type=int, default=10)
    parser.add_argument("--benign_threshold", type=int, default=0)
    args = parser.parse_args()

    df = pd.read_csv(args.metadata)
    vt_col = None
    for c in df.columns:
        if c.lower() in ["vt_detection", "vt_detections", "positives"]:
            vt_col = c
            break

    if vt_col is None:
        raise ValueError("Không tìm thấy cột VirusTotal detection. Hãy kiểm tra metadata CSV.")

    rows = []
    for _, r in df.iterrows():
        vt = r[vt_col]
        sha = r.get("sha256", r.get("sha256_hash", None))
        if pd.isna(sha):
            continue
        if vt >= args.malicious_threshold:
            label = "malicious"
        elif vt == args.benign_threshold:
            label = "benign"
        else:
            continue
        rows.append({"apk_name": str(sha), "label": label})

    out = pd.DataFrame(rows)
    out.to_csv(args.output, index=False)
    print(out["label"].value_counts())
    print(f"Saved {args.output}")


if __name__ == "__main__":
    main()
