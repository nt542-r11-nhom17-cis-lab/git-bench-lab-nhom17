#!/usr/bin/env bash
# Emit an immutable snapshot lock from the two official database indices.
set -euo pipefail
temp=$(mktemp -d)
trap 'rm -rf -- "$temp"' EXIT
curl -fsSL --retry 3 https://grype.anchore.io/databases/v6/latest.json -o "$temp/grype"
curl -fsSL --retry 3 -H 'Accept: application/vnd.oci.image.manifest.v1+json' \
  https://mirror.gcr.io/v2/aquasec/trivy-db/manifests/2 -o "$temp/trivy"
manifest=$(sha256sum "$temp/trivy" | cut -d' ' -f1)
jq -ne --arg manifest "sha256:$manifest" --slurpfile trivy "$temp/trivy" --slurpfile grype "$temp/grype" '
  $trivy[0] as $t | $grype[0] as $g |
  select($t.schemaVersion == 2 and ($t.layers|length) == 1 and
    ($t.layers[0].digest|test("^sha256:[a-f0-9]{64}$")) and
    $g.status == "active" and ($g.path|test("^vulnerability-db_[A-Za-z0-9T:._-]+[.]tar[.]zst$")) and
    ($g.checksum|test("^sha256:[a-f0-9]{64}$"))) |
  {trivy:{manifest:$manifest,layer:$t.layers[0].digest},grype:{path:$g.path,checksum:$g.checksum}}'
