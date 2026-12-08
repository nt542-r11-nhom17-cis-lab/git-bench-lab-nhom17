"""Bind the lab source archive and its internal SBOM to a pinned checkout."""

from argparse import ArgumentParser
import hashlib
from importlib import import_module
import json
from pathlib import Path
import re


deploy = import_module("deploy-lab")
deps = import_module("dependency-inventory")
BUILD_FILES = ("build.info", "cis-lab.tar", "cis-lab.cdx.json")


def verify_outputs(directory, commit):
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("Expected the full checkout SHA")
    verified = deploy.verify_archive(directory / "cis-lab.tar", Path.cwd(), commit)
    if not {"package.json", "requirements.lock", "package-lock.json"} <= verified.keys():
        raise ValueError("The archive must include the application manifest and SBOM lockfiles")
    version = json.loads(verified["package.json"])["version"]
    if (directory / "build.info").read_bytes() != f"Build version {version}\n".encode():
        raise ValueError("Build metadata does not match the pinned application version")
    expected = deps.sbom_document(sorted(deps.inventory(deps.read_json(deps.POLICY))))
    if deps.read_json(directory / "cis-lab.cdx.json") != expected:
        raise ValueError("SBOM components or dependency edges do not match the pinned checkout")
    return {
        "scope": "repository-generated evidence for the isolated lab",
        "supplier_attestations_verified": False,
        "commit": commit,
        "sha256": {name: hashlib.sha256((directory / name).read_bytes()).hexdigest() for name in BUILD_FILES},
        "components": len(expected["components"]),
    }


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--commit", required=True)
    args = parser.parse_args()
    print(json.dumps(verify_outputs(args.directory, args.commit), indent=2))
