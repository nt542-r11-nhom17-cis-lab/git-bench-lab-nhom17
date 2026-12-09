#!/usr/bin/env bash
set -euo pipefail

# Use a synthetic archive and the production installer. This test makes no network requests.
temp=$(mktemp -d "${TMPDIR:-/tmp}/cis-ci-tool.XXXXXX")
trap 'rm -rf -- "$temp"' EXIT
mkdir -p "$temp"/{scripts,ci,fixtures,bin,runner}
cp scripts/install-ci-tool.sh "$temp/scripts/"
printf '#!/usr/bin/env bash\nprintf "fixture tool\\n"\n' > "$temp/fixtures/tool"
chmod +x "$temp/fixtures/tool"
tar -czf "$temp/fixture.tgz" -C "$temp/fixtures" tool
read -r digest _ < <(sha256sum "$temp/fixture.tgz")
printf 'tool\t1.0.0\thttps://github.com/ci-test/tool/fixture.tgz\t%s\t0\ttool\n' "$digest" > "$temp/ci/tool-archives.tsv"

export CI_TEST_ARCHIVE="$temp/fixture.tgz"
export CI_TAR_MARKER="$temp/tar-invoked"
export CI_REAL_TAR
CI_REAL_TAR="$(command -v tar)"
cat > "$temp/bin/curl" <<'SH'
#!/usr/bin/env bash
set -euo pipefail
while (($#)); do
  if [[ $1 == --output ]]; then
    cp -- "$CI_TEST_ARCHIVE" "$2"
    exit 0
  fi
  shift
done
exit 1
SH
cat > "$temp/bin/tar" <<'SH'
#!/usr/bin/env bash
set -euo pipefail
touch "$CI_TAR_MARKER"
exec "$CI_REAL_TAR" "$@"
SH
chmod +x "$temp/bin/"{curl,tar}
export PATH="$temp/bin:$PATH"
export RUNNER_OS=Linux RUNNER_ARCH=X64 RUNNER_TEMP="$temp/runner" GITHUB_PATH="$temp/github-path"

bash "$temp/scripts/install-ci-tool.sh" tool
test -f "$CI_TAR_MARKER"
test "$("$(cat "$GITHUB_PATH")/tool")" = 'fixture tool'

printf 'modified bytes\n' >> "$CI_TEST_ARCHIVE"
rm -- "$CI_TAR_MARKER"
: > "$GITHUB_PATH"
if bash "$temp/scripts/install-ci-tool.sh" tool; then
  echo 'The installer accepted a modified archive.' >&2
  exit 1
fi
test ! -e "$CI_TAR_MARKER"
test ! -s "$GITHUB_PATH"
echo 'PASS: modified archive rejected before extraction or PATH update'

mkdir -p "$temp/fixtures/bin" "$temp/fixtures/lib"
cat > "$temp/fixtures/bin/python3.12" <<'SH'
#!/usr/bin/env bash
set -euo pipefail
test -d "${LD_LIBRARY_PATH%%:*}"
printf 'Python 3.12.16\n'
SH
chmod +x "$temp/fixtures/bin/python3.12"
tar -czf "$CI_TEST_ARCHIVE" -C "$temp/fixtures" bin lib
read -r digest _ < <(sha256sum "$CI_TEST_ARCHIVE")
printf 'python\t3.12.16\thttps://github.com/ci-test/python/fixture.tgz\t%s\t0\tbin/python3.12\n' "$digest" >> "$temp/ci/tool-archives.tsv"
mkdir "$temp/existing-lib"
export GITHUB_ENV="$temp/github-env" LD_LIBRARY_PATH="$temp/existing-lib"
bash "$temp/scripts/install-ci-tool.sh" python
test -x "$(cat "$GITHUB_PATH")/python3"
grep -F 'CIS_PYTHON_EXECUTABLE=' "$GITHUB_ENV"

sed -i 's/3\.12\.16/3.12.15/' "$temp/ci/tool-archives.tsv"
: > "$GITHUB_PATH"
: > "$GITHUB_ENV"
if bash "$temp/scripts/install-ci-tool.sh" python; then
  echo 'The installer accepted a runtime with the wrong version.' >&2
  exit 1
fi
test ! -s "$GITHUB_PATH"
test ! -s "$GITHUB_ENV"
echo 'PASS: mismatched Python version rejected before publishing its environment'
