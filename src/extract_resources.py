import re
from pathlib import Path
from bs4 import BeautifulSoup
from utils import safe_read_text

URL_RE = re.compile(r"https?://[^\s\"'<>]+", re.I)
IP_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
EMAIL_RE = re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+")

SUSPICIOUS_WORDS = [
    "sms", "send", "password", "bank", "token", "verify", "otp",
    "root", "su", "shell", "install", "download", "encrypt",
    "decrypt", "payload", "admin", "accessibility", "contact"
]


def clean_string(s):
    s = re.sub(r"\s+", " ", str(s)).strip()
    if len(s) < 3:
        return None
    if len(s) > 300:
        s = s[:300]
    return s


def extract_strings_from_xml(path):
    text = safe_read_text(path)
    out = []
    try:
        soup = BeautifulSoup(text, "xml")
        for tag in soup.find_all(["string", "item"]):
            val = clean_string(tag.get_text(" ", strip=True))
            if val:
                out.append(val)
    except Exception:
        pass
    return out


def extract_resource_strings(decoded_dir, max_strings=500):
    decoded_dir = Path(decoded_dir)
    strings = []

    for fp in decoded_dir.rglob("*"):
        if not fp.is_file():
            continue

        suffix = fp.suffix.lower()
        if suffix in [".xml", ".txt", ".json", ".html", ".js", ".properties"]:
            if suffix == ".xml":
                strings.extend(extract_strings_from_xml(fp))
            else:
                text = safe_read_text(fp, max_bytes=500_000)
                for line in text.splitlines():
                    val = clean_string(line)
                    if val:
                        strings.append(val)

    seen = set()
    unique = []
    for s in strings:
        if s not in seen:
            seen.add(s)
            unique.append(s)
        if len(unique) >= max_strings:
            break

    joined = "\n".join(unique)
    urls = sorted(set(URL_RE.findall(joined)))
    ips = sorted(set(IP_RE.findall(joined)))
    emails = sorted(set(EMAIL_RE.findall(joined)))

    lower = joined.lower()
    suspicious_terms = sorted({w for w in SUSPICIOUS_WORDS if w in lower})

    return {
        "strings": unique,
        "urls": urls[:100],
        "ips": ips[:100],
        "emails": emails[:50],
        "suspicious_terms": suspicious_terms,
        "num_strings": len(unique)
    }
