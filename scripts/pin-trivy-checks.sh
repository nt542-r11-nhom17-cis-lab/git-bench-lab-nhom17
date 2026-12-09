#!/usr/bin/env bash
set -euo pipefail

lock=ci/trivy-checks.json
repository=ghcr.io/aquasecurity/trivy-checks
api=https://ghcr.io/v2/aquasecurity/trivy-checks
version=$(jq -er '.version' "$lock")
manifest=$(jq -er '.manifest | select(test("^sha256:[a-f0-9]{64}$"))' "$lock")
layer=$(jq -er '.layer | select(test("^sha256:[a-f0-9]{64}$"))' "$lock")
media=application/vnd.oci.image.manifest.v1+json
temp=$(mktemp -d "${RUNNER_TEMP:?}/trivy-checks.XXXXXX")
trap 'rm -rf -- "$temp"' EXIT

token=$(curl --proto '=https' --fail --silent --show-error --retry 2 --max-time 30 --get \
  --data-urlencode 'service=ghcr.io' --data-urlencode 'scope=repository:aquasecurity/trivy-checks:pull' \
  https://ghcr.io/token | jq -er '.token')

curl --proto '=https' --fail --silent --show-error --retry 2 --max-time 45 \
  -H "Authorization: Bearer $token" -H "Accept: $media" \
  --output "$temp/manifest.json" "$api/manifests/$manifest"
printf '%s  %s\n' "${manifest#sha256:}" "$temp/manifest.json" | sha256sum --check --strict
jq -e --arg version "$version" --arg layer "$layer" '
  .annotations["org.opencontainers.image.version"] == $version and
  (.layers | length == 1) and .layers[0].digest == $layer and
  .layers[0].mediaType == "application/vnd.cncf.openpolicyagent.layer.v1.tar+gzip"
' "$temp/manifest.json" >/dev/null

curl --proto '=https' --proto-redir '=https' --fail --silent --show-error --location --retry 2 --max-time 60 \
  -H "Authorization: Bearer $token" --output "$temp/rules.tar.gz" "$api/blobs/$layer"
printf '%s  %s\n' "${layer#sha256:}" "$temp/rules.tar.gz" | sha256sum --check --strict
printf 'TRIVY_CHECKS_BUNDLE_REPOSITORY=%s@%s\n' "$repository" "$manifest" >> "${GITHUB_ENV:?}"
printf 'Verified Trivy checks version %s, manifest %s and rule layer %s before scan\n' "$version" "$manifest" "$layer"

if [[ ${GITHUB_EVENT_NAME:-} == schedule ]]; then
  if curl --proto '=https' --fail --silent --show-error --retry 2 --max-time 30 \
    -H "Authorization: Bearer $token" -H "Accept: $media" \
    --output "$temp/latest.json" "$api/manifests/2"; then
    read -r latest _ < <(sha256sum "$temp/latest.json")
    if [[ sha256:$latest != "$manifest" ]]; then
      printf '::notice::The upstream Trivy rules digest is sha256:%s. Review a lock update in a PR.\n' "$latest"
    fi
  else
    printf '::warning::Could not check for a newer Trivy rules bundle.\n'
  fi
fi
