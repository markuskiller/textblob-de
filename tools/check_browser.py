"""Run the hand-out page ``docs/browser/textblob-de-im-browser.html`` in real browsers.

The page and the built wheel are served from a temporary directory on this
machine; the page installs that wheel (``?wheel=...``) instead of the release
on PyPI. Pyodide, NLTK and TextBlob are fetched from the network as for a
reader. For each browser the script clicks "Ausführen", waits for the result
and compares the output with what the same program prints here. It prints how long the first
run took and how many bytes the browser received. ::

    uv build
    uv run --group browser playwright install chromium firefox webkit   # once
    uv run --group browser python tools/check_browser.py [chromium firefox webkit]

WebKit is the engine of Safari. The script fails if a browser reports an
error, a request fails, or the output differs.
"""

import base64
import contextlib
import functools
import hashlib
import html
import http.server
import io
import re
import shutil
import sys
import tempfile
import threading
import time
import urllib.request
from pathlib import Path
from typing import Any

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "docs" / "browser" / "textblob-de-im-browser.html"
BROWSERS = ("chromium", "firefox", "webkit")
SECOND_PROGRAM = """from textblob_de import LexiconAnalyzer
print(LexiconAnalyzer().analyze("Das Essen war nicht gut :-("))
print(1 / 0)
"""


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args: object) -> None:
        pass


def example_output() -> str:
    """What the program in the page prints with the package of this environment."""
    html_text = PAGE.read_text(encoding="utf-8")
    program = re.search(r'<textarea id="program"[^>]*>(.*?)</textarea>', html_text, re.DOTALL)
    assert program, "the page has no program"
    printed = io.StringIO()
    with contextlib.redirect_stdout(printed):
        exec(html.unescape(program.group(1)), {})  # noqa: S102 (the project's own example)
    return printed.getvalue().strip()


def check_integrity() -> None:
    """The integrity value in the page belongs to the pinned pyodide.js."""
    page = PAGE.read_text(encoding="utf-8")
    address = re.search(r'const PYODIDE = "([^"]+)"', page)
    integrity = re.search(r'const PYODIDE_INTEGRITY = "sha384-([^"]+)"', page)
    assert address and integrity, "the page does not name Pyodide and its integrity value"
    with urllib.request.urlopen(address.group(1) + "pyodide.js", timeout=60) as response:  # noqa: S310
        digest = base64.b64encode(hashlib.sha384(response.read()).digest()).decode()
    assert digest == integrity.group(1), f"integrity value of pyodide.js is sha384-{digest}"


def check(browser_type: Any, address: str, expected: str) -> tuple[float, int]:
    browser = browser_type.launch()
    try:
        page = browser.new_page()
        errors: list[str] = []
        received = [0]

        def count(response: Any) -> None:
            if response.status >= 400:
                errors.append(f"{response.status} {response.url}")
            received[0] += int(response.headers.get("content-length", 0))

        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("response", count)
        page.on("requestfailed", lambda request: errors.append(f"failed: {request.url}"))
        page.goto(address)
        assert page.locator("html").get_attribute("lang") == "de"
        assert received[0] < 50_000, "the page loads something before the click"

        start = time.perf_counter()
        page.get_by_role("button", name="Ausführen").click()
        page.locator("#status", has_text="Fertig").wait_for(timeout=300_000)
        seconds = time.perf_counter() - start
        output = page.locator("#output").inner_text()
        assert output.strip() == expected, (
            f"output in the browser:\n{output}\nexpected:\n{expected}"
        )

        # A second program: no new download, and a Python error is shown as text.
        before = received[0]
        page.locator("#program").fill(SECOND_PROGRAM)
        page.locator("#program").press("Control+Enter")
        page.locator("#status.error", has_text="Fehler").wait_for(timeout=60_000)
        output = page.locator("#output").inner_text()
        assert "Sentiment(polarity=-1.0, subjectivity=0.5)" in output, output
        assert "ZeroDivisionError" in output, output
        assert received[0] == before, "the second run downloaded something"
        assert not errors, errors
        return seconds, before
    finally:
        browser.close()


def main() -> int:
    names = sys.argv[1:] or list(BROWSERS)
    wheels = sorted((ROOT / "dist").glob("textblob_de-*.whl"))
    if len(wheels) != 1:
        raise SystemExit("dist/ must hold exactly one wheel; run 'uv build' first")
    check_integrity()
    expected = example_output()
    with tempfile.TemporaryDirectory() as directory:
        shutil.copy(PAGE, directory)
        shutil.copy(wheels[0], directory)
        handler = functools.partial(Quiet, directory=directory)
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        address = f"http://127.0.0.1:{server.server_port}/{PAGE.name}?wheel={wheels[0].name}"
        try:
            with sync_playwright() as playwright:
                for name in names:
                    seconds, received = check(getattr(playwright, name), address, expected)
                    print(
                        f"{name}: ok, first result after {seconds:.1f} s, "
                        f"{received / 1e6:.1f} MB received"
                    )
        finally:
            server.shutdown()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
