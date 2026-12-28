#!/usr/bin/env python3
"""Download exact, hash-locked upstream JARs; never commit them."""
import argparse
import hashlib
import json
import pathlib
import tempfile
import urllib.request
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
def sha256(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()
def fetch(entry):
    if entry["download_status"] != "verified" or not entry.get("sha256"):
        raise RuntimeError(f'{entry["id"]} is not hash-locked')
    target = ROOT / ".deps" / ("api" if entry["kind"] == "api" else entry["platform"])
    target.mkdir(parents=True, exist_ok=True)
    name = entry["id"] + ".jar" if entry["kind"] in ("api", "server") else entry["filename"]
    out = target / name
    if out.exists() and sha256(out) == entry["sha256"]:
        return out
    with tempfile.NamedTemporaryFile(dir=target, delete=False) as tmp:
        path = pathlib.Path(tmp.name)
        try:
            request = urllib.request.Request(entry["url"], headers={"User-Agent": "practice-network CI"})
            with urllib.request.urlopen(request, timeout=120) as response:
                while data := response.read(1024 * 1024):
                    tmp.write(data)
            tmp.close()
            if sha256(path) != entry["sha256"] or not zipfile.is_zipfile(path):
                raise RuntimeError(f'{entry["id"]}: changed or invalid JAR')
            path.replace(out)
        finally:
            path.unlink(missing_ok=True)
    return out

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("profile", choices=["api", "servers", "candidates", "libraries", "security", "all"])
    parser.add_argument("--platform", choices=["backend", "proxy"])
    args = parser.parse_args()
    entries = json.loads((ROOT / "infrastructure/artifacts.lock.json").read_text())["artifacts"]
    selected = [e for e in entries if args.profile == "all" or
        (args.profile == "api" and e["kind"] == "api") or
        (args.profile == "servers" and e["kind"] == "server") or
        (args.profile == "candidates" and e["kind"] in ("candidate", "diagnostic", "builder")) or
        (args.profile == "libraries" and e["kind"] == "library") or
        (args.profile == "security" and e["kind"] == "security")]
    for entry in selected:
        if args.platform and entry["platform"] != args.platform:
            continue
        print(f'{entry["id"]}: {fetch(entry).relative_to(ROOT)}')
if __name__ == "__main__":
    main()
