"""Stage public CI license inputs and check coverage of the Trivy reports."""

import argparse
import json
import os
from pathlib import Path
import re
import shutil

NOTICE = re.compile(r"(?:^|[._-])(?:licenses?|licences?|copyright|copying|notices?|third[-_. ]party)(?:[._ -]|$)", re.I)


def installed_package_names(status):
    packages = set()
    for block in status.split("\n\n"):
        fields = dict(line.split(": ", 1) for line in block.splitlines() if ": " in line and not line[0].isspace())
        if fields.get("Status", "").endswith(" installed"):
            packages.add(fields["Package"])
    return packages


def copy_file(file, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(file, target)


def stage_inputs(destination, system_root, actions_root):
    rootfs = destination / "ubuntu"
    notices = destination / "notices"
    status = system_root / "var/lib/dpkg/status"
    packages = installed_package_names(status.read_text(encoding="utf-8", errors="replace"))
    if not packages or not actions_root.is_dir():
        raise ValueError("Cannot locate installed packages or the downloaded GitHub Actions")

    copy_file(status, rootfs / "var/lib/dpkg/status")
    copy_file(system_root / "etc/os-release", rootfs / "etc/os-release")

    copyright_files = []
    for name in sorted(packages):
        path = Path("usr/share/doc") / name / "copyright"
        file = system_root / path
        if file.is_file():
            copy_file(file, rootfs / path)
            copyright_files.append(name)

    action_notices = []
    for file in sorted(actions_root.rglob("*")):
        if NOTICE.search(file.name) and file.is_file() and not file.is_symlink():
            local = file.relative_to(actions_root)
            copy_file(file, notices / "actions" / local)
            action_notices.append(local.as_posix())

    if not copyright_files or not action_notices:
        raise ValueError("No Ubuntu or GitHub Action license documents to scan")

    result = {
        "installed_package_names": sorted(packages),
        "copyright_copied_for": copyright_files,
        "action_notice_files": action_notices,
    }
    (destination / "inputs.json").write_text(json.dumps(result), encoding="utf-8")
    return result


def all_results(path):
    return json.loads(path.read_text(encoding="utf-8")).get("Results", [])


def collect_report(destination):
    inputs = json.loads((destination / "inputs.json").read_text(encoding="utf-8"))
    ubuntu_scan = all_results(destination / "ubuntu-licenses.json")
    notice_scan = all_results(destination / "action-notices.json")
    installed = set(inputs["installed_package_names"])
    detected = {
        package["Name"].split(":", 1)[0]
        for result in ubuntu_scan
        for package in result.get("Packages", [])
    }
    licenses = {}
    for result in ubuntu_scan:
        for item in result.get("Licenses", []):
            name = item.get("PkgName", "").split(":", 1)[0]
            if name in installed and item.get("Name"):
                licenses.setdefault(name, set()).add(item["Name"])

    classified_notices = [
        {"path": item["FilePath"], "license": item["Name"], "severity": item.get("Severity", "")}
        for result in notice_scan
        for item in result.get("Licenses", [])
        if item.get("FilePath") and item.get("Name")
    ]
    if not detected or not licenses or not classified_notices:
        raise ValueError("Trivy did not report Ubuntu packages, their licenses, and action notice classifications")

    classified_paths = {item["path"].removeprefix("./").removeprefix("actions/") for item in classified_notices}
    summary = {
        "ubuntu_installed_package_names": len(installed),
        "ubuntu_package_names_detected": len(installed & detected),
        "ubuntu_copyright_files_present": len(inputs["copyright_copied_for"]),
        "ubuntu_package_names_with_license_findings": len(licenses),
        "ubuntu_packages_without_license_findings": sorted(installed - licenses.keys()),
        "staged_action_notice_files": len(inputs["action_notice_files"]),
        "action_notice_license_findings": len(classified_notices),
        "action_notice_files_without_findings": sorted(set(inputs["action_notice_files"]) - classified_paths),
    }
    return summary, licenses, classified_notices


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("stage", "report"))
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    if args.operation == "stage":
        workspace = Path(os.environ["GITHUB_WORKSPACE"])
        inputs = stage_inputs(args.directory, Path("/"), workspace.parent.parent / "_actions")
        print(f"Staged {len(inputs['copyright_copied_for'])} Ubuntu copyright files and {len(inputs['action_notice_files'])} action notice files.")
    else:
        summary, licenses, notices = collect_report(args.directory)
        print("CI_LICENSE_COVERAGE " + json.dumps(summary, sort_keys=True))
        for name, found in sorted(licenses.items()):
            print("CI_UBUNTU_LICENSE " + json.dumps({"package": name, "licenses": sorted(found)}))
        for notice in notices:
            print("CI_ACTION_NOTICE_LICENSE " + json.dumps(notice))


if __name__ == "__main__":
    main()
