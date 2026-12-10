#!/usr/bin/env bash
set -euo pipefail
tool=${1:?select trivy or grype}
lock=ci/scan-databases.json
temp=$(mktemp -d "${RUNNER_TEMP:?}/scan-db.XXXXXX")
trap 'rm -rf -- "$temp"' EXIT
if [[ ${GITHUB_EVENT_NAME:-} == schedule ]]; then
  bash scripts/refresh-scan-lock.sh > "$temp/current.json"
  if ! cmp -s "$lock" "$temp/current.json"; then
    echo '::notice::Review the current checksums and update ci/scan-databases.json with scripts/refresh-scan-lock.sh.'
  fi
  lock="$temp/current.json"
fi
download() {
  curl --proto '=https' --proto-redir '=https' -fsSL --retry 3 --max-time 240 "$1" -o "$2"
  printf '%s  %s\n' "${3#sha256:}" "$2" | sha256sum -c --strict
}
case "$tool" in
  trivy)
    registry=https://mirror.gcr.io/v2/aquasec/trivy-db
    manifest=$(jq -er '.trivy.manifest' "$lock")
    layer=$(jq -er '.trivy.layer' "$lock")
    curl --proto '=https' -fsSL --retry 3 -H 'Accept: application/vnd.oci.image.manifest.v1+json' "$registry/manifests/$manifest" -o "$temp/manifest"
    printf '%s  %s\n' "${manifest#sha256:}" "$temp/manifest" | sha256sum -c --strict
    jq -e --arg layer "$layer" '(.layers|length)==1 and .layers[0].digest==$layer' "$temp/manifest" >/dev/null
    download "$registry/blobs/$layer" "$temp/db.tar.gz" "$layer"
    cache="$RUNNER_TEMP/cis-trivy-cache"
    mkdir -p "$cache/db"
    for file in metadata.json trivy.db; do
      tar -xOzf "$temp/db.tar.gz" "$file" > "$cache/db/$file"
      test -s "$cache/db/$file"
    done
    printf 'TRIVY_SKIP_DB_UPDATE=true\nTRIVY_CACHE_DIR=%s\n' "$cache" >> "$GITHUB_ENV"
    echo "Verified Trivy vulnerability DB manifest $manifest and layer $layer before use"
    ;;
  grype)
    file=$(jq -er '.grype.path|select(test("^vulnerability-db_[A-Za-z0-9T:._-]+[.]tar[.]zst$"))' "$lock")
    checksum=$(jq -er '.grype.checksum' "$lock")
    download "https://grype.anchore.io/databases/v6/$file" "$temp/$file" "$checksum"
    export GRYPE_DB_CACHE_DIR="$RUNNER_TEMP/pinned-grype-db" GRYPE_DB_AUTO_UPDATE=false
    grype db import "$temp/$file"
    grype db status
    printf 'GRYPE_DB_CACHE_DIR=%s\nGRYPE_DB_AUTO_UPDATE=false\n' "$GRYPE_DB_CACHE_DIR" >> "$GITHUB_ENV"
    echo "Verified and imported Grype DB $file $checksum before use"
    ;;
  *) exit 2 ;;
esac
