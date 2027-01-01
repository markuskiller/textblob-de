"""Check the built handbook in real browsers: the player, the language switch, the console.

The script builds both editions (``docs/build.py``) into a temporary
directory and serves the directory on this machine, as Read the Docs serves
it. The handbook holds the wheel that its console installs; the script first
compares that wheel with the one in ``dist/``, which the other jobs test.
Then, in each browser:

* the pages load nothing from another server;
* a recorded example is on the page as text, also without JavaScript, and is
  the recording of ``docs/casts.json``;
* *Play*, *Step*, *Show all* and *Copy input* work, with the mouse and with
  the keyboard; with the setting "reduce motion" there is no *Play*;
* the language switch leads to the same page of the other edition and back;
* the console of the page "textblob-de in the browser" loads nothing before
  the click, then installs the wheel of the handbook, names the next
  statement of the first example below the input field and answers as the
  recording does; when the wheel is missing, it says so in one line
  and offers the button again.

Python for the browser (Pyodide), NLTK and TextBlob are fetched from the
network, as for a reader. ::

    uv build
    uv run --group browser playwright install chromium firefox webkit   # once
    uv run --group browser python tools/check_handbook.py [chromium firefox webkit]

WebKit is the engine of Safari. The hand-out page has its own check,
``tools/check_browser.py``.
"""

import functools
import http.server
import json
import subprocess
import sys
import tempfile
import threading
import time
import zipfile
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
CASTS = json.loads((ROOT / "docs" / "casts.json").read_text(encoding="utf-8"))
BROWSERS = ("chromium", "firefox", "webkit")
# The servers that the console may use after the click, and no other.
PACKAGE_SERVERS = {"cdn.jsdelivr.net", "pypi.org", "files.pythonhosted.org"}
QUIET_PAGES = ("index.html", "quickstart.html", "browser.html", "limits.html", "de/index.html")


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args: object) -> None:
        pass


def files(wheel: Path) -> dict[str, int]:
    """The files of a wheel with their checksums, without the two that name the build tool."""
    with zipfile.ZipFile(wheel) as archive:
        return {
            one.filename: one.CRC
            for one in archive.infolist()
            if not one.filename.endswith((".dist-info/WHEEL", ".dist-info/RECORD"))
        }


def check_wheel(directory: Path, built: Path) -> None:
    """Every edition holds the wheel of ``dist/``, file by file."""
    for folder in ("", "de"):
        wheel = directory / folder / "_static" / built.name
        assert wheel.is_file(), f"the handbook has no {folder}/_static/{built.name}"
        assert files(wheel) == files(built), f"{wheel} differs from {built}"


def transcript(steps: list[dict[str, str]]) -> str:
    """A recording as the page and the console show it."""
    text = ""
    for step in steps:
        first, *rest = step["in"].split("\n")
        text += ">>> " + first + "\n" + "".join("... " + line + "\n" for line in rest)
        text += step["out"]
    return text


class Watch:
    """The requests of a page and what went wrong on it."""

    def __init__(self, page: Any) -> None:
        self.hosts: set[str] = set()
        self.errors: list[str] = []
        self.received = 0
        page.on("request", lambda request: self.hosts.add(urlsplit(request.url).hostname or ""))
        page.on("pageerror", lambda error: self.errors.append(str(error)))
        page.on("requestfailed", lambda request: self.errors.append(f"failed: {request.url}"))
        page.on("response", self.count)

    def count(self, response: Any) -> None:
        if response.status >= 400:
            self.errors.append(f"{response.status} {response.url}")
        self.received += int(response.headers.get("content-length", 0))


def shown(cast: Any) -> int:
    """How many statements of an example are visible."""
    return int(cast.locator(".cast-step").evaluate_all("all => all.filter(e => !e.hidden).length"))


def check_quiet_pages(browser: Any, site: str) -> None:
    page = browser.new_page()
    watch = Watch(page)
    for name in QUIET_PAGES:
        page.goto(site + name, wait_until="networkidle")
    assert watch.hosts == {"127.0.0.1"}, f"pages load from other servers: {watch.hosts}"
    assert not watch.errors, watch.errors
    page.close()


def check_without_javascript(browser: Any, site: str) -> None:
    context = browser.new_context(java_script_enabled=False)
    page = context.new_page()
    page.goto(site + "quickstart.html")
    first = page.locator(".cast").first
    assert first.locator(".cast-body").text_content() == transcript(CASTS["quickstart"][:3])
    assert first.locator("button").count() == 0
    context.close()


def check_player(browser: Any, site: str, name: str) -> None:
    context = browser.new_context()
    if name == "chromium":
        context.grant_permissions(["clipboard-read", "clipboard-write"])
    page = context.new_page()
    watch = Watch(page)
    page.goto(site + "quickstart.html")
    steps = CASTS["quickstart"][:3]
    cast = page.locator(".cast").first
    body = cast.locator(".cast-body")

    # At load: the whole transcript, nothing moves.
    assert body.text_content() == transcript(steps)
    assert shown(cast) == len(steps) and cast.locator(".cast-cursor").count() == 0
    labels = cast.locator("button").all_text_contents()
    assert labels == ["Play", "Step", "Show all", "Copy input"], labels
    assert cast.get_by_role("button", name="Show all").is_disabled()
    assert cast.locator(".cast-controls").get_attribute("role") == "group"
    assert body.get_attribute("tabindex") == "0"

    # Step, with the mouse and then with the keyboard, to the end.
    step = cast.get_by_role("button", name="Step")
    status = cast.locator(".cast-status")
    step.click()
    assert shown(cast) == 1 and status.text_content() == "Input 1 of 3"
    assert cast.get_by_role("button", name="Show all").is_enabled()
    step.focus()
    presses = 0
    while status.text_content() != "The example is complete.":
        page.keyboard.press("Enter")
        presses += 1
        assert presses < 20, "Step does not come to an end"
    assert shown(cast) == len(steps) and body.text_content() == transcript(steps)

    # Play types the input and ends with the whole transcript.
    play = cast.get_by_role("button", name="Play")
    play.click()
    assert body.get_attribute("aria-busy") == "true" and play.is_disabled()
    cast.locator(".cast-status", has_text="The example is complete.").wait_for(timeout=60_000)
    assert body.get_attribute("aria-busy") is None and play.is_enabled()
    assert body.text_content() == transcript(steps)

    # Show all stops a replay at once.
    play.click()
    cast.get_by_role("button", name="Show all").click()
    assert shown(cast) == len(steps) and body.text_content() == transcript(steps)
    assert body.get_attribute("aria-busy") is None
    page.wait_for_timeout(500)
    assert body.text_content() == transcript(steps), "the stopped replay went on"

    # Copy input: the statements without prompts and output.
    cast.get_by_role("button", name="Copy input").click()
    page.wait_for_function(
        "element => element.textContent !== ''", arg=status.element_handle(), timeout=10_000
    )
    if name == "chromium":
        assert status.text_content() == "The input is copied."
        # Windows hands the clipboard back with its own line ends.
        copied = page.evaluate("navigator.clipboard.readText()").replace("\r\n", "\n")
        assert copied == "".join(one["in"] + "\n" for one in steps), copied
    else:
        assert status.text_content() in {"The input is copied.", "Copying is not possible here."}

    # The language switch: the same page in German, and back.
    page.locator(".handbook-languages a[hreflang=de]").first.click()
    page.wait_for_url("**/de/quickstart.html")
    assert page.locator("html").get_attribute("lang") == "de"
    german = page.locator(".cast").first
    assert german.locator("button").all_text_contents() == [
        "Abspielen",
        "Schritt",
        "Alles zeigen",
        "Eingabe kopieren",
    ]
    assert german.locator(".cast-body").text_content() == transcript(steps)
    page.locator(".handbook-languages a[hreflang=en]").first.click()
    page.wait_for_url("**/quickstart.html")
    assert page.locator("html").get_attribute("lang") == "en"
    assert not watch.errors, watch.errors
    context.close()


def check_reduced_motion(browser: Any, site: str) -> None:
    context = browser.new_context(reduced_motion="reduce")
    page = context.new_page()
    page.goto(site + "quickstart.html")
    cast = page.locator(".cast").first
    assert not cast.locator(".cast-play").is_visible(), "Play is offered with reduced motion"
    cast.get_by_role("button", name="Step").click()
    assert shown(cast) == 1
    context.close()


def check_console_failure(browser: Any, site: str) -> None:
    """The wheel is not there: one line says so, and the button is offered again."""
    page = browser.new_page()
    page.route("**/_static/*.whl", lambda route: route.fulfill(status=404))
    page.goto(site + "browser.html", wait_until="networkidle")
    root = page.locator(".live-console")
    button = root.get_by_role("button", name="Start the console")
    button.click()
    status = root.locator(".console-error")
    status.wait_for(timeout=300_000)
    text = status.text_content() or ""
    assert text.startswith("Loading failed: ") and text.endswith("see below on this page."), text
    assert "Traceback" not in text and 'File "' not in text and len(text) < 400, text
    assert button.is_enabled()
    page.close()


def check_console(browser: Any, site: str) -> tuple[float, int]:
    page = browser.new_page()
    watch = Watch(page)

    # The German page says the same, in German; it is not started here.
    page.goto(site + "de/browser.html", wait_until="networkidle")
    assert "Konsole starten (lädt etwa 9 MB)" in page.locator(".console-start").inner_text()

    page.goto(site + "browser.html", wait_until="networkidle")
    root = page.locator(".live-console")
    intro = root.locator(".console-intro").inner_text()
    assert all(server in intro for server in PACKAGE_SERVERS) and "9 MB" in intro
    assert watch.hosts == {"127.0.0.1"}, f"loaded before the click: {watch.hosts}"
    assert page.evaluate("typeof loadPyodide") == "undefined"

    start = time.perf_counter()
    root.get_by_role("button", name="Start the console").click()
    root.locator(".console-status", has_text="Ready.").wait_for(timeout=300_000)
    seconds = time.perf_counter() - start
    assert watch.hosts <= PACKAGE_SERVERS | {"127.0.0.1"}, watch.hosts
    received = watch.received

    # The first example of the handbook. The console names the next statement
    # below the input field; it stays there while something else is typed, and
    # *Insert* puts it into the field. One statement is typed by hand.
    entry = root.get_by_label("Python input")
    log = root.get_by_role("log")
    suggestion = root.locator(".console-next-code")
    steps = CASTS["start"]
    assert entry.input_value() == steps[0]["in"] == suggestion.text_content()
    assert entry.evaluate("element => element === document.activeElement")
    assert entry.get_attribute("placeholder") is None
    entry.press("Enter")
    for number, step in enumerate(steps[1:], start=1):
        assert suggestion.text_content() == step["in"]
        entry.press_sequentially("blob")
        assert suggestion.text_content() == step["in"], "typing removed the suggestion"
        if number == 2:
            entry.fill(step["in"])
        else:
            root.get_by_role("button", name="Insert").click()
            assert entry.evaluate("element => element === document.activeElement")
        assert entry.input_value() == step["in"]
        entry.press("Enter")
    assert log.text_content() == transcript(steps), log.text_content()
    assert root.get_by_role("button", name="Insert").count() == 0
    assert "Those were the examples." in (root.locator(".console-next").text_content() or "")

    # A statement of several lines: an empty line completes it.
    entry.fill("for n in range(2):")
    entry.press("Enter")
    assert entry.input_value() == "for n in range(2):\n"
    assert "goes on" in (root.locator(".console-status").text_content() or "")
    entry.press_sequentially("    print(n)")
    entry.press("Enter")
    entry.press("Enter")
    assert (log.text_content() or "").endswith(">>> for n in range(2):\n...     print(n)\n0\n1\n")

    # A mistake is shown as Python shows it; the arrow brings the input back.
    entry.fill("1 / 0")
    entry.press("Enter")
    assert (log.text_content() or "").endswith(
        ">>> 1 / 0\nTraceback (most recent call last):\n  ...\nZeroDivisionError: division by zero\n"
    )
    entry.press("ArrowUp")
    assert entry.input_value() == "1 / 0"
    entry.fill("print(")
    root.get_by_role("button", name="Run").click()
    assert "SyntaxError" in (log.text_content() or "").rsplit(">>> ", 1)[1]
    assert watch.received == received, "a statement downloaded something"
    assert not watch.errors, watch.errors
    page.close()
    return seconds, received


def main() -> int:
    names = sys.argv[1:] or list(BROWSERS)
    wheels = sorted((ROOT / "dist").glob("textblob_de-*.whl"))
    if len(wheels) != 1:
        raise SystemExit("dist/ must hold exactly one wheel; run 'uv build' first")
    with tempfile.TemporaryDirectory() as directory:
        build = [sys.executable, str(ROOT / "docs" / "build.py"), "--out", directory]
        subprocess.run(build, check=True)
        check_wheel(Path(directory), wheels[0])
        handler = functools.partial(Quiet, directory=directory)
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        site = f"http://127.0.0.1:{server.server_port}/"
        try:
            with sync_playwright() as playwright:
                for name in names:
                    browser = getattr(playwright, name).launch()
                    try:
                        check_quiet_pages(browser, site)
                        check_without_javascript(browser, site)
                        check_player(browser, site, name)
                        check_reduced_motion(browser, site)
                        check_console_failure(browser, site)
                        seconds, received = check_console(browser, site)
                    finally:
                        browser.close()
                    print(
                        f"{name}: ok; console ready after {seconds:.1f} s, "
                        f"{received / 1e6:.1f} MB received"
                    )
        finally:
            server.shutdown()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
