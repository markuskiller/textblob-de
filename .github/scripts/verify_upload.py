"""Verifies that every file in a dist folder is on the package index, unchanged.

Run after the upload: with ``skip-existing`` a re-run succeeds even when a file
was uploaded earlier, so this check makes sure that the index holds exactly the
files of this build (same names, same SHA-256), and all of them.

Usage: ``python verify_upload.py dist`` with INDEX set to https://pypi.org or
https://test.pypi.org. Uses only the standard library.
"""
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.request

PROJECT = "textblob-de"


def sha256(path):
    with open(path, "rb") as fp:
        return hashlib.sha256(fp.read()).hexdigest()


def index_digests(index, version):
    url = "%s/pypi/%s/%s/json" % (index.rstrip("/"), PROJECT, version)
    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            data = json.load(response)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return {}
        raise
    return {f["filename"]: f["digests"]["sha256"] for f in data["urls"]}


def problems(local, remote):
    found = []
    for name, digest in sorted(local.items()):
        if name not in remote:
            found.append("%s is not on the index" % name)
        elif remote[name] != digest:
            found.append("%s differs from the file on the index" % name)
    return found


def main(dist_dir):
    index = os.environ.get("INDEX", "https://pypi.org")
    attempts = int(os.environ.get("ATTEMPTS", "8"))
    wait = int(os.environ.get("WAIT_SECONDS", "15"))
    local = {name: sha256(os.path.join(dist_dir, name))
             for name in os.listdir(dist_dir)
             if name.endswith((".whl", ".tar.gz"))}
    if not local:
        sys.exit("No distribution files in %s" % dist_dir)
    wheels = [name for name in local if name.endswith(".whl")]
    if wheels:
        version = wheels[0].split("-")[1]
    else:
        version = sorted(local)[0][:-len(".tar.gz")].rsplit("-", 1)[1]
    found = []
    for attempt in range(1, attempts + 1):
        try:
            found = problems(local, index_digests(index, version))
        except (OSError, ValueError) as error:  # network or JSON trouble: retry
            found = ["could not read the index: %s" % error]
        if not found:
            print("OK: %d files of %s %s are on %s with matching SHA-256"
                  % (len(local), PROJECT, version, index))
            return 0
        if attempt < attempts:
            time.sleep(wait)
    print("Upload of %s %s to %s is not complete:" % (PROJECT, version, index))
    for problem in found:
        print("  - " + problem)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "dist"))
