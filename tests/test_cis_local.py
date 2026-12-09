"""Offline regression fixtures for repository-owned CIS checks."""

from contextlib import chdir, redirect_stdout
from datetime import datetime, timedelta, timezone
import hashlib
from importlib import import_module
import io
import json
import os
from pathlib import Path
import shutil
# The attestation fixture invokes a local Bash process.
import subprocess  # nosec B404
import sys
import tarfile
from tempfile import TemporaryDirectory
import unittest
from urllib.request import Request
from zipfile import ZipFile

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
deps = import_module("dependency-inventory")
artifacts = import_module("check-dependency-artifacts")
deploy = import_module("deploy-lab")
outputs = import_module("verify-build-outputs")
tracker = import_module("verify-pr-task")
inventory = import_module("repository-inventory")
crypto = import_module("artifact-crypto")
ci_licenses = import_module("ci-license-evidence")
SHA = "1" * 40
CONFIGS = ["database_config.py", "package.json", "package-lock.json", "requirements.txt", "requirements.lock"]
FIXTURE_INPUTS = [*CONFIGS, deploy.MANIFEST, str(deps.POLICY)]


class CILicenseEvidenceTests(unittest.TestCase):
    def test_scan_reports_detected_licenses_and_missing_coverage(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            system = root / "system"
            actions = root / "actions"
            evidence = root / "evidence"
            status = system / "var/lib/dpkg/status"
            status.parent.mkdir(parents=True)
            status.write_text("Package: bash\nStatus: install ok installed\n\n"
                              "Package: git\nStatus: hold ok installed\n\n"
                              "Package: removed\nStatus: deinstall ok config-files\n", encoding="utf-8")
            (system / "etc").mkdir()
            (system / "etc/os-release").write_text("ID=ubuntu\n", encoding="utf-8")
            copyright_file = system / "usr/share/doc/bash/copyright"
            copyright_file.parent.mkdir(parents=True)
            copyright_file.write_text("GPL-3.0-or-later", encoding="utf-8")
            (actions / "vendor").mkdir(parents=True)
            (actions / "vendor/LICENSE").write_text("MIT", encoding="utf-8")

            inputs = ci_licenses.stage_inputs(evidence, system, actions)
            self.assertEqual(inputs["installed_package_names"], ["bash", "git"])
            self.assertEqual(inputs["copyright_copied_for"], ["bash"])
            self.assertEqual(inputs["action_notice_files"], ["vendor/LICENSE"])
            ubuntu = {"Results": [{"Packages": [{"Name": "bash"}, {"Name": "git"}],
                                   "Licenses": [{"PkgName": "bash", "Name": "GPL-3.0-or-later"}]}]}
            (evidence / "ubuntu-licenses.json").write_text(json.dumps(ubuntu), encoding="utf-8")
            action_scan = evidence / "action-notices.json"
            action_scan.write_text('{"Results":[]}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "did not report"):
                ci_licenses.collect_report(evidence)
            notice = {"Results": [{"Licenses": [{"FilePath": "actions/vendor/LICENSE", "Name": "MIT"}]}]}
            action_scan.write_text(json.dumps(notice), encoding="utf-8")
            summary, licenses, notices = ci_licenses.collect_report(evidence)
            self.assertEqual(summary["ubuntu_packages_without_license_findings"], ["git"])
            self.assertEqual(summary["action_notice_files_without_findings"], [])
            self.assertEqual(licenses, {"bash": {"GPL-3.0-or-later"}})
            self.assertEqual(notices[0]["license"], "MIT")


class BuildFixtures(unittest.TestCase):
    def setUp(self):
        self.scratch = TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.root = Path(self.scratch.name)
        for name in FIXTURE_INPUTS:
            target = self.root / name
            target.parent.mkdir(exist_ok=True)
            shutil.copyfile(ROOT / name, target)
        self.dist = self.root / "dist"
        self.dist.mkdir()
        (self.dist / "build.info").write_bytes(b"Build version 1.0.0\n")
        self.archive = self.dist / "cis-lab.tar"
        self.sbom = self.dist / "cis-lab.cdx.json"
        with chdir(self.root):
            deps.write_sbom(self.sbom, sorted(deps.inventory(deps.read_json(deps.POLICY))))
        self.pack()

    def pack(self, *, commit=SHA, tamper=None):
        with tarfile.open(self.archive, "w", format=tarfile.PAX_FORMAT, pax_headers={"comment": commit}) as tar:
            for name in [*CONFIGS, deploy.MANIFEST]:
                raw = (self.root / name).read_bytes()
                if name == tamper:
                    raw = raw[:-1] + b" "
                info = tarfile.TarInfo(f"cis-lab/{name}")
                info.size = len(raw)
                tar.addfile(info, io.BytesIO(raw))

    def test_archive_and_sbom_match_and_distinguish_supplier_proof(self):
        with chdir(self.root):
            report = outputs.verify_outputs(self.dist, SHA)
        self.assertEqual(report["components"], 6)
        self.assertEqual(set(report["sha256"]), set(outputs.BUILD_FILES))
        self.assertFalse(report["supplier_attestations_verified"])

    def test_rejects_changed_sbom_edge_or_component(self):
        original = self.sbom.read_bytes()
        for field in ("dependencies", "components"):
            with self.subTest(field=field), chdir(self.root):
                modified = json.loads(original)
                modified[field].pop()
                self.sbom.write_text(json.dumps(modified), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "does not match|do not match"):
                    outputs.verify_outputs(self.dist, SHA)

    def test_rejects_changed_build_info(self):
        (self.dist / "build.info").write_bytes(b"Build version 0.0.0\n")
        with chdir(self.root), self.assertRaisesRegex(ValueError, "pinned application version"):
            outputs.verify_outputs(self.dist, SHA)

    def test_rejects_modified_file_and_wrong_archive_commit_before_install(self):
        output = self.root / "out"
        for arguments, error in [({"tamper": "package-lock.json"}, "content does not match"),
                                 ({"commit": "2" * 40}, "source commit")]:
            with self.subTest(error=error):
                self.pack(**arguments)
                with self.assertRaisesRegex(ValueError, error):
                    deploy.verify_and_install(self.archive, self.root, output, SHA)
                self.assertFalse(output.exists())

    def test_rejects_manifest_schema_and_python_version_before_install(self):
        manifest = self.root / deploy.MANIFEST
        for field, value in [("schema", True), ("python", "0.0")]:
            with self.subTest(field=field):
                manifest.write_text(json.dumps(json.loads((ROOT / deploy.MANIFEST).read_bytes()) | {field: value}), encoding="utf-8")
                self.pack()
                output = self.root / "out"
                with self.assertRaisesRegex(ValueError, "schema or Python version"):
                    deploy.verify_and_install(self.archive, self.root, output, SHA)
                self.assertFalse(output.exists())

    def test_rejects_lab_config_credential_and_default_without_logging_value(self):
        config = self.root / "database_config.py"
        for code in ["DB_PASSWORD = 'fixture-only'", "DB_PASSWORD = os.getenv('DB_PASSWORD', 'fixture-only')",
                     "DB_PASSWORD = os.environ.get('DB_PASSWORD') or 'fixture-only'",
                     "settings = {'private_key': 'fixture-only'}"]:
            with self.subTest(code=code):
                config.write_text(code, encoding="utf-8")
                self.pack()
                output = self.root / "out"
                with self.assertRaisesRegex(ValueError, "literal credential or fallback") as caught:
                    deploy.verify_and_install(self.archive, self.root, output, SHA)
                self.assertNotIn("fixture-only", str(caught.exception))
                self.assertFalse(output.exists())

    def test_rejects_unapproved_npm_host_or_different_tarball_path(self):
        lock = self.root / "package-lock.json"
        original = json.loads(lock.read_bytes())
        for url in ("https://example.invalid/is-number/-/is-number-7.0.0.tgz",
                    "https://registry.npmjs.org/is-number/-/is-number-6.0.0.tgz"):
            with self.subTest(url=url), chdir(self.root):
                original["packages"]["node_modules/is-number"]["resolved"] = url
                lock.write_text(json.dumps(original), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "registry|URL"):
                    list(deps.npm_packages())

    def test_registry_redirect_rejects_unapproved_host_before_fetch(self):
        request = Request("https://pypi.org/pypi/fixture/json")
        redirect = deps.RegistryRedirect()
        with self.assertRaisesRegex(ValueError, "approved HTTPS origin"):
            redirect.redirect_request(request, None, 302, "Found", {}, "https://example.invalid/fixture")
        allowed = redirect.redirect_request(request, None, 302, "Found", {}, "https://pypi.org/pypi/fixture/1.0/json")
        self.assertEqual(allowed.full_url, "https://pypi.org/pypi/fixture/1.0/json")

    def test_ci_license_report_does_not_approve_unknown_license_or_accept_unlocked_bytes(self):
        lock = self.root / "ci" / "tool.lock"
        lock.parent.mkdir()
        wheel_dir = self.dist / "tool"
        wheel_dir.mkdir()
        wheel = wheel_dir / "fixture-1.0-py3-none-any.whl"
        with ZipFile(wheel, "w") as archive:
            archive.writestr("fixture-1.0.dist-info/METADATA", "Name: fixture\nVersion: 1.0\nLicense-Expression: GPL-3.0-only\n")
        digest = hashlib.sha256(wheel.read_bytes()).hexdigest()
        lock.write_text(f"fixture==1.0 --hash=sha256:{digest}\n", encoding="utf-8")
        log = io.StringIO()
        with chdir(self.root), redirect_stdout(log):
            self.assertEqual(artifacts.review_ci_wheel_licenses(self.dist, ["MIT"]), (1, 1))
        self.assertIn("GPL-3.0-only (requires license review)", log.getvalue())
        with ZipFile(wheel, "a") as archive:
            archive.writestr("fixture.py", "# changed fixture")
        with chdir(self.root), self.assertRaisesRegex(ValueError, "SHA-256 does not match"):
            artifacts.review_ci_wheel_licenses(self.dist, ["MIT"])

    def test_ci_license_approval_applies_only_to_the_exact_wheel(self):
        lock = self.root / "ci" / "tool.lock"
        lock.parent.mkdir()
        wheel_dir = self.dist / "tool"
        wheel_dir.mkdir()

        def locked_wheel(version, extra=""):
            wheel = wheel_dir / f"fixture-{version}-py3-none-any.whl"
            with ZipFile(wheel, "w") as archive:
                archive.writestr(f"fixture-{version}.dist-info/METADATA",
                                 f"Name: fixture\nVersion: {version}\nLicense-Expression: MIT\n")
                archive.writestr("fixture.py", extra)
            digest = hashlib.sha256(wheel.read_bytes()).hexdigest()
            lock.write_text(f"fixture=={version} --hash=sha256:{digest}\n", encoding="utf-8")
            return wheel, digest

        wheel, digest = locked_wheel("1.0")
        approvals = {"fixture": {"version": "1.0", "filename": wheel.name, "sha256": digest, "license": "MIT"}}
        with chdir(self.root), redirect_stdout(io.StringIO()):
            self.assertEqual(artifacts.review_ci_wheel_licenses(self.dist, ["MIT"], approvals), (1, 0))
            changed, _ = locked_wheel("1.0", "changed wheel")
            with self.assertRaisesRegex(ValueError, "does not match the Owner-approved CI wheel"):
                artifacts.review_ci_wheel_licenses(self.dist, ["MIT"], approvals)
            changed.unlink()
            locked_wheel("2.0")
            with self.assertRaisesRegex(ValueError, "does not match the Owner-approved CI wheel"):
                artifacts.review_ci_wheel_licenses(self.dist, ["MIT"], approvals)
            (self.root / "requirements.txt").write_text("fixture==1.0\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "requires separate release review"):
                artifacts.review_ci_wheel_licenses(self.dist, ["MIT"], approvals)

    def test_verifies_wheel_hash_even_when_metadata_matches(self):
        policy = {"python": {"fixture": {"version": "1.0"}}, "allowed_licenses": ["MIT"]}
        wheel = self.dist / "fixture-1.0-py3-none-any.whl"
        with ZipFile(wheel, "w") as archive:
            archive.writestr("fixture-1.0.dist-info/METADATA", "Name: fixture\nVersion: 1.0\nLicense-Expression: MIT\n")
        digest = hashlib.sha256(wheel.read_bytes()).hexdigest()
        (self.root / "requirements.lock").write_text(f"fixture==1.0 --hash=sha256:{digest}\n", encoding="utf-8")
        with chdir(self.root):
            artifacts.check_wheels(self.dist, policy, None)
            with ZipFile(wheel, "a") as archive:
                archive.writestr("fixture.py", "# changed fixture\n")
            with self.assertRaisesRegex(ValueError, "SHA-256 does not match"):
                artifacts.check_wheels(self.dist, policy, None)

    def test_offline_signature_and_encryption_reject_wrong_inputs(self):
        key = ec.generate_private_key(ec.SECP256R1())
        payload = self.archive.read_bytes()
        signature = key.sign(payload, ec.ECDSA(hashes.SHA256()))
        key.public_key().verify(signature, payload, ec.ECDSA(hashes.SHA256()))
        for validation_key, candidate in [(key.public_key(), payload + b"x"),
                                          (ec.generate_private_key(ec.SECP256R1()).public_key(), payload)]:
            with self.assertRaises(InvalidSignature):
                validation_key.verify(signature, candidate, ec.ECDSA(hashes.SHA256()))
        with redirect_stdout(io.StringIO()) as result:
            crypto.test_encryption()
        self.assertIn("Wrong recipient rejected", result.getvalue())
        self.assertIn("Ciphertext modification rejected", result.getvalue())


class SourceFixtures(unittest.TestCase):
    def test_task_reference_accepts_issue_and_rejects_pull_request_or_missing_issue(self):
        def issues(repository, number):
            if number == 9:
                raise subprocess.CalledProcessError(1, "gh")
            issue = {"number": number, "html_url": f"https://github.com/{repository}/issues/{number}"}
            if number == 8:
                issue["pull_request"] = {}
            return issue

        expected = "https://github.com/owner/repo/issues/7"
        self.assertEqual(tracker.verify_task("Closes #7", "owner/repo", issues), expected)
        self.assertEqual(tracker.verify_task(f"Fixes {expected}", "other/repo", issues), expected)
        for text in ("Closes #8", "Closes #9", "See issue #7", "Closes https://example.invalid/owner/repo/issues/7"):
            with self.subTest(text=text), self.assertRaisesRegex(ValueError, "existing GitHub issue"):
                tracker.verify_task(text, "owner/repo", issues)

        for text in ("```md\nCloses #7\n```", "~~~\nCloses #7\n~~~", "<!--\nCloses #7\n-->"):
            with self.subTest(text=text), self.assertRaisesRegex(ValueError, "existing GitHub issue"):
                tracker.verify_task(text, "owner/repo", issues)

    def test_inventory_reconciles_forks_and_preserves_protected_or_pr_branches(self):
        owner = "nt542-r11-nhom17-cis-lab"
        name = f"{owner}/git-bench-lab-nhom17"
        with TemporaryDirectory() as temp, chdir(ROOT):
            source = Path(temp)
            now = datetime.now(timezone.utc)
            old = (now - timedelta(days=91)).isoformat()
            fork = {"full_name": "fixture/fork", "private": False}
            second = f"{owner}/finalrepo"
            fixtures = {
                "repository.json": {"owner": {"login": owner}, "full_name": name, "visibility": "public", "forks_count": 2, "default_branch": "main"},
                "organization-forks.json": [
                    {"repository": name, "pages": [[fork], [fork]]},
                    {"repository": second, "pages": [[{"full_name": "fixture/other-fork", "private": False}]]},
                ],
                "organization.json": [
                    {"full_name": name, "visibility": "public", "archived": False, "pushed_at": old, "forks_count": 2},
                    {"full_name": second, "visibility": "public", "archived": True, "pushed_at": old, "forks_count": 1},
                ],
                "protected-branches.json": ["main", "protected"],
                "open-pr-branches.json": ["review"],
            }
            for file, value in fixtures.items():
                (source / file).write_text(json.dumps(value), encoding="utf-8")
            (source / "branches.tsv").write_text("".join(f"{branch}\t{old}\n" for branch in ("main", "protected", "review", "stale")), encoding="utf-8")
            with redirect_stdout(io.StringIO()) as warnings:
                report = inventory.collect(source)
            self.assertIn("Fork inventory mismatch", warnings.getvalue())
            self.assertEqual(report["public_forks"], ["fixture/fork"])
            self.assertFalse(report["fork_count_matches_public_list"])
            self.assertEqual(report["organization_public_forks"][second]["public_forks"], ["fixture/other-fork"])
            self.assertTrue(report["organization_public_forks"][second]["fork_count_matches_public_list"])
            (source / "organization-forks.json").write_text(json.dumps(fixtures["organization-forks.json"][:1]), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Fork snapshots must cover each repository"):
                inventory.collect(source)
            self.assertEqual(report["inactive_public_repositories_for_review"], [name])
            self.assertEqual([row["name"] for row in report["branches"] if row["requires_owner_review"]], ["stale"])

    def test_attestation_gate_checks_checkout_signer_and_rejects_tamper(self):
        bash = os.environ.get("CIS_TEST_BASH") or (shutil.which("bash") if os.name != "nt" else None)
        if not bash:
            self.skipTest("Set CIS_TEST_BASH to Git Bash on Windows")
        with TemporaryDirectory() as temp:
            target = Path(temp)
            for name in outputs.BUILD_FILES:
                (target / name).write_bytes(b"fixture\n")
            env = dict(os.environ, GITHUB_REPOSITORY="owner/lab", GITHUB_SHA=SHA, CIS_MOCK_PATH=target.as_posix())
            command = r'''
            gh() {
                [[ $1 == attestation && $2 == verify ]] || return 1
                local file=$3
                shift 3
                [[ $* == *"--repo owner/lab --signer-workflow owner/lab/.github/workflows/app-build.yml"* &&
                   $* == *"--source-ref refs/heads/work --source-digest $GITHUB_SHA --deny-self-hosted-runners"* ]] || return 1
                [[ $* != *--predicate-type* || $* == *"--predicate-type https://cyclonedx.org/bom" ]] || return 1
                [[ $(cat "$file") == fixture ]]
            }
            export -f gh
            bash scripts/verify-build-attestations.sh "$CIS_MOCK_PATH" --probe
            '''
            # Bash and the script are controlled by the fixture; no external inputs reach the command.
            passed = subprocess.run(  # nosec B603
                [bash, "--noprofile", "--norc", "-c", command], cwd=ROOT, env=env,
                text=True, capture_output=True,
            )
            self.assertEqual(passed.returncode, 0, passed.stderr)
            self.assertIn("rejected tampered and wrong-ref inputs", passed.stdout)
            env["GITHUB_SHA"] = "abc1234"
            denied = subprocess.run(  # nosec B603
                [bash, "--noprofile", "--norc", "-c", command], cwd=ROOT, env=env,
                text=True, capture_output=True,
            )
            self.assertEqual(denied.returncode, 2)
            self.assertIn("full lowercase checkout SHA", denied.stderr)


if __name__ == "__main__":
    unittest.main()
