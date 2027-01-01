/* textblob-de handbook: a Python prompt on the page "textblob-de in the browser".

   The page holds one empty element:

     <div class="live-console"></div>

   This script puts a short text and one button into it. Nothing is loaded
   before the button is pressed. The button loads Python for the browser
   (Pyodide), installs textblob-de with micropip and shows a prompt: what the
   reader types runs in this tab, statement by statement, and the answer is
   shown as at the prompt ">>>" of Python, in the form of the recorded
   examples (docs/casts.json). Nothing that is typed leaves the browser.

   textblob-de comes from the handbook itself: docs/build.py puts the wheel of
   the source tree next to this script, and docs/conf.py writes its name into
   the attribute "data-wheel" of the script element. The console therefore
   runs the version that the pages describe.

   Below the input field the console shows the next statement of the first
   example of the handbook (the recording "start"); it stays there while the
   reader types, and a button puts it into the field.

   The Pyodide release and its integrity value are the same as in the
   hand-out page docs/browser/textblob-de-im-browser.html; tests/test_docs.py
   fails if they differ. */
(function () {
  "use strict";

  var PYODIDE = "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/";
  var PYODIDE_INTEGRITY = "sha384-0Tw0jFeRF+UzB1HbzjzDi5ZNMyMclQPHmYkEquv9V+lAj/rZBHxu1c35Uq28kDPo";
  // What micropip installs: the wheel that lies next to this script.
  var SCRIPT = document.currentScript;
  var REQUIREMENT = new URL(SCRIPT.dataset.wheel, SCRIPT.src).href;

  // The statements of the recording "start" (docs/examples/start.py), in
  // order; tests/test_docs.py fails if the two differ.
  var EXAMPLE = [
    "from textblob_de import TextBlobDE",
    'blob = TextBlobDE("Heute ist ein schöner Tag. Wir gehen in den Zoo und essen ein Eis.")',
    "blob.sentences",
    "blob.words",
    "blob.tags",
    "blob.noun_phrases",
    "blob.sentiment",
  ];

  var GERMAN = (document.documentElement.lang || "").slice(0, 2) === "de";
  var TEXT = GERMAN
    ? {
        intro:
          "Die Konsole lädt Python und textblob-de in diese Seite: etwa 9 MB, von den Servern " +
          "cdn.jsdelivr.net, pypi.org und files.pythonhosted.org. Vor dem Klick wird nichts " +
          "geladen. Was du eintippst, bleibt in deinem Browser.",
        start: "Konsole starten (lädt etwa 9 MB)",
        loadingPython: "Python wird geladen … (einmalig, etwa 9 MB)",
        installing: "textblob-de wird installiert …",
        ready: "Bereit. Tippe eine Zeile und drücke die Eingabetaste.",
        failed: "Das Laden ist fehlgeschlagen: ",
        blocked: " Vielleicht sperrt das Netz einen der drei Server; siehe unten auf dieser Seite.",
        log: "Verlauf der Konsole",
        input: "Python-Eingabe",
        run: "Ausführen",
        hint:
          "Eingabetaste: ausführen. Umschalt+Eingabetaste: neue Zeile. Pfeil nach oben: " +
          "frühere Eingabe.",
        more: "Die Anweisung geht weiter. Eine leere Zeile schliesst sie ab.",
        done: "Ausgeführt.",
        next: "Nächstes Beispiel:",
        insert: "Einfügen",
        finished:
          "Das waren die Beispiele. Pfeil nach oben holt eine Zeile zurück: Ändere den Text " +
          "und führe sie noch einmal aus.",
      }
    : {
        intro:
          "The console loads Python and textblob-de into this page: about 9 MB, from the servers " +
          "cdn.jsdelivr.net, pypi.org and files.pythonhosted.org. Nothing is loaded before the " +
          "click. What you type stays in your browser.",
        start: "Start the console (loads about 9 MB)",
        loadingPython: "Loading Python … (once, about 9 MB)",
        installing: "Installing textblob-de …",
        ready: "Ready. Type a line and press Enter.",
        failed: "Loading failed: ",
        blocked: " Perhaps the network blocks one of the three servers; see below on this page.",
        log: "Transcript of the console",
        input: "Python input",
        run: "Run",
        hint: "Enter: run. Shift+Enter: new line. Arrow up: earlier input.",
        more: "The statement goes on. An empty line completes it.",
        done: "Done.",
        next: "Next example:",
        insert: "Insert",
        finished:
          "Those were the examples. Arrow up brings a line back: change the text and run it " +
          "again.",
      };

  /* The prompt, in Python: run what was typed, statement by statement, with
     the value of an expression printed, as tools/record_casts.py does. The
     answer is [is the input complete?, what was printed]. */
  var PROMPT = [
    "import ast, codeop, contextlib, io, traceback",
    "",
    '_namespace = {"__name__": "__main__"}',
    "",
    "def _run(source):",
    "    try:",
    '        if codeop.compile_command(source, "<stdin>", "exec") is None:',
    '            return [False, ""]',
    '        tree = ast.parse(source, "<stdin>")',
    "    except (SyntaxError, OverflowError, ValueError) as error:",
    '        return [True, "".join(traceback.format_exception_only(type(error), error))]',
    "    output = io.StringIO()",
    "    with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):",
    "        for node in tree.body:",
    "            try:",
    '                exec(compile(ast.Interactive(body=[node]), "<stdin>", "single"), _namespace)',
    "            except BaseException as error:",
    '                output.write("Traceback (most recent call last):\\n  ...\\n")',
    '                output.write("".join(traceback.format_exception_only(type(error), error)))',
    "                break",
    "    return [True, output.getvalue()]",
    "",
    "_run",
  ].join("\n");

  function element(tag, className, text) {
    var made = document.createElement(tag);
    if (className) made.className = className;
    if (text) made.textContent = text;
    return made;
  }

  function loadScript(source, integrity) {
    return new Promise(function (resolve, reject) {
      var script = document.createElement("script");
      script.src = source;
      script.integrity = integrity;
      script.crossOrigin = "anonymous";
      script.onload = resolve;
      script.onerror = function () {
        reject(new Error(source));
      };
      document.head.appendChild(script);
    });
  }

  /* Why the loading failed, in one line. An error of Python arrives with its
     traceback: the line that names the error is the first one after the last
     traceback that is not indented. The whole error goes to the browser's
     console. */
  function reason(error) {
    var lines = String(error.message || error).trim().split("\n");
    var line = 0;
    lines.forEach(function (text, index) {
      if (/^Traceback /.test(text)) line = index + 1;
    });
    while (line > 0 && line < lines.length - 1 && /^\s/.test(lines[line])) line += 1;
    return lines[line];
  }

  function Console(root) {
    var self = this;
    this.root = root;
    this.history = [];
    this.place = 0; // index in the history while the arrow keys walk through it
    this.example = 0; // index of the next statement of EXAMPLE
    this.runPython = null;

    this.status = element("p", "console-status");
    this.status.setAttribute("role", "status");
    this.startButton = element("button", "console-start", TEXT.start);
    this.startButton.type = "button";
    root.appendChild(element("p", "console-intro", TEXT.intro));
    root.appendChild(this.startButton);
    root.appendChild(this.status);
    this.startButton.addEventListener("click", function () {
      self.load();
    });
  }

  Console.prototype.load = async function () {
    this.startButton.disabled = true;
    try {
      this.status.textContent = TEXT.loadingPython;
      await loadScript(PYODIDE + "pyodide.js", PYODIDE_INTEGRITY);
      var pyodide = await window.loadPyodide({ indexURL: PYODIDE });
      this.status.textContent = TEXT.installing;
      await pyodide.loadPackage("micropip", { messageCallback: function () {} });
      pyodide.globals.set("REQUIREMENT", REQUIREMENT);
      await pyodide.runPythonAsync("import micropip\nawait micropip.install(REQUIREMENT)");
      this.runPython = pyodide.runPython(PROMPT);
    } catch (error) {
      window.console.error(error);
      this.status.textContent = TEXT.failed + reason(error) + TEXT.blocked;
      this.status.classList.add("console-error");
      this.startButton.disabled = false;
      return;
    }
    this.open();
  };

  /* The prompt itself: the transcript, the input field and the button. */
  Console.prototype.open = function () {
    var self = this;
    this.root.querySelector(".console-intro").remove();
    this.startButton.remove();

    this.log = element("pre", "console-log");
    this.log.setAttribute("role", "log");
    this.log.setAttribute("aria-label", TEXT.log);
    this.log.tabIndex = 0;

    var form = element("form", "console-form");
    var label = element("label", "console-prompt", ">>> ");
    this.input = element("textarea", "console-input");
    this.input.id = "live-console-input";
    this.input.rows = 1;
    this.input.spellcheck = false;
    this.input.autocapitalize = "off";
    this.input.autocomplete = "off";
    this.input.setAttribute("aria-label", TEXT.input);
    this.input.setAttribute("aria-describedby", "live-console-hint");
    this.input.value = EXAMPLE[0];
    label.htmlFor = this.input.id;
    var run = element("button", "console-run", TEXT.run);
    run.type = "submit";
    form.appendChild(label);
    form.appendChild(this.input);
    form.appendChild(run);
    var hint = element("p", "console-hint", TEXT.hint);
    hint.id = "live-console-hint";
    // The next statement of the example: visible while the reader types.
    this.next = element("p", "console-next");
    this.suggest();

    this.root.insertBefore(this.log, this.status);
    this.root.insertBefore(form, this.status);
    this.root.insertBefore(this.next, this.status);
    this.root.insertBefore(hint, this.status);
    this.root.classList.add("console-open");
    this.status.textContent = TEXT.ready;

    form.addEventListener("submit", function (event) {
      event.preventDefault();
      self.submit(true);
    });
    this.input.addEventListener("keydown", function (event) {
      self.key(event);
    });
    this.input.addEventListener("input", function () {
      self.fit();
    });
    this.fit();
    this.input.focus();
  };

  /* Show the next statement of the example with a button that puts it into
     the input field, or, after the last one, what to do next. */
  Console.prototype.suggest = function () {
    var self = this;
    var statement = EXAMPLE[this.example];
    this.next.textContent = "";
    if (statement === undefined) {
      this.next.textContent = TEXT.finished;
      return;
    }
    var insert = element("button", "console-insert", TEXT.insert);
    insert.type = "button";
    insert.addEventListener("click", function () {
      self.input.value = statement;
      self.fit();
      self.input.focus();
    });
    this.next.appendChild(element("span", "console-next-label", TEXT.next));
    this.next.appendChild(element("code", "console-next-code", statement));
    this.next.appendChild(insert);
  };

  Console.prototype.fit = function () {
    this.input.rows = Math.min(12, this.input.value.split("\n").length);
  };

  Console.prototype.key = function (event) {
    var value = this.input.value;
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      // Inside a statement of several lines, Enter goes to the next line, and
      // an empty line completes the statement, as at the prompt of Python.
      var open = value.indexOf("\n") >= 0 && !/\n[ \t]*$/.test(value);
      if (open && !(event.ctrlKey || event.metaKey)) {
        this.input.value = value + "\n";
        this.fit();
      } else {
        this.submit(event.ctrlKey || event.metaKey);
      }
    } else if (event.key === "ArrowUp" && value.indexOf("\n") < 0 && this.place > 0) {
      event.preventDefault();
      this.place -= 1;
      this.input.value = this.history[this.place];
      this.fit();
    } else if (event.key === "ArrowDown" && value.indexOf("\n") < 0) {
      if (this.place < this.history.length) {
        event.preventDefault();
        this.place += 1;
        this.input.value = this.history[this.place] || "";
        this.fit();
      }
    }
  };

  /* Python's answer to a piece of source: [complete?, what was printed]. */
  Console.prototype.ask = function (source) {
    var proxy = this.runPython(source);
    var answer = proxy.toJs();
    proxy.destroy();
    return answer;
  };

  /* Run the input. "always": also when Python says that the statement is not
     complete (then Python reports the mistake). */
  Console.prototype.submit = function (always) {
    var source = this.input.value.replace(/\s+$/, "");
    if (!source) return;
    var answer = this.ask(source + "\n");
    var complete = answer[0];
    var output = answer[1];
    if (!complete && !always) {
      this.input.value = source + "\n";
      this.fit();
      this.status.textContent = TEXT.more;
      return;
    }
    if (!complete) {
      // Said to be run although it is not complete: let Python name the mistake.
      output = this.ask(source + "\n\n\n")[1] || "SyntaxError: incomplete input\n";
    }
    var shown = source
      .split("\n")
      .map(function (line, number) {
        return (number ? "... " : ">>> ") + line;
      })
      .join("\n");
    var step = element("span", "console-step");
    step.appendChild(element("span", "console-in", shown + "\n"));
    if (output) step.appendChild(element("span", "console-out", output));
    this.log.appendChild(step);
    this.log.scrollTop = this.log.scrollHeight;
    this.history.push(source);
    this.place = this.history.length;
    this.input.value = "";
    this.fit();
    if (source === EXAMPLE[this.example]) {
      this.example += 1;
      this.suggest();
    }
    this.status.textContent = TEXT.done;
  };

  function start() {
    Array.prototype.forEach.call(document.querySelectorAll(".live-console"), function (root) {
      new Console(root);
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", start);
  } else {
    start();
  }
})();
