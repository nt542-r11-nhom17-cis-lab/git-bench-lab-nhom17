"""Summarize branch age and public forks from the inventory workflow."""

from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import sys


def collect(source):
    metadata = json.loads((source / "repository.json").read_text(encoding="utf-8"))
    fork_pages = json.loads((source / "forks.json").read_text(encoding="utf-8"))
    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(days=90)
    branches = []
    for line in (source / "branches.tsv").read_text(encoding="utf-8").splitlines():
        name, updated = line.split("\t")
        if name != "HEAD":
            branches.append({
                "name": name,
                "last_commit": updated,
                "stale": datetime.fromisoformat(updated) <= cutoff,
            })
    if metadata["default_branch"] not in {branch["name"] for branch in branches}:
        raise ValueError("The default branch is missing from the inventory")

    return {
        "repository": metadata["full_name"],
        "checked_at": now.isoformat(),
        "visibility": metadata["visibility"],
        "default_branch": metadata["default_branch"],
        "branches": branches,
        "fork_count": metadata["forks_count"],
        "public_forks": [fork["full_name"] for page in fork_pages for fork in page if not fork["private"]],
    }


if __name__ == "__main__":
    inventory = collect(Path(sys.argv[1]))
    Path("repository-inventory.json").write_text(json.dumps(inventory, indent=2) + "\n", encoding="utf-8")
    print("Branches checked:", len(inventory["branches"]))
    print("Branches with no commits for at least 90 days:", sum(branch["stale"] for branch in inventory["branches"]))
    print("Fork count:", inventory["fork_count"])
