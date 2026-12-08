#!/usr/bin/env bash
set -euo pipefail

destination=${1:?output directory is required}
mkdir -p -- "$destination"
python3 -c 'import json, sys; from pathlib import Path; version = json.loads(Path("package.json").read_bytes())["version"]; sys.stdout.buffer.write(f"Build version {version}\n".encode())' \
    > "$destination/build.info"
git -c core.autocrlf=false -c core.eol=lf -c tar.umask=0022 \
    archive --format=tar --prefix=cis-lab/ HEAD -- \
    database_config.py requirements.txt requirements.lock package.json package-lock.json deployment/lab-manifest.json \
    > "$destination/cis-lab.tar"
python3 scripts/dependency-inventory.py --sbom "$destination/cis-lab.cdx.json"
sha256sum "$destination"/{build.info,cis-lab.tar,cis-lab.cdx.json}
