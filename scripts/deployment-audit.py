"""Record reviewed deployment configuration deltas without storing file contents."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess  # nosec B404

PATHS = ("deployment/", "database_config.py")
SHA = re.compile(r"[0-9a-f]{40}")


def git(*args):
    # The argv below contains only local, fixed Git subcommands and literal path arguments.
    return subprocess.check_output(["git", *args])  # nosec B603 B607


def object_hash(revision, path):
    tree = git("ls-tree", "-z", revision, "--", path).split(b"\0")
    if not tree[0]:
        return None
    descriptor, _ = tree[0].split(b"\t", 1)
    if descriptor.split()[1] != b"blob":
        raise ValueError(f"Deployment config is not a regular Git blob: {path}")
    return hashlib.sha256(git("cat-file", "blob", descriptor.split()[2].decode("ascii"))).hexdigest()


def audit(archive, base):
    head = git("rev-parse", "HEAD").decode().strip()
    if not base or base == "0" * 40:
        base = git("rev-parse", "HEAD^").decode().strip()
    if not SHA.fullmatch(base):
        raise ValueError("Deployment base must be a full Git commit SHA")
    if os.environ.get("GITHUB_SHA", head) != head:
        raise ValueError("Deployment evidence does not match the runner checkout")
    config_hash = object_hash(head, "deployment/lab-manifest.json")
    if config_hash is None:
        raise ValueError("Lab deployment configuration missing")
    fields = git("diff", "--no-renames", "--name-status", "-z", base, head, "--", *PATHS).split(b"\0")
    deltas = []
    for status, path in zip(fields[:-1:2], fields[1:-1:2], strict=True):
        name = path.decode()
        deltas.append({"path": name, "status": status.decode(),
                       "before_sha256": object_hash(base, name), "after_sha256": object_hash(head, name)})
    return {
        "scope": "isolated-lab", "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "base_sha": base, "checkout_sha": head, "manifest_sha256": config_hash,
        "archive_sha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
        "actor": os.environ.get("GITHUB_ACTOR"),
        "run_id": os.environ.get("GITHUB_RUN_ID"), "run_attempt": os.environ.get("GITHUB_RUN_ATTEMPT"),
        "changes": deltas,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = audit(args.archive, os.environ.get("DEPLOYMENT_BASE_SHA"))
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: recorded {len(result['changes'])} configuration changes with Git SHA and artifact digests.")
