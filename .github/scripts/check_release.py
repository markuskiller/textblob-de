"""Checks run before a GitHub release is published to PyPI or TestPyPI.

* The release tag is the package version, character for character (no
  leading "v"), so that two tags can never stand for the same version.
* The release tag points to the commit that is checked out, the commit of the
  release event. A tag that was moved after the release must not be published.
* A GitHub pre-release has a pre-release version (e.g. 0.4.4rc1) and goes to
  TestPyPI; a stable release has a final version (e.g. 0.4.4) and goes to PyPI.
* A pre-release is tagged on the ``dev`` branch, a stable release on the
  ``main`` branch.

Reads TAG and PRERELEASE from the environment; run from the repository root.
"""
import os
import re
import subprocess
import sys

from packaging.version import Version

BRANCHES = {True: ["dev"], False: ["main"]}


def package_version(path="src/textblob_de/__init__.py"):
    with open(path, encoding="utf-8") as fp:
        match = re.search(r"^__version__ = ['\"]([^'\"]+)['\"]", fp.read(), re.M)
    if not match:
        sys.exit("Could not find __version__ in %s" % path)
    return match.group(1)


def commit(rev):
    """The commit that rev stands for, or None."""
    result = subprocess.run(["git", "rev-parse", "-q", "--verify", rev + "^{commit}"],
                            stdout=subprocess.PIPE, universal_newlines=True)
    return result.stdout.strip() if result.returncode == 0 else None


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
    if tag != version:
        errors.append("Release tag %r is not the package version %r."
                      % (tag, version))
    if commit("refs/tags/" + tag) != commit("HEAD"):
        errors.append("Release tag %r does not point to the commit of this run "
                      "(%s). Was the tag moved?" % (tag, commit("HEAD")))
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
