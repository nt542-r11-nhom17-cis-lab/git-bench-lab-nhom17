"""Verify the exact wheel and npm package artifacts from the application locks."""

import argparse
from email import policy as email_policy
from email.parser import BytesParser
from pathlib import Path
import subprocess  # nosec B404
from tempfile import TemporaryDirectory
from urllib.parse import quote
from zipfile import ZipFile

# This module name contains a hyphen because it is also a standalone CLI.
from importlib import import_module

deps = import_module("dependency-inventory")

LEGACY_LICENSES = {
    "Apache Software License": "Apache-2.0",
    "BSD-3-Clause": "BSD-3-Clause",
    "MIT License": "MIT",
    "Mozilla Public License 2.0 (MPL 2.0)": "MPL-2.0",
}


def wheel_metadata(wheel):
    with ZipFile(wheel) as archive:
        candidates = [name for name in archive.namelist() if name.endswith(".dist-info/METADATA")]
        if len(candidates) != 1:
            raise ValueError(f"{wheel.name}: expected exactly one METADATA entry")
        return BytesParser(policy=email_policy.default).parsebytes(archive.read(candidates[0]))


def require_license(name, license_id, allowed):
    if license_id not in allowed:
        raise ValueError(f"{name}: license is missing or requires human review: {license_id!r}")
    print(f"{name}: {license_id}", flush=True)


def verify_pypi(wheel, name, version, publisher, verifier, offline):
    path = "/".join(quote(part, safe="") for part in (name, version, wheel.name))
    with TemporaryDirectory() as scratch:
        provenance = Path(scratch) / "provenance.json"
        provenance.write_bytes(deps.fetch("pypi.org", f"/integrity/{path}/provenance"))
        args = [str(verifier), "verify", "pypi", "--repository", publisher,
                "--provenance-file", str(provenance), str(wheel)]
        if offline:
            args.append("--offline")
        # The verifier is a local executable from the CI tool lock and receives explicit argv.
        subprocess.run(args, check=True)  # nosec B603


def check_wheels(directory, policy, verifier, offline=False):
    expected = {name: info["version"] for name, info in policy["python"].items()}
    seen = {}
    for wheel in sorted(directory.glob("*.whl")):
        metadata = wheel_metadata(wheel)
        name = deps.normalize(metadata["Name"])
        if name in seen or expected.get(name) != metadata["Version"]:
            raise ValueError(f"Unexpected or duplicate wheel {wheel.name}")
        seen[name] = metadata["Version"]
        if verifier:
            publisher = policy["python"][name]["publisher"]
            verify_pypi(wheel, name, seen[name], publisher, verifier, offline)
        else:
            license_id = metadata.get("License-Expression") or metadata.get("License", "").strip()
            if not license_id:
                classifiers = [
                    classifier.rsplit(" :: ", 1)[-1]
                    for classifier in metadata.get_all("Classifier", [])
                    if classifier.startswith("License :: OSI Approved :: ")
                ]
                if len(classifiers) == 1:
                    license_id = LEGACY_LICENSES.get(classifiers[0])
            require_license(f"pypi/{name}", license_id, policy["allowed_licenses"])
    if expected != seen:
        raise ValueError(f"Missing PyPI wheels: {sorted(expected.keys() - seen.keys())}")


def check_npm(directory, policy):
    for path, name, version in deps.npm_packages():
        package = deps.read_json(directory / path / "package.json")
        if package.get("name") != name or package.get("version") != version:
            raise ValueError(f"Installed npm package differs from lock entry: {path}")
        license_id = package.get("license")
        if not isinstance(license_id, str):
            raise ValueError(f"npm/{name}: expected an SPDX license identifier")
        require_license(f"npm/{name}", license_id, policy["allowed_licenses"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    inputs = parser.add_mutually_exclusive_group(required=True)
    inputs.add_argument("--python-wheels", type=Path)
    inputs.add_argument("--npm-root", type=Path)
    parser.add_argument("--attestations-tool", type=Path)
    parser.add_argument("--offline-trust-root", action="store_true",
                        help="Verify with Sigstore's bundled trusted root")
    args = parser.parse_args()
    if args.attestations_tool and not args.python_wheels:
        parser.error("--attestations-tool requires --python-wheels")
    approved = deps.read_json(deps.POLICY)
    list(deps.inventory(approved))
    if args.python_wheels:
        check_wheels(args.python_wheels, approved, args.attestations_tool, args.offline_trust_root)
    else:
        check_npm(args.npm_root, approved)
