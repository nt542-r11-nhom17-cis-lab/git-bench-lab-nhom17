"""Read machine-readable copyright declarations for packages missed by Trivy."""
import hashlib
import json
from pathlib import Path
import re
import sys

root = Path(sys.argv[1])
inputs = json.loads((root / "inputs.json").read_text())
detected = set()
for result in json.loads((root / "ubuntu-licenses.json").read_text()).get("Results", []):
    detected.update(item["PkgName"].split(":")[0] for item in result.get("Licenses", [])
                    if item.get("PkgName") and item.get("Name"))
for package in sorted(set(inputs["installed_package_names"]) - detected):
    path = Path("usr/share/doc") / package / "copyright"
    source = root / "ubuntu" / path
    data = source.read_bytes() if source.is_file() else b""
    labels = sorted(set(re.findall(r"^License:[ \t]*(\S[^\r\n]*)", data.decode(errors="replace"), re.M)))
    print("CI_DEBIAN_COPYRIGHT", json.dumps({
        "package": package, "source": str(path), "sha256": hashlib.sha256(data).hexdigest() if data else None,
        "declared_labels": labels, "needs_review": not labels,
    }, sort_keys=True))
