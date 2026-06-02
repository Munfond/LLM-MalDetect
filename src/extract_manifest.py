import re
import xml.etree.ElementTree as ET
from pathlib import Path

ANDROID_NS = "{http://schemas.android.com/apk/res/android}"


def extract_manifest(decoded_dir):
    manifest_path = Path(decoded_dir) / "AndroidManifest.xml"
    result = {
        "permissions": [],
        "activities": [],
        "services": [],
        "receivers": [],
        "providers": [],
        "intent_actions": [],
        "package": None
    }

    if not manifest_path.exists():
        return result

    try:
        tree = ET.parse(manifest_path)
        root = tree.getroot()
        result["package"] = root.attrib.get("package")

        for elem in root.iter():
            tag = elem.tag.split("}")[-1]
            name = elem.attrib.get(ANDROID_NS + "name") or elem.attrib.get("name")

            if tag == "uses-permission" and name:
                result["permissions"].append(name.replace("android.permission.", ""))
            elif tag in ["activity", "activity-alias"] and name:
                result["activities"].append(name)
            elif tag == "service" and name:
                result["services"].append(name)
            elif tag == "receiver" and name:
                result["receivers"].append(name)
            elif tag == "provider" and name:
                result["providers"].append(name)
            elif tag == "action" and name:
                result["intent_actions"].append(name)

    except Exception:
        text = manifest_path.read_text(encoding="utf-8", errors="ignore")
        result["permissions"] = sorted(set(re.findall(r"android\.permission\.([A-Z0-9_]+)", text)))

    for k, v in result.items():
        if isinstance(v, list):
            result[k] = sorted(set(v))

    return result
