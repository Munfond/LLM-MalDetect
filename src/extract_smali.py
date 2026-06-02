import re
from pathlib import Path
from collections import Counter
from utils import safe_read_text

INVOKE_RE = re.compile(r"invoke-\w+(?:/range)?\s+\{.*?\},\s+L([^;]+);->([^\(]+)\(")

SENSITIVE_HINTS = [
    "SmsManager", "TelephonyManager", "DevicePolicyManager", "Runtime",
    "ProcessBuilder", "Cipher", "SecretKey", "LocationManager",
    "ContentResolver", "ContactsContract", "HttpURLConnection",
    "Socket", "DexClassLoader", "Base64", "AccessibilityService"
]


def extract_api_calls(decoded_dir, max_files=None):
    decoded_dir = Path(decoded_dir)
    calls = []
    sensitive_calls = []
    files = list(decoded_dir.rglob("*.smali"))
    if max_files:
        files = files[:max_files]

    for fp in files:
        text = safe_read_text(fp)
        for cls, method in INVOKE_RE.findall(text):
            cls_dot = cls.replace("/", ".")
            call = f"{cls_dot}.{method}"
            calls.append(call)
            if any(h in call for h in SENSITIVE_HINTS):
                sensitive_calls.append(call)

    counter = Counter(calls)
    sensitive_counter = Counter(sensitive_calls)

    return {
        "api_calls": [x for x, _ in counter.most_common(1000)],
        "sensitive_api_calls": [x for x, _ in sensitive_counter.most_common(300)],
        "num_api_calls": len(calls),
        "num_smali_files": len(files)
    }
