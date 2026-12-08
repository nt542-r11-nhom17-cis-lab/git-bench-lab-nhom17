"""Verify and install the source artifact into a fresh lab directory."""

import argparse
import ast
import hashlib
import json
from pathlib import Path
import re
import sys
import tarfile


MANIFEST = "deployment/lab-manifest.json"
CREDENTIAL = re.compile(r"(?:^|_)(?:password|passwd|pwd|token|secret(?:_access)?(?:_key)?|api_key|private_key)(?:$|_)", re.I)


def read_checkout_file(checkout, relative_path):
    path = checkout / relative_path
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Checkout entry must be a regular file: {relative_path}")
    return path.read_bytes()


def require_runtime_credentials(source):
    def literal(node):
        return isinstance(node, ast.Constant) and node.value not in (None, "", b"")

    def has_literal(value):
        if isinstance(value, ast.Call) and ast.unparse(value.func) in {"os.getenv", "os.environ.get"}:
            return any(literal(arg) for arg in value.args[1:]) or any(
                literal(keyword.value) for keyword in value.keywords if keyword.arg == "default"
            )
        if isinstance(value, ast.Subscript) and ast.unparse(value.value) == "os.environ":
            return False
        if isinstance(value, ast.BoolOp):
            return any(has_literal(operand) for operand in value.values)
        return literal(value)

    for node in ast.walk(ast.parse(source)):
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            bindings = ((target.id, node.value) for target in targets if isinstance(target, ast.Name))
        elif isinstance(node, ast.Dict):
            bindings = ((key.value, value) for key, value in zip(node.keys, node.values, strict=True)
                        if isinstance(key, ast.Constant) and isinstance(key.value, str))
        else:
            continue
        for name, value in bindings:
            if CREDENTIAL.search(name) and has_literal(value):
                raise ValueError(f"Deployment configuration contains a literal credential or fallback for {name}")


def verify_archive(archive, checkout, expected_commit=None):
    manifest_bytes = read_checkout_file(checkout, MANIFEST)
    manifest = json.loads(manifest_bytes)
    if not isinstance(manifest, dict) or set(manifest) != {"schema", "python", "files", "entrypoint"}:
        raise ValueError("Unsupported deployment manifest fields")
    files = manifest["files"]
    if type(manifest["schema"]) is not int or manifest["schema"] != 1 or manifest["python"] != f"{sys.version_info.major}.{sys.version_info.minor}":
        raise ValueError("Unsupported manifest schema or Python version")
    if not isinstance(files, list) or any(
        not isinstance(name, str) or not re.fullmatch(r"[a-zA-Z0-9_.-]+", name) or name in {".", ".."}
        for name in files
    ):
        raise ValueError("Manifest files must be regular filenames in the application root")
    if len(files) != len(set(files)) or manifest["entrypoint"] not in files:
        raise ValueError("Invalid file list or entrypoint")

    verified_files = {}
    expected_files = {name: read_checkout_file(checkout, name) for name in files}
    expected_files[MANIFEST] = manifest_bytes
    if "database_config.py" in expected_files:
        require_runtime_credentials(expected_files["database_config.py"])
    with tarfile.open(archive, "r:") as package:
        if expected_commit is not None and package.pax_headers.get("comment") != expected_commit:
            raise ValueError("Archive source commit does not match the pinned checkout")
        members = [member.name for member in package.getmembers() if not member.isdir()]
        if sorted(members) != sorted(f"cis-lab/{name}" for name in expected_files):
            raise ValueError("Archive contains unexpected, missing, or duplicate files")
        for name, expected in expected_files.items():
            member = package.getmember(f"cis-lab/{name}")
            if not member.isreg() or member.size != len(expected):
                raise ValueError(f"Unexpected archive entry: {name}")
            with package.extractfile(member) as stream:
                payload = stream.read()
            if payload != expected:
                raise ValueError(f"Archive content does not match the pinned checkout: {name}")
            verified_files[name] = payload
    return verified_files


def verify_and_install(archive, checkout, destination, expected_commit=None):
    verified_files = verify_archive(archive, checkout, expected_commit)
    destination.mkdir(mode=0o700)
    for name, payload in verified_files.items():
        target = destination / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(payload)

    print("Manifest SHA-256:", hashlib.sha256(verified_files[MANIFEST]).hexdigest())
    print("Verified files:", len(verified_files))
    print("Installed the verified application files")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("checkout", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--commit")
    args = parser.parse_args()
    verify_and_install(args.archive, args.checkout, args.destination, args.commit)
