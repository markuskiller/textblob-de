"""Settings for all tests.

In a browser (Pyodide, ``sys.platform == "emscripten"``) a Python program can
start neither another process nor a thread. The tests that need one carry the
marker ``subprocess`` or ``threads`` and are skipped there; every other test
runs in the browser too (``tools/pyodide/run_tests.mjs``).
"""

import sys

import pytest

NOT_IN_A_BROWSER = {
    "subprocess": "a Python program in a browser cannot start another process",
    "threads": "a Python program in a browser cannot start a thread",
}


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    if sys.platform != "emscripten":
        return
    for item in items:
        for marker, reason in NOT_IN_A_BROWSER.items():
            if item.get_closest_marker(marker):
                item.add_marker(pytest.mark.skip(reason=reason))
