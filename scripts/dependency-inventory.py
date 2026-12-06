"""Generate an application dependency inventory from the committed lockfiles."""

import argparse
from datetime import datetime, timedelta, timezone
from http.client import HTTPSConnection
import json
from pathlib import Path
import re
from urllib.parse import quote, urlparse


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def inventory():
    requirements = Path("requirements.lock").read_text(encoding="utf-8")
    python = re.findall(r"^([a-z0-9_.-]+)==([^\s]+)", requirements, re.MULTILINE)
    if not python:
        raise SystemExit("Python lockfile has no versioned packages")
    locked_python = {re.sub(r"[-_.]+", "-", name).lower(): version for name, version in python}
    if len(locked_python) != len(python):
        raise SystemExit("Duplicate package in Python lockfile")
    for line in Path("requirements.txt").read_text(encoding="utf-8").splitlines():
        requirement = line.split("#", 1)[0].strip()
        if not requirement:
            continue
        match = re.fullmatch(r"([A-Za-z0-9_.-]+)==([^\s]+)", requirement)
        if not match:
            raise SystemExit(f"Expected a pinned direct Python dependency: {requirement}")
        name, version = match.groups()
        if locked_python.get(re.sub(r"[-_.]+", "-", name).lower()) != version:
            raise SystemExit(f"Direct Python dependency does not match the lockfile: {requirement}")

    for name, version in python:
        yield "pypi", name, version

    manifest = read_json("package.json")
    locked_npm = read_json("package-lock.json")["packages"]
    for section in ("dependencies", "devDependencies", "optionalDependencies", "peerDependencies"):
        if manifest.get(section, {}) != locked_npm[""].get(section, {}):
            raise SystemExit(f"npm manifest and lockfile differ in {section}")
    for path, package in locked_npm.items():
        if not path:
            continue
        parsed = urlparse(package["resolved"])
        if parsed.scheme != "https" or parsed.netloc != "registry.npmjs.org":
            raise SystemExit(f"Unapproved npm registry: {package['resolved']}")
        if not package["integrity"].startswith("sha512-"):
            raise SystemExit(f"Missing SHA-512 integrity: {path}")
        yield "npm", path.rsplit("node_modules/", 1)[-1], package["version"]


def fetch(host, path):
    connection = HTTPSConnection(host, timeout=20)
    try:
        connection.request("GET", path, headers={"Accept": "application/json"})
        with connection.getresponse() as response:
            if response.status != 200:
                raise SystemExit(f"{host}{path} returned HTTP {response.status}")
            return json.load(response)
    finally:
        connection.close()


def check_age(packages):
    cutoff = datetime.now(timezone.utc) - timedelta(days=60)
    recent = []
    for ecosystem, name, version in packages:
        encoded = quote(name, safe="")
        if ecosystem == "pypi":
            data = fetch("pypi.org", f"/pypi/{encoded}/{quote(version, safe='')}/json")
            dates = [item["upload_time_iso_8601"] for item in data["urls"]]
        else:
            data = fetch("registry.npmjs.org", f"/{encoded}")
            dates = [data["time"][version]]
        released = min(datetime.fromisoformat(value.replace("Z", "+00:00")) for value in dates)
        print(f"{ecosystem}/{name}@{version} published {released.date()}")
        if released >= cutoff:
            recent.append(f"{ecosystem}/{name}@{version}")
    if recent:
        raise SystemExit("Versions must be older than 60 days: " + ", ".join(recent))


def write_sbom(destination, packages):
    components = [
        {
            "type": "library",
            "name": name,
            "version": version,
            "purl": f"pkg:{ecosystem}/{quote(name, safe='/')}@{quote(version, safe='')}",
        }
        for ecosystem, name, version in packages
    ]
    document = {"bomFormat": "CycloneDX", "specVersion": "1.5", "version": 1, "components": components}
    destination.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sbom", type=Path)
    parser.add_argument("--check-age", action="store_true")
    args = parser.parse_args()
    packages = sorted(inventory())
    if args.check_age:
        check_age(packages)
    if args.sbom:
        write_sbom(args.sbom, packages)
