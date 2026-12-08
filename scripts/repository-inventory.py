"""Summarize branch age and public forks from the inventory workflow."""

from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import sys


def collect(source):
    metadata = json.loads((source / "repository.json").read_text(encoding="utf-8"))
    expected = json.loads(Path(".github/public-repository-inventory.json").read_text(encoding="utf-8"))
    if metadata["owner"]["login"].casefold() != expected["organization"].casefold():
        raise ValueError("Repository owner does not match the reviewed inventory")
    organization = json.loads((source / "organization.json").read_text(encoding="utf-8"))
    open_pr_branches = set(json.loads((source / "open-pr-branches.json").read_text(encoding="utf-8")))
    protected_branches = set(json.loads((source / "protected-branches.json").read_text(encoding="utf-8")))
    observed = {record["full_name"]: record["visibility"] for record in organization}
    if observed.get(metadata["full_name"]) != metadata["visibility"]:
        raise ValueError("Target repository missing or inconsistent in the public organization snapshot")
    visibility_changes = [
        {"repository": name, "expected": expected["repositories"].get(name),
         "observed": observed.get(name, "not publicly visible")}
        for name in sorted(expected["repositories"].keys() | observed.keys())
        if expected["repositories"].get(name) != observed.get(name)
    ]
    for change in visibility_changes:
        print("::warning title=Public repository inventory diverged::" + json.dumps(change))
    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(days=90)
    branches = []
    for line in (source / "branches.tsv").read_text(encoding="utf-8").splitlines():
        name, updated = line.split("\t")
        if name != "HEAD":
            stale = datetime.fromisoformat(updated) <= cutoff
            review_candidate = stale and name not in (
                protected_branches | open_pr_branches | {metadata["default_branch"]}
            )
            branches.append({
                "name": name,
                "last_commit": updated,
                "stale": stale,
                "protected": name in protected_branches,
                "open_pull_request": name in open_pr_branches,
                "requires_owner_review": review_candidate,
            })
    if metadata["default_branch"] not in {branch["name"] for branch in branches}:
        raise ValueError("The default branch is missing from the inventory")

    fork_snapshots = json.loads((source / "organization-forks.json").read_text(encoding="utf-8"))
    fork_pages_by_repo = {entry["repository"]: entry["pages"] for entry in fork_snapshots}
    if len(fork_pages_by_repo) != len(fork_snapshots) or fork_pages_by_repo.keys() != observed.keys():
        raise ValueError("Fork snapshots must cover each repository in the public inventory exactly once")
    forks_by_repo = {}
    for record in organization:
        name = record["full_name"]
        pages = fork_pages_by_repo[name]
        public = sorted({fork["full_name"] for page in pages for fork in page if not fork["private"]})
        reported = record["forks_count"]
        matches = len(public) == reported
        if not matches:
            print(f"::warning title=Fork inventory mismatch::Review the reported fork count for {name}")
        forks_by_repo[name] = {
            "fork_count": reported,
            "public_forks": public,
            "fork_count_matches_public_list": matches,
        }
    inactive_repositories = sorted(
        record["full_name"] for record in organization
        if not record["archived"] and (not record.get("pushed_at") or datetime.fromisoformat(record["pushed_at"]) <= cutoff)
    )
    return {
        "repository": metadata["full_name"],
        "checked_at": now.isoformat(),
        "visibility": metadata["visibility"],
        "default_branch": metadata["default_branch"],
        "branches": branches,
        "organization_public_repositories": organization,
        "visibility_drift": visibility_changes,
        "inactive_public_repositories_for_review": inactive_repositories,
        "organization_public_forks": forks_by_repo,
        **forks_by_repo[metadata["full_name"]],
    }


if __name__ == "__main__":
    inventory = collect(Path(sys.argv[1]))
    Path("repository-inventory.json").write_text(json.dumps(inventory, indent=2) + "\n", encoding="utf-8")
    print("Branches checked:", len(inventory["branches"]))
    print("Branches with no commits for at least 90 days:", sum(branch["stale"] for branch in inventory["branches"]))
    print("Unprotected stale branches without open PR:", sum(branch["requires_owner_review"] for branch in inventory["branches"]))
    print("Public organization repositories:", len(inventory["organization_public_repositories"]))
    print("Visibility drift entries:", len(inventory["visibility_drift"]))
    print("Repositories with fork snapshots:", len(inventory["organization_public_forks"]))
    print("Target repository fork count:", inventory["fork_count"])
