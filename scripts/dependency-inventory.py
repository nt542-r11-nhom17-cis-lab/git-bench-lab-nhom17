"""Generate an application dependency inventory from the committed lockfiles."""

import argparse
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re
from time import sleep
from urllib.error import HTTPError
from urllib.parse import quote, urlparse
from urllib.request import HTTPRedirectHandler, Request, build_opener
from xmlrpc.client import Fault, dumps, loads  # nosec B411

POLICY = Path(".github/dependency-policy.json")
NPM_SECTIONS = ("dependencies", "devDependencies", "optionalDependencies", "peerDependencies")
PYTHON_PIN = re.compile(r"([A-Za-z0-9_.-]+)==([A-Za-z0-9][A-Za-z0-9_.!+-]*)")
NPM_VERSION = re.compile(r"\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?")


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def normalize(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def python_requirements(path, require_hashes=False):
    pins = {}
    content = Path(path).read_text(encoding="utf-8").replace("\\\n", " ")
    for line in content.splitlines():
        requirement = line.split("#", 1)[0].strip()
        if not requirement:
            continue
        pin, *hashes = requirement.split()
        match = PYTHON_PIN.fullmatch(pin)
        if not match or bool(hashes) != require_hashes:
            raise ValueError(f"{path}: invalid requirement {pin}")
        if any(not re.fullmatch("--hash=sha256:[0-9a-f]{64}", item) for item in hashes):
            raise ValueError(f"{path}: invalid SHA-256 for {pin}")
        name, version = match.groups()
        key = normalize(name)
        if key in pins:
            raise ValueError(f"{path}: duplicate package {key}")
        pins[key] = (version, {item.removeprefix("--hash=sha256:") for item in hashes})
    return pins


def python_pins(path, require_hashes=False):
    return {name: version for name, (version, _) in python_requirements(path, require_hashes).items()}


def npm_packages():
    manifest = read_json("package.json")
    lockfile = read_json("package-lock.json")
    if lockfile["lockfileVersion"] != 3:
        raise ValueError("Expected npm lockfile version 3")
    packages = lockfile["packages"]
    for section in NPM_SECTIONS:
        direct = manifest.get(section, {})
        if direct != packages[""].get(section, {}):
            raise ValueError(f"npm manifest and lockfile differ in {section}")
        for name, version in direct.items():
            if not NPM_VERSION.fullmatch(version):
                raise ValueError(f"npm package must be pinned: {name}@{version}")
    for path, package in packages.items():
        if not path:
            continue
        name = path.rsplit("node_modules/", 1)[-1]
        resolved = urlparse(package["resolved"])
        if resolved.scheme != "https" or resolved.netloc != "registry.npmjs.org":
            raise ValueError(f"Unapproved npm registry for {path}")
        if not re.fullmatch(r"sha512-[A-Za-z0-9+/]{86}==", package["integrity"]):
            raise ValueError(f"Missing SHA-512 integrity: {path}")
        if not path.startswith("node_modules/") or not NPM_VERSION.fullmatch(package["version"]):
            raise ValueError(f"Unsupported npm lockfile entry: {path}")
        tarball = f"/{name}/-/{name.rsplit('/', 1)[-1]}-{package['version']}.tgz"
        if resolved.path != tarball or resolved.params or resolved.query or resolved.fragment:
            raise ValueError(f"npm tarball URL does not match the locked package and version: {path}")
        yield path, name, package["version"]


def inventory(policy):
    locked_python = python_pins("requirements.lock", require_hashes=True)
    if not locked_python or not python_pins("requirements.txt").items() <= locked_python.items():
        raise ValueError("Python lockfile must include every pinned direct requirement")
    locked_npm = {(name, version) for _, name, version in npm_packages()}
    locked = {
        "python": set(locked_python.items()),
        "npm": locked_npm,
    }
    for key, ecosystem in (("python", "pypi"), ("npm", "npm")):
        approved = {(name, item["version"]) for name, item in policy[key].items()}
        if approved != locked[key]:
            raise ValueError(f"{key}: unapproved {sorted(locked[key] - approved)}, "
                             f"missing {sorted(approved - locked[key])}")
        for name, version in locked[key]:
            yield ecosystem, name, version


class RegistryRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, stream, status, message, headers, url):
        origin, destination = urlparse(request.full_url), urlparse(url)
        if destination.scheme != "https" or destination.netloc != origin.netloc:
            raise ValueError("Registry redirect leaves the approved HTTPS origin")
        return super().redirect_request(request, stream, status, message, headers, url)


def fetch(host, path, *, data=None, limit=None):
    if host not in {"pypi.org", "registry.npmjs.org"} or not path.startswith("/"):
        raise ValueError("An approved HTTPS registry and absolute path are required")
    headers = {"User-Agent": "cis-github-lab/1.0"}
    if data is not None:
        headers["Content-Type"] = "text/xml"
    request = Request(f"https://{host}{path}", data=data, headers=headers)
    # Only the two fixed HTTPS registries above can be used here.
    with build_opener(RegistryRedirect()).open(request, timeout=20) as response:  # nosec B310
        destination = urlparse(response.geturl())
        if destination.scheme != "https" or destination.netloc != host:
            raise ValueError(f"Unexpected redirect for {host}{path}")
        if limit is None:
            return response.read()
        data = response.read(limit + 1)
        if len(data) > limit:
            raise ValueError(f"Response too large for {host}{path}")
        return data


def package_metadata(ecosystem, name, version):
    encoded = quote(name, safe="")
    if ecosystem == "pypi":
        return json.loads(fetch("pypi.org", f"/pypi/{encoded}/{quote(version, safe='')}/json"))
    return json.loads(fetch("registry.npmjs.org", f"/{encoded}"))


def pypi_roles(name):
    request = dumps((name,), methodname="package_roles").encode("utf-8")
    for delay in (1, 2, 4, None):
        try:
            xml = fetch("pypi.org", "/pypi", data=request, limit=65_536).decode("utf-8")
            if re.search(r"<!\s*(?:DOCTYPE|ENTITY)", xml, re.IGNORECASE):
                raise ValueError(f"Unsupported XML declaration for PyPI project {name}")
            (roles,), _ = loads(xml)
            break
        except HTTPError as error:
            if error.code != 429 or delay is None:
                raise
        except Fault as error:
            if "HTTPTooManyRequests" not in error.faultString or delay is None:
                raise
        sleep(delay)
    observed = set()
    for role, account in roles:
        if role not in {"Owner", "Maintainer"} or not re.fullmatch(r"[A-Za-z0-9_.-]+", account):
            raise ValueError(f"Unexpected PyPI role format for {name}")
        observed.add(f"{role.casefold()}:{account.casefold()}")
    if not observed:
        raise ValueError(f"PyPI returned no publisher accounts for {name}")
    return observed


def check_ownership(packages, policy):
    failures = []
    for ecosystem, name, version in packages:
        if ecosystem == "pypi":
            observed = pypi_roles(name)
            approved = {role.casefold() for role in policy["python"][name]["roles"]}
        else:
            metadata = package_metadata(ecosystem, name, version)
            observed = {entry["name"].casefold() for entry in metadata["maintainers"]}
            approved = {account.casefold() for account in policy["npm"][name]["accounts"]}
        if not observed or observed != approved:
            failures.append(f"{ecosystem}/{name}: added={sorted(observed - approved)}, "
                            f"removed={sorted(approved - observed)}")
        else:
            print(f"{ecosystem}/{name}: approved publisher accounts match ({len(observed)})")
    if failures:
        raise ValueError("Publisher role inventory differs:\n" + "\n".join(failures))


def timestamp(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def check_age(packages, policy):
    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(days=60)
    recent = []
    for ecosystem, name, version in packages:
        metadata = package_metadata(ecosystem, name, version)
        if ecosystem == "pypi":
            dates = [item["upload_time_iso_8601"] for item in metadata["urls"] if not item["yanked"]]
        else:
            dates = [metadata["time"][version]]
        newest_file = max(map(timestamp, dates))
        reference = f"{ecosystem}/{name}@{version}"
        print(f"{reference}: published through {newest_file.isoformat()}")
        if newest_file < cutoff:
            continue
        exception = policy["age_exceptions"].get(reference)
        if (exception and now < timestamp(exception["expires_utc"])
                and ecosystem == "pypi" and metadata["vulnerabilities"] == []):
            if not Path(exception["record"].split("#", 1)[0]).is_file():
                raise ValueError(f"Missing exception record for {reference}")
            print(f"EXCEPTION: {reference} until {exception['expires_utc']} ({exception['record']})")
        else:
            recent.append(reference)
    if recent:
        raise ValueError("Versions must be older than 60 days: " + ", ".join(recent))


def python_dependency_edges(lock, direct):
    parents = {}
    current = None
    reading_via = False
    for line in lock.read_text(encoding="utf-8").splitlines():
        pin = PYTHON_PIN.match(line)
        if pin:
            current = normalize(pin[1])
            reading_via = False
        elif current and re.match(r"^    # via(?: |$)", line):
            reference = line.strip().removeprefix("# via").strip()
            reading_via = not reference
            if reference and not reference.startswith("-"):
                parents.setdefault(current, set()).add(normalize(reference))
        elif current and reading_via and line.startswith("    #   "):
            reference = line.strip().removeprefix("#").strip()
            if not reference.startswith("-"):
                parents.setdefault(current, set()).add(normalize(reference))
        else:
            reading_via = False
    for child, packages in parents.items():
        for parent in packages:
            yield parent, child
    missing = set(python_pins(lock, require_hashes=True)) - direct.keys() - parents.keys()
    if missing:
        raise ValueError(f"Missing dependency provenance in Python lock: {sorted(missing)}")


def sbom_document(packages):
    refs = {(ecosystem, name): f"pkg:{ecosystem}/{quote(name, safe='/')}@{quote(version, safe='')}"
            for ecosystem, name, version in packages}
    components = [
        {"type": "library", "name": name, "version": version,
         "purl": refs[ecosystem, name], "bom-ref": refs[ecosystem, name]}
        for ecosystem, name, version in packages
    ]
    root = "cis-github-lab"
    graph = {reference: set() for reference in refs.values()}
    direct_python = python_pins("requirements.txt")
    graph[root] = {refs["pypi", name] for name in direct_python}
    for parent, child in python_dependency_edges(Path("requirements.lock"), direct_python):
        graph[refs["pypi", parent]].add(refs["pypi", child])

    npm_lock = read_json("package-lock.json")["packages"]
    for location, record in npm_lock.items():
        reference = refs["npm", location.rsplit("node_modules/", 1)[-1]] if location else root
        sections = NPM_SECTIONS if not location else ("dependencies", "optionalDependencies", "peerDependencies")
        graph[reference].update(refs["npm", name] for section in sections for name in record.get(section, {}))

    return {
        "bomFormat": "CycloneDX", "specVersion": "1.5", "version": 1,
        "metadata": {"component": {"type": "application", "name": root, "bom-ref": root}},
        "components": components,
        "dependencies": [{"ref": ref, "dependsOn": sorted(children)} for ref, children in sorted(graph.items())],
    }


def write_sbom(destination, packages):
    destination.write_text(json.dumps(sbom_document(packages), indent=2) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sbom", type=Path)
    parser.add_argument("--check-age", action="store_true")
    parser.add_argument("--check-ownership", action="store_true")
    args = parser.parse_args()
    policy = read_json(POLICY)
    packages = sorted(inventory(policy))
    print(f"Verified {len(packages)} locked application dependencies against policy")
    if args.check_age:
        check_age(packages, policy)
    if args.check_ownership:
        check_ownership(packages, policy)
    if args.sbom:
        write_sbom(args.sbom, packages)
