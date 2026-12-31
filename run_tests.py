#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""The main test runner script.

Usage: ::

    python run_tests.py

Skip slow tests: ::

    python run_tests.py fast

Code imported from ``textblob-fr`` sample extension.

:repo: `https://github.com/sloria/textblob-fr`_
:source: run_tests.py
:version: 2013-09-18 (1a8438b5ea)

"""
from __future__ import unicode_literals
import nose
import subprocess
import sys

from nose.plugins import Plugin

from textblob_de.compat import PY2, PY26


class CountTests(Plugin):

    """Remembers how many tests ran: a run without tests must not pass."""

    name = "count-tests"
    tests_run = 0

    def configure(self, options, conf):
        self.enabled = True

    def finalize(self, result):
        self.tests_run = result.testsRun


def main():
    args = get_argv()
    counter = CountTests()
    success = nose.run(argv=args, addplugins=[counter])
    if success and not counter.tests_run:
        print("No tests were run.")
        success = False
    # The golden test is a pytest module (fixtures), which pynose cannot run.
    golden = subprocess.call(
        [sys.executable, "-m", "pytest", "-q", "tests/test_golden.py"])
    sys.exit(0) if success and golden == 0 else sys.exit(1)


def get_argv():
    # --traverse-namespace: without it, pynose finds no tests on Windows. It
    # compares a lower-cased path with a path that has its capitals restored.
    # test_golden.py is run with pytest, see main().
    args = [sys.argv[0], "--traverse-namespace", "--exclude=test_golden"]
    attr_conditions = []  # Use nose's attribselect plugin to filter tests
    if "force-all" in sys.argv:
        # Don't exclude any tests
        return args
    if PY26:
        # Exclude tests that don't work on python2.6
        attr_conditions.append("not py27_only")
    if not PY2:
        # Exclude tests that only work on python2
        attr_conditions.append("not py2_only")
    if "fast" in sys.argv:
        attr_conditions.append("not slow")

    attr_expression = " and ".join(attr_conditions)
    if attr_expression:
        args.extend(["-A", attr_expression])
    return args


if __name__ == '__main__':
    main()
