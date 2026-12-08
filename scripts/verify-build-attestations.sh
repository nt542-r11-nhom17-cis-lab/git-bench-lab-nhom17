#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 1 || $# -gt 2 ]]; then
    echo 'Usage: GITHUB_REPOSITORY=owner/repo GITHUB_SHA=commit verify-build-attestations.sh DIRECTORY [--probe]' >&2
    exit 2
fi
: "${GITHUB_REPOSITORY:?repository is required}" "${GITHUB_SHA:?commit is required}"
[[ $GITHUB_REPOSITORY =~ ^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$ && $GITHUB_SHA =~ ^[0-9a-f]{40}$ ]] || {
    echo 'Expected a GitHub owner/repository and the full lowercase checkout SHA.' >&2
    exit 2
}
destination=$1
source_ref=refs/heads/main
if [[ ${2:-} == --probe ]]; then
    source_ref=refs/heads/work
elif [[ $# == 2 ]]; then
    exit 2
fi
workflow="$GITHUB_REPOSITORY/.github/workflows/app-build.yml"
flags=(--repo "$GITHUB_REPOSITORY" --signer-workflow "$workflow" \
    --source-ref "$source_ref" --source-digest "$GITHUB_SHA" --deny-self-hosted-runners)
for file in build.info cis-lab.tar cis-lab.cdx.json; do
    gh attestation verify "$destination/$file" "${flags[@]}"
done
gh attestation verify "$destination/cis-lab.tar" "${flags[@]}" \
    --predicate-type https://cyclonedx.org/bom

if [[ $source_ref == refs/heads/work ]]; then
    scratch=$(mktemp -d)
    trap 'rm -f -- "$scratch/build.info"; rmdir -- "$scratch"' EXIT
    cp -- "$destination/build.info" "$scratch/build.info"
    printf 'tampered\n' >> "$scratch/build.info"
    if gh attestation verify "$scratch/build.info" "${flags[@]}"; then
        echo 'A modified output passed verification.' >&2
        exit 1
    fi
    if bash "$0" "$destination"; then
        echo 'A work-branch proof passed the main-release policy.' >&2
        exit 1
    fi
    # Recheck after the negatives so transport failures cannot be the sole evidence.
    gh attestation verify "$destination/build.info" "${flags[@]}"
    echo 'Verified work-branch provenance and rejected tampered and wrong-ref inputs.'
fi
