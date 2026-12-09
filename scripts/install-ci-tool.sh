#!/usr/bin/env bash
set -euo pipefail

tool=${1:?Specify a tool from ci/tool-archives.tsv}
[[ ${RUNNER_OS:-} == Linux && ${RUNNER_ARCH:-} == X64 ]] || {
  printf 'The CI tool archive lock supports Linux x64 runners only.\n' >&2
  exit 1
}

lock_file="$(dirname -- "${BASH_SOURCE[0]}")/../ci/tool-archives.tsv"
record=$(awk -F '\t' -v tool="$tool" '$1 == tool { print; found++ } END { if (found != 1) exit 1 }' "$lock_file") || {
  printf 'Expected one locked archive for %s.\n' "$tool" >&2
  exit 1
}
IFS=$'\t' read -r name version url digest strip binary extra <<< "$record"
if [[ ! $name =~ ^[a-z][a-z0-9-]*$ || ! $version =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ||
      ! $url =~ ^https://(github\.com|nodejs\.org)/[a-zA-Z0-9._/-]+$ ||
      ! $digest =~ ^[0-9a-f]{64}$ || ! $strip =~ ^[01]$ ||
      ! $binary =~ ^(bin/)?[a-z][a-z0-9.-]*$ || -n $extra ]]; then
  printf 'Invalid locked archive for %s.\n' "$tool" >&2
  exit 1
fi

download=$(mktemp "${RUNNER_TEMP:?}/$name-archive.XXXXXX")
trap 'rm -f -- "$download"' EXIT
curl --fail --silent --show-error --location --retry 3 \
  --proto '=https' --proto-redir '=https' --output "$download" "$url"
printf '%s  %s\n' "$digest" "$download" | sha256sum --check --strict
install_dir=$(mktemp -d "$RUNNER_TEMP/$name-install.XXXXXX")
tar -xf "$download" -C "$install_dir" --strip-components="$strip"
test -x "$install_dir/$binary"
if [[ $name == python ]]; then
  # The GitHub Linux build links to the libpython shipped in the verified archive.
  python_libs="$install_dir/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
  actual=$(LD_LIBRARY_PATH="$python_libs" "$install_dir/$binary" --version)
  if [[ $actual != "Python $version" ]]; then
    printf 'Expected Python %s, found %s\n' "$version" "$actual" >&2
    exit 1
  fi
  ln -sfn "${binary##*/}" "$install_dir/bin/python"
  ln -sfn "${binary##*/}" "$install_dir/bin/python3"
  {
    printf 'LD_LIBRARY_PATH=%s\n' "$python_libs"
    printf 'CIS_PYTHON_EXECUTABLE=%s\n' "$install_dir/$binary"
    printf 'CIS_PYTHON_LIB=%s/lib\n' "$install_dir"
  } >> "${GITHUB_ENV:?}"
  printf 'Selected %s at %s\n' "$actual" "$install_dir/$binary"
fi
printf '%s\n' "$(dirname -- "$install_dir/$binary")" >> "${GITHUB_PATH:?}"
printf 'Verified %s %s archive SHA-256 %s before extraction\n' "$name" "$version" "$digest"
