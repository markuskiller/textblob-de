"""The directive ``{cast} NAME``: show a recorded example of the handbook.

The recordings are in ``docs/casts.json``, written by
``tools/record_casts.py``. The directive puts the whole transcript on the
page as text, so that it can be read without JavaScript; the script
``_static/handbook.js`` adds the buttons that replay it.

    ```{cast} quickstart-blob
    ```

    ```{cast} quickstart-blob
    :steps: 1-3
    ```

``:steps:`` shows a part of a recording: ``2`` is the second statement,
``2-4`` the second to the fourth, ``3-`` the third to the last. A name without
a recording, or a part outside it, stops the build.
"""

import json
from html import escape
from pathlib import Path
from typing import Any

from docutils import nodes
from docutils.parsers.rst import Directive, directives
from sphinx.application import Sphinx

CASTS = Path(__file__).resolve().parent.parent / "casts.json"


def select(steps: list[dict[str, str]], part: str) -> list[dict[str, str]]:
    """The steps that ``part`` names: "2", "2-4" or "3-" (counted from 1)."""
    first, dash, last = part.strip().partition("-")
    start = int(first)
    end = (int(last) if last else len(steps)) if dash else start
    if not 1 <= start <= end <= len(steps):
        raise ValueError(f"steps {part!r} outside 1-{len(steps)}")
    return steps[start - 1 : end]


def render(name: str, steps: list[dict[str, str]]) -> str:
    """The HTML of a recording: one element for each step, input and output."""
    parts = []
    for step in steps:
        first, *rest = step["in"].split("\n")
        lines = [f'<span class="cast-prompt">&gt;&gt;&gt; </span>{escape(first)}']
        lines += [f'<span class="cast-prompt">... </span>{escape(line)}' for line in rest]
        html = '<span class="cast-in">' + "\n".join(lines) + "\n</span>"
        if step["out"]:
            html += f'<span class="cast-out">{escape(step["out"])}</span>'
        parts.append(f'<span class="cast-step">{html}</span>')
    return (
        f'<div class="cast" data-cast="{escape(name)}">'
        f'<pre class="cast-body" tabindex="0">{"".join(parts)}</pre>'
        "</div>"
    )


class Cast(Directive):
    required_arguments = 1
    option_spec = {"steps": directives.unchanged_required}  # noqa: RUF012 (docutils API)

    def run(self) -> list[nodes.Node]:
        name = self.arguments[0]
        casts = json.loads(CASTS.read_text(encoding="utf-8"))
        if name not in casts:
            raise self.error(f"no recording {name!r} in docs/casts.json")
        steps = casts[name]
        if "steps" in self.options:
            try:
                steps = select(steps, self.options["steps"])
            except ValueError as error:
                raise self.error(f"recording {name!r}: {error}") from None
        self.state.document.settings.env.note_dependency(str(CASTS))
        return [nodes.raw("", render(name, steps), format="html")]


def setup(app: Sphinx) -> dict[str, Any]:
    app.add_directive("cast", Cast)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
