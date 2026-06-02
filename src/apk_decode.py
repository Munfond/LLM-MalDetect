import argparse
import subprocess
from pathlib import Path
from tqdm import tqdm
import json


def iter_apks(input_dir):
    return list(Path(input_dir).rglob("*.apk"))


def decode_apk(apk_path, output_root, apktool="apktool", force=False):
    apk_path = Path(apk_path)
    label = apk_path.parent.name if apk_path.parent.name in ["benign", "malware"] else "unknown"
    out_dir = Path(output_root) / label / apk_path.stem

    if out_dir.exists() and not force:
        return True, str(out_dir), "exists"

    out_dir.parent.mkdir(parents=True, exist_ok=True)
    cmd = [apktool, "d", str(apk_path), "-o", str(out_dir), "-f"]

    try:
        p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=180)
        if p.returncode == 0:
            return True, str(out_dir), "decoded"
        return False, str(out_dir), p.stderr[-800:]
    except Exception as e:
        return False, str(out_dir), str(e)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="data/raw_apk")
    parser.add_argument("--output", default="data/decoded")
    parser.add_argument("--apktool", default="apktool")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    apks = iter_apks(args.input)
    print(f"Found {len(apks)} APK files")

    logs = []
    for apk in tqdm(apks):
        ok, out, msg = decode_apk(apk, args.output, args.apktool, args.force)
        logs.append({"apk": str(apk), "ok": ok, "output": out, "message": msg})

    log_path = Path(args.output) / "decode_log.jsonl"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with open(log_path, "w", encoding="utf-8") as f:
        for row in logs:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"Saved log to {log_path}")


if __name__ == "__main__":
    main()
