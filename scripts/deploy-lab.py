"""Verify and install the source artifact into a fresh lab directory."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import tarfile


MANIFEST = "deployment/lab-manifest.json"


def read_checkout_file(checkout, relative_path):
    path = checkout / relative_path
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Checkout entry must be a regular file: {relative_path}")
    return path.read_bytes()


def verify_and_install(archive, checkout, destination):
    manifest_bytes = read_checkout_file(checkout, MANIFEST)
    manifest = json.loads(manifest_bytes)
    files = manifest["files"]
    if manifest["schema"] != 1 or manifest["python"] != f"{sys.version_info.major}.{sys.version_info.minor}":
        raise ValueError("Unsupported manifest schema or Python version")
    if not isinstance(files, list) or any(
        not isinstance(name, str) or not re.fullmatch(r"[a-zA-Z0-9_.-]+", name) or name in {".", ".."}
        for name in files
    ):
        raise ValueError("Manifest files must be regular filenames in the application root")
    if len(files) != len(set(files)) or manifest["entrypoint"] not in files:
        raise ValueError("Invalid file list or entrypoint")

    verified_files = {}
    expected_files = {name: read_checkout_file(checkout, name) for name in files}
    expected_files[MANIFEST] = manifest_bytes
    with tarfile.open(archive, "r:") as package:
        members = [member.name for member in package.getmembers() if not member.isdir()]
        if sorted(members) != sorted(f"cis-lab/{name}" for name in expected_files):
            raise ValueError("Archive contains unexpected, missing, or duplicate files")
        for name, expected in expected_files.items():
            member = package.getmember(f"cis-lab/{name}")
            if not member.isreg() or member.size != len(expected):
                raise ValueError(f"Unexpected archive entry: {name}")
            with package.extractfile(member) as stream:
                payload = stream.read()
            if payload != expected:
                raise ValueError(f"Archive content does not match the pinned checkout: {name}")
            verified_files[name] = payload

    destination.mkdir(mode=0o700)
    for name, payload in verified_files.items():
        target = destination / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(payload)

    print("Manifest SHA-256:", hashlib.sha256(manifest_bytes).hexdigest())
    print("Verified files:", len(verified_files))
    print("Installed the verified application files")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("checkout", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    verify_and_install(args.archive, args.checkout, args.destination)
