Contributing guidelines
=======================

In General
----------

- `PEP 8`_, when sensible.
- Test ruthlessly. Write docs for new features.
- Even more important than Test-Driven Development--*Human-Driven Development*.

.. _`PEP 8`: http://www.python.org/dev/peps/pep-0008/


In Particular
-------------

Questions, Feature Requests, Bug Reports, and Feedback. . .
+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++

. . .should all be reported on the `Github Issue Tracker`_.

.. _`Github Issue Tracker`: https://github.com/markuskiller/textblob-de/issues?state=open


Setting Up for Local Development
++++++++++++++++++++++++++++++++

1. Fork textblob-de on Github. ::

    $ git clone https://github.com/markuskiller/textblob-de.git
    $ cd textblob-de
    
2. (recommended) Create and activate virtual python environment. ::

    $ pip install -U virtualenv
    $ virtualenv tb-de
    $ <activate virtual environment>

3. Install development requirements and run ``setup.py develop``.
   (see `Makefile help <project_makefile.html>`_ for overview of available 
   ``make`` targets)::

    $ make develop


Publishing a Release (Maintainer)
---------------------------------

A release is published by the workflow ``.github/workflows/publish.yml`` when
a GitHub release is published. It uses PyPI Trusted Publishing, so no API
token is needed. The comment at the top of the workflow file describes its
checks.

- A GitHub **pre-release**, tagged on ``dev``, goes to `TestPyPI`_.
- A GitHub **release**, tagged on ``main``, goes to `PyPI`_.
- The tag is the version in ``textblob_de/__init__.py``, without a ``v``
  (``0.4.4``, ``0.4.4rc1``).

.. _`TestPyPI`: https://test.pypi.org/project/textblob-de/
.. _`PyPI`: https://pypi.org/project/textblob-de/


Steps
+++++

1. Set the pre-release version (e.g. ``0.4.5rc1``) in
   ``textblob_de/__init__.py`` and add the section for ``0.4.5`` to
   ``HISTORY.rst``. Run ``make docs``: it updates ``README.md`` and
   ``HISTORY.md``, which are the description on PyPI. Merge the changes into
   ``dev`` by pull request.

2. Create a pre-release on ``dev``::

    $ gh release create 0.4.5rc1 --target dev --prerelease --title "0.4.5rc1" --notes "Release candidate for 0.4.5."

3. When the workflow has finished, look at the page on `TestPyPI`_ and
   install the package from there in a new virtual environment::

    $ pip install --index-url https://test.pypi.org/simple/ --extra-index-url https://pypi.org/simple/ textblob-de==0.4.5rc1

4. If something has to be fixed, fix it by pull request and repeat from step
   1 with the next number (``0.4.5rc2``). A version that is on an index cannot
   be uploaded a second time.

5. Set the final version (``0.4.5``) by pull request into ``dev``. Then merge
   ``dev`` into ``main`` by pull request, with *Create a merge commit*.

6. Create the release on ``main``::

    $ gh release create 0.4.5 --target main --title "0.4.5" --latest --notes-file notes.md

7. The workflow builds and tests the package, then waits. Approve the
   deployment to the environment ``pypi`` on the page of the workflow run
   (*Actions* tab, *Review deployments*). After the upload, the workflow
   compares the files on PyPI with the files it built.

If an upload stops half-way, use *Re-run failed jobs* on the page of the
workflow run. Do not use *Re-run all jobs*.


Protected Branches and Tags
+++++++++++++++++++++++++++

- ``dev`` and ``main`` can only be changed by pull request. *Build wheel* and
  all test jobs must have passed, and all review comments must be resolved.
  This applies to administrators, too. When the list of Python or
  ``TextBlob`` versions in ``.github/workflows/tests.yml`` changes, update the
  required checks of both branches (*Settings > Branches*). A pull request
  waits forever for a required check that no longer exists.
- Tags that start with a digit, i.e. all release tags, cannot be moved or
  deleted (*Settings > Rules > Rulesets > Release tags*). Nobody can bypass
  this rule.


Changing a Release Tag
++++++++++++++++++++++

This is only useful as long as the version is not on PyPI or TestPyPI, for
example when a release was created on the wrong commit and the upload has not
been approved yet. A version that is on an index cannot be replaced: use a
new version number and leave the old tag as it is.

1. Disable the rule: on GitHub, open *Settings > Rules > Rulesets > Release
   tags*, set *Enforcement status* to *Disabled* and save. Or::

    $ gh api -X PUT repos/markuskiller/textblob-de/rulesets/30997333 -f enforcement=disabled

2. Delete the release and its tag, and create the release again on the right
   commit::

    $ gh release delete 0.4.5 --cleanup-tag --yes
    $ gh release create 0.4.5 --target main --title "0.4.5" --latest --notes-file notes.md

3. Enable the rule again: set *Enforcement status* to *Active* and save. Or::

    $ gh api -X PUT repos/markuskiller/textblob-de/rulesets/30997333 -f enforcement=active

4. Check that the rule is active::

    $ gh api repos/markuskiller/textblob-de/rulesets/30997333 --jq .enforcement
