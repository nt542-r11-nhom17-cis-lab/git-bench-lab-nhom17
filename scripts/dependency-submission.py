"""Convert the verified CycloneDX graph to a GitHub dependency snapshot."""

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path

MANIFESTS = {"pypi": "requirements.lock", "npm": "package-lock.json"}


def snapshot(sbom, repository, sha, ref, run_id):
    root = sbom["metadata"]["component"]["bom-ref"]
    relationships = {row["ref"]: row["dependsOn"] for row in sbom["dependencies"]}
    direct = set(relationships.pop(root))
    manifests = {}
    for component in sbom["components"]:
        purl = component["purl"]
        ecosystem = purl.split(":", 1)[1].split("/", 1)[0]
        name = MANIFESTS[ecosystem]
        manifest = manifests.setdefault(name, {"name": name, "file": {"source_location": name}, "resolved": {}})
        manifest["resolved"][purl] = {
            "package_url": purl,
            "relationship": "direct" if purl in direct else "indirect",
            "scope": "runtime",
            "dependencies": relationships[purl],
        }

    return {
        "version": 0,
        "sha": sha,
        "ref": ref,
        "job": {"correlator": "cis-verified-lockfiles", "id": run_id,
                "html_url": f"https://github.com/{repository}/actions/runs/{run_id}"},
        "detector": {"name": "CIS lab lockfile graph", "version": "1.0.0",
                     "url": f"https://github.com/{repository}"},
        "scanned": datetime.now(timezone.utc).isoformat(),
        "manifests": manifests,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sbom", type=Path)
    args = parser.parse_args()
    project = json.loads(args.sbom.read_text(encoding="utf-8"))
    result = snapshot(project, os.environ["GITHUB_REPOSITORY"], os.environ["GITHUB_SHA"],
                      os.environ["GITHUB_REF"], os.environ["GITHUB_RUN_ID"])
    print(json.dumps(result))
