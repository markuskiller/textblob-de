"""Checks run before a GitHub release is published to PyPI or TestPyPI.

* The release tag is the package version, character for character (no
  leading "v"), so that two tags can never stand for the same version.
* The release tag points to the commit that is checked out, the commit of the
  release event. A tag that was moved after the release must not be published.
* A GitHub pre-release has a pre-release version (e.g. 0.4.4rc1) and goes to
  TestPyPI; a stable release has a final version (e.g. 0.4.4) and goes to PyPI.
* A pre-release is tagged on the ``dev`` branch, a stable release on the
  ``main`` branch.
* The copyright line of ``LICENSE`` ends in the current year, the year of
  publication. ``python tools/update_year.py`` sets it.

Reads TAG and PRERELEASE from the environment; run from the repository root.
"""

import datetime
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
        sys.exit(f"Could not find __version__ in {path}")
    return match.group(1)


def license_last_year(path="LICENSE"):
    """The last year of the copyright line of LICENSE, or None."""
    with open(path, encoding="utf-8") as fp:
        match = re.match(r"Copyright \d{4}-(\d{4}) ", fp.readline())
    return int(match.group(1)) if match else None


def commit(rev):
    """The commit that rev stands for, or None."""
    result = subprocess.run(
        ["git", "rev-parse", "-q", "--verify", rev + "^{commit}"],
        stdout=subprocess.PIPE,
        text=True,
    )
    return result.stdout.strip() if result.returncode == 0 else None


def on_branch(branch):
    ref = f"refs/remotes/origin/{branch}"
    if (
        subprocess.call(["git", "rev-parse", "-q", "--verify", ref], stdout=subprocess.DEVNULL)
        != 0
    ):
        return False
    return subprocess.call(["git", "merge-base", "--is-ancestor", "HEAD", ref]) == 0


def main():
    tag = os.environ["TAG"]
    prerelease = os.environ["PRERELEASE"].strip().lower() == "true"
    version = package_version()
    errors = []
    if tag != version:
        errors.append(f"Release tag {tag!r} is not the package version {version!r}.")
    if commit("refs/tags/" + tag) != commit("HEAD"):
        errors.append(
            "Release tag {!r} does not point to the commit of this run "
            "({}). Was the tag moved?".format(tag, commit("HEAD"))
        )
    if Version(version).is_prerelease != prerelease:
        if prerelease:
            errors.append(
                "A GitHub pre-release needs a pre-release version such "
                f"as 0.4.4rc1, not {version!r}."
            )
        else:
            errors.append(
                f"A stable GitHub release needs a final version, not {version!r}. "
                "Mark the release as pre-release to publish to TestPyPI."
            )
    branches = BRANCHES[prerelease]
    if not any(on_branch(b) for b in branches):
        errors.append(
            "The tagged commit is not on {}; a {} must be created from that branch.".format(
                " or ".join(branches), "pre-release" if prerelease else "stable release"
            )
        )
    year = datetime.datetime.now(datetime.timezone.utc).year
    if license_last_year() != year:
        errors.append(
            f"The copyright line of LICENSE does not end in {year}, the year of this release. "
            "Run 'python tools/update_year.py', merge the change and release the next version."
        )
    target = "TestPyPI" if prerelease else "PyPI"
    if errors:
        print(f"Not publishing {version} to {target}:")
        for error in errors:
            print("  - " + error)
        return 1
    print(f"OK: version {version}, tag {tag}, target {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
