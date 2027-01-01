"""Compares the files of this build with the files on the package index.

After the upload (``python verify_upload.py dist``): with ``skip-existing`` a
re-run succeeds even when a file was uploaded earlier, so this check makes sure
that

* the dist folder holds one wheel and one sdist of the same version,
* the index holds these two files and no others for that version, and
* each file on the index has the SHA-256 of the local file.

Before the upload (``python verify_upload.py --before-upload dist``): the index
may hold none, one or both of the files, but no file that differs from this
build. A file on the index can never be replaced, so a build that differs from
what is already there must not add its files to it.

The index is asked twice, through its JSON API and through the simple API that
installers use, and each answer is checked on its own. One of them may lag
behind after an upload; a file that only one of them lists still counts.

INDEX is https://pypi.org or https://test.pypi.org. Uses only the standard
library.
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
    return name[: -len(SDIST)].rsplit("-", 1)[1]


def local_problems(names):
    """Problems with the set of local files: one wheel, one sdist, one version."""
    found = []
    for kind, suffix in (("wheel", WHEEL), ("sdist", SDIST)):
        count = len([name for name in names if name.endswith(suffix)])
        if count != 1:
            found.append(f"expected one {kind}, found {count}")
    others = sorted(name for name in names if not name.endswith((WHEEL, SDIST)))
    if others:
        found.append("unexpected files: {}".format(", ".join(others)))
    if not found:
        versions = sorted(set(file_version(name) for name in names))
        if len(versions) != 1:
            found.append("files of different versions: {}".format(", ".join(versions)))
    return found


def fetch_json(url, accept="application/json"):
    """The JSON document at url, or None if the index answers 404."""
    request = urllib.request.Request(url, headers={"Accept": accept})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None
        raise


def release_listing(index, version):
    """Files of the version according to the JSON API: {name: sha256}."""
    data = fetch_json(f"{index}/pypi/{PROJECT}/{version}/json")
    if data is None:
        return {}
    return {f["filename"]: f["digests"]["sha256"] for f in data["urls"]}


def simple_listing(index, version):
    """Files of the version according to the simple API (PEP 691)."""
    data = fetch_json(f"{index}/simple/{PROJECT}/", accept="application/vnd.pypi.simple.v1+json")
    listing = {}
    for f in (data or {}).get("files", []):
        name = f["filename"]
        try:
            if name.endswith((WHEEL, SDIST)) and file_version(name) == version:
                listing[name] = f["hashes"].get("sha256")
        except IndexError:  # a file name of another form: not of this build
            pass
    return listing


LISTINGS = (("JSON API", release_listing), ("simple API", simple_listing))


def problems(local, remote, complete=True):
    """Differences between this build and the index.

    With ``complete=False`` a file that is not on the index yet is no problem.
    """
    found = []
    for name, digest in sorted(local.items()):
        if name not in remote:
            if complete:
                found.append(f"{name} is not on the index")
        elif remote[name] != digest:
            found.append(f"{name} differs from the file on the index")
    for name in sorted(set(remote) - set(local)):
        found.append(f"{name} is on the index, but not in this build")
    return found


def main(dist_dir, before_upload=False):
    index = os.environ.get("INDEX", "https://pypi.org").rstrip("/")
    attempts = int(os.environ.get("ATTEMPTS", "8"))
    wait = int(os.environ.get("WAIT_SECONDS", "15"))
    names = sorted(os.listdir(dist_dir))
    found = local_problems(names)
    if found:
        print(f"The files in {dist_dir} are not one build of {PROJECT}:")
        for problem in found:
            print("  - " + problem)
        return 1
    local = {name: sha256(os.path.join(dist_dir, name)) for name in names}
    version = file_version(names[0])
    for attempt in range(1, attempts + 1):
        # After an upload the index may need a moment. Before an upload a
        # conflict will not go away, so only a failed request is tried again.
        retry = not before_upload
        try:
            found, there = [], set()
            for label, listing in LISTINGS:
                remote = listing(index, version)
                there.update(remote)
                found.extend(
                    f"{problem} ({label})"
                    for problem in problems(local, remote, complete=not before_upload)
                )
        except (OSError, ValueError, KeyError) as error:  # network or JSON trouble: retry
            found = [f"could not read the index: {error}"]
            retry = True
        if not found and before_upload:
            print(
                f"OK: {index} holds no files of {PROJECT} {version} that differ from this "
                f"build ({len(there)} of {len(local)} are already there, unchanged)"
            )
            return 0
        if not found:
            print(
                f"OK: {index} holds exactly the {len(local)} files of {PROJECT} {version}, "
                "with matching SHA-256"
            )
            return 0
        if not retry or attempt == attempts:
            break
        time.sleep(wait)
    if before_upload:
        print(f"Not uploading: {index} and this build of {PROJECT} {version} do not fit together:")
    else:
        print(f"{index} does not hold exactly the files of this build of {PROJECT} {version}:")
    for problem in found:
        print("  - " + problem)
    if before_upload:
        print("Files on the index cannot be replaced. Publish a new version.")
    return 1


if __name__ == "__main__":
    arguments = [arg for arg in sys.argv[1:] if arg != "--before-upload"]
    sys.exit(
        main(
            arguments[0] if arguments else "dist", before_upload="--before-upload" in sys.argv[1:]
        )
    )
