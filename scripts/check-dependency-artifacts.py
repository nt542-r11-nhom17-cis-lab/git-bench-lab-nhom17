"""Verify locked application artifacts and inventory CI wheel licenses."""

import argparse
import hashlib
import json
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
CI_LICENSE_APPROVALS = Path(".github/ci-wheel-license-approvals.json")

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


def sbom_filename(name):
    lower = name.lower()
    return lower.endswith((".spdx", ".spdx.json", ".spdx.xml", ".cdx.json", ".cdx.xml")) or lower in {
        "bom.json", "sbom.json", "sbom.xml",
    }


def wheel_supplier_evidence(wheel, name, version, publisher, verified):
    with ZipFile(wheel) as archive:
        files = sorted(entry.filename for entry in archive.infolist() if not entry.is_dir()
                       and (".dist-info/sboms/" in entry.filename or sbom_filename(Path(entry.filename).name)))
    return {"ecosystem": "pypi", "name": name, "version": version, "artifact": wheel.name,
            "wheel_sha256": hashlib.sha256(wheel.read_bytes()).hexdigest(), "publisher": publisher,
            "wheel_publish_attestation_verified": bool(verified), "embedded_sbom_candidates": files}


def npm_supplier_evidence(root, name, version):
    package_metadata = deps.package_metadata("npm", name, version)["versions"][version]["dist"]
    paths = [path for path in root.iterdir() if path.is_file() and sbom_filename(path.name)]
    for folder in (root / "sbom", root / "sboms"):
        if folder.is_dir() and not folder.is_symlink():
            paths.extend(path for path in folder.iterdir() if path.is_file() and sbom_filename(path.name))
    return {"ecosystem": "npm", "name": name, "version": version, "tarball_integrity": package_metadata["integrity"],
            "registry_signature_count": len(package_metadata.get("signatures", [])),
            "publisher_attestation_advertised_in_dist": bool(package_metadata.get("attestations")),
            "embedded_sbom_candidates": sorted(path.relative_to(root).as_posix() for path in paths)}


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


def verify_wheel_graph(metadata_by_package, expected):
    from packaging.requirements import Requirement

    direct = deps.python_pins("requirements.txt")
    locked_edges = set(deps.python_dependency_edges(Path("requirements.lock"), direct))
    wheel_edges = set()
    for name, metadata in metadata_by_package.items():
        for value in metadata.get_all("Requires-Dist", []):
            requirement = Requirement(value)
            if requirement.marker and not requirement.marker.evaluate({"extra": ""}):
                continue
            child = deps.normalize(requirement.name)
            version = expected.get(child)
            if requirement.url or version is None or version not in requirement.specifier:
                raise ValueError(f"Resolved wheel dependency disagrees with the lock: {name} -> {child}")
            wheel_edges.add((name, child))
    if wheel_edges != locked_edges:
        raise ValueError(f"Wheel and lock dependency edges differ: {sorted(wheel_edges ^ locked_edges)}")
    return sorted(wheel_edges)


def verify_locked_wheels(directory, lock):
    expected = deps.python_requirements(lock, require_hashes=True)
    seen = set()
    for wheel in sorted(directory.glob("*.whl")):
        metadata = wheel_metadata(wheel)
        name = deps.normalize(metadata["Name"])
        version = metadata["Version"]
        if name in seen or name not in expected or expected[name][0] != version:
            raise ValueError(f"Unexpected or duplicate wheel {wheel.name}")
        wheel_sha256 = hashlib.sha256(wheel.read_bytes()).hexdigest()
        if wheel_sha256 not in expected[name][1]:
            raise ValueError(f"Wheel SHA-256 does not match the lock: {wheel.name}")
        seen.add(name)
        yield wheel, name, version, metadata, wheel_sha256
    if expected.keys() != seen:
        raise ValueError(f"Missing PyPI wheels: {sorted(expected.keys() - seen)}")


def wheel_license(metadata):
    license_id = metadata.get("License-Expression") or metadata.get("License", "").strip()
    if not license_id:
        classifiers = [
            classifier.rsplit(" :: ", 1)[-1]
            for classifier in metadata.get_all("Classifier", [])
            if classifier.startswith("License :: OSI Approved :: ")
        ]
        if len(classifiers) == 1:
            license_id = LEGACY_LICENSES.get(classifiers[0])
    return license_id


def check_wheels(directory, policy, verifier, offline=False, inventory=False, check_graph=False):
    seen = {}
    metadata_by_package = {}
    records = []
    for wheel, name, version, metadata, _ in verify_locked_wheels(directory, "requirements.lock"):
        seen[name] = version
        metadata_by_package[name] = metadata
        if verifier:
            publisher = policy["python"][name]["publisher"]
            verify_pypi(wheel, name, version, publisher, verifier, offline)
        else:
            require_license(f"pypi/{name}", wheel_license(metadata), policy["allowed_licenses"])
        if inventory:
            records.append(wheel_supplier_evidence(wheel, name, version, policy["python"][name]["publisher"], verifier))
    if check_graph:
        edges = verify_wheel_graph(metadata_by_package, seen)
        print(f"Verified {len(edges)} runtime dependency edges against hashed wheel metadata.")
        for record in records:
            record["wheel_requires_dist_verified"] = [child for parent, child in edges if parent == record["name"]]
    return records


def review_ci_wheel_licenses(directory, allowed, approvals=None):
    approvals = approvals or {}
    if approvals:
        release_packages = deps.python_pins("requirements.lock", require_hashes=True) | deps.python_pins("requirements.txt")
        overlap = approvals.keys() & release_packages.keys()
        if overlap:
            raise ValueError(f"CI-only wheel approval requires separate release review for {sorted(overlap)}")

    locks = sorted(Path("ci").glob("*.lock"))
    if not locks:
        raise ValueError("No CI wheel locks found")
    total = 0
    review = 0
    owner_approved = 0
    for lock in locks:
        for wheel, name, version, metadata, wheel_sha256 in verify_locked_wheels(directory / lock.stem, lock):
            declared = wheel_license(metadata)
            if name in approvals:
                approval = approvals[name]
                if (version, wheel.name, wheel_sha256) != (approval["version"], approval["filename"], approval["sha256"]):
                    raise ValueError(f"{lock.name}: {name}=={version} does not match the Owner-approved CI wheel. Review the new wheel before use.")
                result = f"Owner-approved CI wheel as {approval['license']}"
                owner_approved += 1
            elif declared in allowed:
                result = "matches allowlist"
            else:
                result = "requires license review"
                review += 1
            # Fold legacy license text into a single log line.
            license_label = " ".join(str(declared or "undeclared").split())[:160]
            print(f"{lock.name}: {name}=={version}: {license_label} ({result})")
            total += 1
    print(f"CI wheel license inventory: {total} locked entries scanned, {review} require review.")
    print(f"Owner-approved CI wheel entries: {owner_approved}.")
    return total, review


def check_npm(directory, policy, inventory=False):
    records = []
    for path, name, version in deps.npm_packages():
        package = deps.read_json(directory / path / "package.json")
        if package.get("name") != name or package.get("version") != version:
            raise ValueError(f"Installed npm package differs from lock entry: {path}")
        license_id = package.get("license")
        if not isinstance(license_id, str):
            raise ValueError(f"npm/{name}: expected an SPDX license identifier")
        require_license(f"npm/{name}", license_id, policy["allowed_licenses"])
        if inventory:
            records.append(npm_supplier_evidence(directory / path, name, version))
    return records


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    inputs = parser.add_mutually_exclusive_group(required=True)
    inputs.add_argument("--python-wheels", type=Path)
    inputs.add_argument("--npm-root", type=Path)
    inputs.add_argument("--ci-wheel-root", type=Path, help="Report license implications for each hashed CI wheel")
    parser.add_argument("--attestations-tool", type=Path)
    parser.add_argument("--offline-trust-root", action="store_true",
                        help="Verify with Sigstore's bundled trusted root")
    parser.add_argument("--check-wheel-graph", action="store_true", help="Compare active wheel dependencies with the Python lock graph")
    parser.add_argument("--supplier-evidence", type=Path, help="Record embedded SBOM candidates and registry evidence")
    args = parser.parse_args()
    if args.ci_wheel_root and args.supplier_evidence:
        parser.error("--supplier-evidence is only supported for application dependencies")
    if args.attestations_tool and not args.python_wheels:
        parser.error("--attestations-tool requires --python-wheels")
    if args.check_wheel_graph and not args.python_wheels:
        parser.error("--check-wheel-graph requires --python-wheels")
    if args.supplier_evidence and args.python_wheels and not args.attestations_tool:
        parser.error("PyPI evidence requires --attestations-tool")
    approved = deps.read_json(deps.POLICY)
    if args.ci_wheel_root:
        review_ci_wheel_licenses(args.ci_wheel_root, approved["allowed_licenses"], deps.read_json(CI_LICENSE_APPROVALS))
        raise SystemExit(0)
    list(deps.inventory(approved))
    if args.python_wheels:
        records = check_wheels(args.python_wheels, approved, args.attestations_tool, args.offline_trust_root,
                               args.supplier_evidence is not None, args.check_wheel_graph)
    else:
        records = check_npm(args.npm_root, approved, args.supplier_evidence is not None)
    if args.supplier_evidence:
        args.supplier_evidence.write_text(json.dumps({
            "scope": "locked artifacts inspected by this job",
            "embedded_sbom_signature_status": "not_verified_by_this_inventory",
            "packages": records,
        }, indent=2) + "\n", encoding="utf-8")
        matches = sum(bool(record["embedded_sbom_candidates"]) for record in records)
        print(f"Supplier evidence: {matches}/{len(records)} packages contain embedded SBOM candidates.")
