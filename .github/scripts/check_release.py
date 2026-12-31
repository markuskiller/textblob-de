"""Checks run before a GitHub release is published to PyPI or TestPyPI.

* The release tag equals the package version (a leading "v" is ignored).
* A GitHub pre-release has a pre-release version (e.g. 0.4.4rc1) and goes to
  TestPyPI; a stable release has a final version (e.g. 0.4.4) and goes to PyPI.
* A pre-release is tagged on the ``dev`` branch, a stable release on the
  ``main`` (or ``master``) branch.

Reads TAG and PRERELEASE from the environment; run from the repository root.
"""
import os
import re
import subprocess
import sys

from packaging.version import InvalidVersion, Version

BRANCHES = {True: ["dev"], False: ["main", "master"]}


def package_version(path="textblob_de/__init__.py"):
    with open(path, encoding="utf-8") as fp:
        match = re.search(r"^__version__ = ['\"]([^'\"]+)['\"]", fp.read(), re.M)
    if not match:
        sys.exit("Could not find __version__ in %s" % path)
    return match.group(1)


def on_branch(branch):
    ref = "refs/remotes/origin/%s" % branch
    if subprocess.call(["git", "rev-parse", "-q", "--verify", ref],
                       stdout=subprocess.DEVNULL) != 0:
        return False
    return subprocess.call(["git", "merge-base", "--is-ancestor", "HEAD", ref]) == 0


def main():
    tag = os.environ["TAG"]
    prerelease = os.environ["PRERELEASE"].strip().lower() == "true"
    version = package_version()
    errors = []
    try:
        if Version(tag[1:] if tag.startswith("v") else tag) != Version(version):
            errors.append("Release tag %r does not match the package version %r."
                          % (tag, version))
    except InvalidVersion:
        errors.append("Release tag %r is not a valid version." % tag)
    if Version(version).is_prerelease != prerelease:
        if prerelease:
            errors.append("A GitHub pre-release needs a pre-release version such "
                          "as 0.4.4rc1, not %r." % version)
        else:
            errors.append("A stable GitHub release needs a final version, not %r. "
                          "Mark the release as pre-release to publish to TestPyPI."
                          % version)
    branches = BRANCHES[prerelease]
    if not any(on_branch(b) for b in branches):
        errors.append("The tagged commit is not on %s; a %s must be created from "
                      "that branch." % (" or ".join(branches),
                                        "pre-release" if prerelease else "stable release"))
    target = "TestPyPI" if prerelease else "PyPI"
    if errors:
        print("Not publishing %s to %s:" % (version, target))
        for error in errors:
            print("  - " + error)
        return 1
    print("OK: version %s, tag %s, target %s" % (version, tag, target))
    return 0


if __name__ == "__main__":
    sys.exit(main())
