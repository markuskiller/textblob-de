"""Verifies that the package index holds exactly the files of this build.

Run after the upload: with ``skip-existing`` a re-run succeeds even when a file
was uploaded earlier, so this check makes sure that

* the dist folder holds one wheel and one sdist of the same version,
* the index holds these two files and no others for that version, and
* each file on the index has the SHA-256 of the local file.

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
SDIST = ".tar.gz"
WHEEL = ".whl"


def sha256(path):
    with open(path, "rb") as fp:
        return hashlib.sha256(fp.read()).hexdigest()


def file_version(name):
    """Version in a file name: name-VERSION.tar.gz or name-VERSION-tags.whl."""
    if name.endswith(WHEEL):
        return name.split("-")[1]
    return name[:-len(SDIST)].rsplit("-", 1)[1]


def local_problems(names):
    """Problems with the set of local files: one wheel, one sdist, one version."""
    found = []
    for kind, suffix in (("wheel", WHEEL), ("sdist", SDIST)):
        count = len([name for name in names if name.endswith(suffix)])
        if count != 1:
            found.append("expected one %s, found %d" % (kind, count))
    others = sorted(name for name in names if not name.endswith((WHEEL, SDIST)))
    if others:
        found.append("unexpected files: %s" % ", ".join(others))
    if not found:
        versions = sorted(set(file_version(name) for name in names))
        if len(versions) != 1:
            found.append("files of different versions: %s" % ", ".join(versions))
    return found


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
    for name in sorted(set(remote) - set(local)):
        found.append("%s is on the index, but not in this build" % name)
    return found


def main(dist_dir):
    index = os.environ.get("INDEX", "https://pypi.org")
    attempts = int(os.environ.get("ATTEMPTS", "8"))
    wait = int(os.environ.get("WAIT_SECONDS", "15"))
    names = sorted(os.listdir(dist_dir))
    found = local_problems(names)
    if found:
        print("The files in %s are not one build of %s:" % (dist_dir, PROJECT))
        for problem in found:
            print("  - " + problem)
        return 1
    local = {name: sha256(os.path.join(dist_dir, name)) for name in names}
    version = file_version(names[0])
    for attempt in range(1, attempts + 1):
        try:
            found = problems(local, index_digests(index, version))
        except (OSError, ValueError) as error:  # network or JSON trouble: retry
            found = ["could not read the index: %s" % error]
        if not found:
            print("OK: %s holds exactly the %d files of %s %s, with matching SHA-256"
                  % (index, len(local), PROJECT, version))
            return 0
        if attempt < attempts:
            time.sleep(wait)
    print("%s does not hold exactly the files of this build of %s %s:"
          % (index, PROJECT, version))
    for problem in found:
        print("  - " + problem)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "dist"))
