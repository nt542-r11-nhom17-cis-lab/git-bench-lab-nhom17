#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 1 ]]; then
    echo 'Usage: GITHUB_REPOSITORY=owner/repo GITHUB_SHA=commit verify-build-attestations.sh DIRECTORY' >&2
    exit 2
fi
: "${GITHUB_REPOSITORY:?repository is required}" "${GITHUB_SHA:?commit is required}"
destination=$1
workflow="$GITHUB_REPOSITORY/.github/workflows/app-build.yml"
flags=(--repo "$GITHUB_REPOSITORY" --signer-workflow "$workflow" \
    --source-ref refs/heads/main --source-digest "$GITHUB_SHA" --deny-self-hosted-runners)
for file in build.info cis-lab.tar cis-lab.cdx.json; do
    gh attestation verify "$destination/$file" "${flags[@]}"
done
gh attestation verify "$destination/cis-lab.tar" "${flags[@]}" \
    --predicate-type https://cyclonedx.org/bom
