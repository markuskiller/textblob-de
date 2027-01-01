# Contributing guidelines

## In General

- [PEP 8](https://peps.python.org/pep-0008/), when sensible.
- Test ruthlessly. Write docs for new features.
- Even more important than Test-Driven Development: *Human-Driven Development*.

## In Particular

### Questions, Feature Requests, Bug Reports, and Feedback

They should all be reported on the [GitHub Issue Tracker](https://github.com/markuskiller/textblob-de/issues).

### Setting Up for Local Development

1. Fork textblob-de on GitHub and clone your fork.

   ```
   $ git clone https://github.com/<your-name>/textblob-de.git
   $ cd textblob-de
   ```

2. Install [uv](https://docs.astral.sh/uv/) and create the environment.

   ```
   $ uv sync
   ```

3. Run the tests.

   ```
   $ uv run pytest
   ```

All other commands (lint, docs preview, package build, golden file) are listed in [AGENTS.md](https://github.com/markuskiller/textblob-de/blob/dev/AGENTS.md). That file is written for coding agents and for humans alike.

Pull requests go to the `dev` branch. Every pull request adds its changes to `CHANGELOG.md`.

## Publishing a Release (Maintainer)

A release is published by the workflow `.github/workflows/publish.yml` when a GitHub release is published. It uses PyPI Trusted Publishing, so no API token is needed. The comment at the top of the workflow file describes its checks.

- A GitHub **pre-release**, tagged on `dev`, goes to [TestPyPI](https://test.pypi.org/project/textblob-de/).
- A GitHub **release**, tagged on `main`, goes to [PyPI](https://pypi.org/project/textblob-de/).
- The tag is the version in `src/textblob_de/__init__.py`, without a `v` (`0.4.4`, `0.4.4rc1`).

### Steps

1. Set the pre-release version (e.g. `0.4.5rc1`) in `src/textblob_de/__init__.py` and add the section for `0.4.5` to `CHANGELOG.md`. Merge the changes into `dev` by pull request. `README.md` is the description on PyPI; its examples are recordings (`uv run python tools/record_casts.py --readme` writes their output).

   In the same pull request, run `uv run python tools/update_year.py`. It sets the last year of the copyright line in `LICENSE` to the current year (in most releases it changes nothing). The workflow refuses to publish a release whose `LICENSE` does not end in the year of publication.

2. Create a pre-release on `dev`:

   ```
   $ gh release create 0.4.5rc1 --target dev --prerelease --title "0.4.5rc1" --notes "Release candidate for 0.4.5."
   ```

3. When the workflow has finished, look at the page on [TestPyPI](https://test.pypi.org/project/textblob-de/) and install the package from there in a new virtual environment:

   ```
   $ pip install --index-url https://test.pypi.org/simple/ --extra-index-url https://pypi.org/simple/ textblob-de==0.4.5rc1
   ```

4. If something has to be fixed, fix it by pull request and repeat from step 1 with the next number (`0.4.5rc2`). A version that is on an index cannot be uploaded a second time.

5. Set the final version (`0.4.5`) by pull request into `dev`. Then merge `dev` into `main` by pull request, with *Create a merge commit*.

6. Create the release on `main`:

   ```
   $ gh release create 0.4.5 --target main --title "0.4.5" --latest --notes-file notes.md
   ```

7. The workflow builds and tests the package, then waits. Approve the deployment to the environment `pypi` on the page of the workflow run (*Actions* tab, *Review deployments*). After the upload, the workflow compares the files on PyPI with the files it built.

If an upload stops half-way, use *Re-run failed jobs* on the page of the workflow run. Do not use *Re-run all jobs*.

### Sentence Rules

The default tokenizer splits sentences by rule (`src/textblob_de/_sentences.py`): a list of abbreviations (`src/textblob_de/data/de-abbreviations.txt`) and the rules R1 to R8. A change to the rules or the list changes output, so it needs figures:

1. Nothing from a text that a rule was tuned on enters the repository: no sentences, no excerpts, no derived tables. Tests use sentences written for them.
2. `python benchmarks/sentences.py` measures the *development sets* (the test files of four German Universal Dependencies treebanks and the two dialogue texts in `tests/data`). Their errors may be read (`--errors GSD`). `--heldout` measures sentences from two training files; only its totals are looked at, never its errors.
3. A rule is accepted if it states a general convention of written German, repairs at least five development errors, causes no new development error and does not raise the held-out error total (false splits plus missed boundaries). No rule for a single word or a single case.
4. An abbreviation is only added to the list if it is not also an ordinary word or a first name that can end a sentence (`max`, `art`, `so`, `dir`, `mag`, `jan`, ...): an abbreviation of the list never ends a sentence before a noun.
5. The pull request reports the table before and after, and regenerates `tests/data/golden.json` and `benchmarks/results/`.

### Protected Branches and Tags

- `dev` and `main` can only be changed by pull request. The check *CI passed* must be green, and all review comments must be resolved. This applies to administrators, too. *CI passed* is the last job of `.github/workflows/tests.yml`; it fails unless every other job of that workflow has succeeded. It is the only required check, so the list of required checks (*Settings > Branches*) stays the same when Python versions, platforms or jobs are added or removed. A new job must be added to the `needs` list of *CI passed*.
- Tags that start with a digit, i.e. all release tags, cannot be moved or deleted (*Settings > Rules > Rulesets > Release tags*). Nobody can bypass this rule.

### Changing a Release Tag

This is only useful as long as the version is not on PyPI or TestPyPI, for example when a release was created on the wrong commit and the upload has not been approved yet. A version that is on an index cannot be replaced: use a new version number and leave the old tag as it is.

1. Cancel the workflow run of the old tag. A run that waits for approval would still upload the files of the old commit, under a version whose tag then points elsewhere:

   ```
   $ gh run list --workflow publish.yml --limit 5
   $ gh run cancel <run id>
   ```

   Never approve a run that was started before the tag was changed. As a second safeguard, the upload jobs compare the tag with the commit of their run and stop if they differ.

2. Disable the rule: on GitHub, open *Settings > Rules > Rulesets > Release tags*, set *Enforcement status* to *Disabled* and save. Or:

   ```
   $ gh api -X PUT repos/markuskiller/textblob-de/rulesets/30997333 -f enforcement=disabled
   ```

   From here on, release tags are unprotected. Go through steps 3 to 5 without a break. **If step 3 fails or you stop for any reason, do steps 4 and 5 first**, then look for the cause.

3. Delete the release and its tag, and create the release again on the right commit:

   ```
   $ gh release delete 0.4.5 --cleanup-tag --yes
   $ gh release create 0.4.5 --target main --title "0.4.5" --latest --notes-file notes.md
   ```

4. Enable the rule again: set *Enforcement status* to *Active* and save. Or:

   ```
   $ gh api -X PUT repos/markuskiller/textblob-de/rulesets/30997333 -f enforcement=active
   ```

5. Check that the rule is active. The procedure is not finished before this command prints `active`:

   ```
   $ gh api repos/markuskiller/textblob-de/rulesets/30997333 --jq .enforcement
   ```
