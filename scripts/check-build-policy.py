"""Verify the repository-controlled dependency pins and workflow action allowlist."""

from importlib import import_module
from pathlib import Path
import re

import yaml

deps = import_module("dependency-inventory")
RUNNER_GUARD = "step-security/harden-runner@"
HTTPS_ENDPOINT = re.compile(r"(?:[a-z0-9-]+\.)+[a-z0-9-]+:443")


def actions(value):
    if isinstance(value, dict):
        if "uses" in value:
            yield value["uses"]
        for child in value.values():
            yield from actions(child)
    elif isinstance(value, list):
        for child in value:
            yield from actions(child)


def check_policy():
    tooling = sorted(Path("ci").glob("*.in"))
    if not tooling:
        raise ValueError("No CI tool manifests found")
    for manifest in tooling:
        pinned = deps.python_pins(manifest)
        resolved = deps.python_pins(manifest.with_suffix(".lock"), require_hashes=True)
        if not pinned or not pinned.items() <= resolved.items():
            raise ValueError(f"CI tool inputs do not match the hashed lock for {manifest}")

    configuration = deps.read_json("docs/github-actions-allowlist.json")
    allowed = set(configuration["patterns_allowed"])
    sources = sorted(Path(".github/workflows").glob("*.yml"))
    guarded_jobs = 0
    for path in sources:
        workflow = yaml.safe_load(path.read_text(encoding="utf-8"))
        for job_id, job in workflow["jobs"].items():
            if job.get("uses") == "./.github/workflows/sign-ci-outputs.yml":
                # The local callee is checked in the same revision and scanned below.
                if not Path(".github/workflows/sign-ci-outputs.yml").is_file():
                    raise ValueError("Missing CI artifact signing workflow")
                continue
            steps = job.get("steps", [])
            first = steps[0] if steps else {}
            guard = first.get("uses", "")
            config = first.get("with", {})
            if (
                not guard.startswith(RUNNER_GUARD)
                or guard not in allowed
                or config.get("egress-policy") != "block"
                or config.get("disable-telemetry") is not True
                or "if" in first
                or first.get("continue-on-error", False)
            ):
                raise ValueError(f"{path}:{job_id}: missing required first-step egress block")
            endpoints = config.get("allowed-endpoints", "").split()
            if not endpoints or len(endpoints) != len(set(endpoints)) or any(
                HTTPS_ENDPOINT.fullmatch(endpoint) is None for endpoint in endpoints
            ):
                raise ValueError(f"{path}:{job_id}: expected a non-empty list of distinct HTTPS host:port entries")
            guarded_jobs += 1
        for ref in actions(workflow):
            if ref == "./.github/workflows/sign-ci-outputs.yml":
                continue
            if not re.fullmatch(r"[\w.-]+/[\w./-]+@[0-9a-f]{40}", ref):
                raise ValueError(f"{path}: unpinned GitHub Action {ref}")
            if not ref.startswith(("actions/", "github/")) and ref not in allowed:
                raise ValueError(f"{path}: {ref} missing from the reviewed allowlist")
    dockerfile = Path("Dockerfile").read_text(encoding="utf-8")
    image_refs = re.findall(r"^FROM\s+(\S+)", dockerfile, re.IGNORECASE | re.MULTILINE)
    if not image_refs or any(not re.fullmatch(r"[^@\s]+@sha256:[0-9a-f]{64}", image) for image in image_refs):
        raise ValueError("The lab Dockerfile must use a digest-pinned base image")
    print(f"Validated pins for {len(tooling)} CI lockfiles, {len(sources)} workflows and the lab base image")
    print(f"Runner network policy: {guarded_jobs} jobs enforce egress block")


if __name__ == "__main__":
    check_policy()
