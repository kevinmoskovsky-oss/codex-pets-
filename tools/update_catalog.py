"""Sync the installable plugin and its catalog metadata from codex_pet.py."""
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "codex_pet.py"
PLUGIN = ROOT / "plugins" / "codex_pet" / "codex_pet.plugin"
INDEX = ROOT / "extera-plugins.json"


def main():
    payload = SOURCE.read_bytes().replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    source_text = payload.decode("utf-8")
    version_match = re.search(r'^__version__ = "([^"]+)"$', source_text, re.MULTILINE)
    if version_match is None:
        raise SystemExit("Could not find __version__ in codex_pet.py")
    version = version_match.group(1)

    catalog = json.loads(INDEX.read_text(encoding="utf-8"))
    entry = next((item for item in catalog.get("plugins", []) if item.get("id") == "codex_pet"), None)
    if entry is None:
        raise SystemExit("Could not find codex_pet entry in extera-plugins.json")

    PLUGIN.write_bytes(payload)
    entry["version"] = version
    entry["size"] = len(payload)
    entry["sha256"] = hashlib.sha256(payload).hexdigest()
    entry["updated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    catalog["version"] = version
    INDEX.write_bytes((json.dumps(catalog, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    print(f"Synced {PLUGIN.relative_to(ROOT)} ({len(payload)} bytes, SHA-256 {entry['sha256']})")


if __name__ == "__main__":
    main()
