/* textblob-de handbook: replay of the recorded examples.

   A recorded example is on the page as text (docs/_ext/casts.py):

     <div class="cast"><pre class="cast-body">
       <span class="cast-step">
         <span class="cast-in"><span class="cast-prompt">>>> </span>code</span>
         <span class="cast-out">what Python printed</span>
       </span> ...
     </pre></div>

   This script adds four buttons to each example. "Play" types the input and
   shows the output, step by step. "Step" shows the next input, then its
   output, one click each: a group can say what Python will answer before it
   appears. "Show all" brings back the whole transcript. "Copy input" copies
   the statements without prompts and output. Nothing moves before a button
   is pressed, and with the system setting "reduce motion" there is no
   "Play". */
(function () {
  "use strict";

  var GERMAN = (document.documentElement.lang || "").slice(0, 2) === "de";
  var TEXT = GERMAN
    ? {
        controls: "Beispiel steuern",
        play: "Abspielen",
        step: "Schritt",
        all: "Alles zeigen",
        copy: "Eingabe kopieren",
        copied: "Die Eingabe ist kopiert.",
        notCopied: "Kopieren ist hier nicht möglich.",
        playing: "Das Beispiel läuft.",
        done: "Das Beispiel ist zu Ende.",
        input: "Eingabe {n} von {m}",
        output: "Ausgabe {n} von {m}",
      }
    : {
        controls: "Controls of the example",
        play: "Play",
        step: "Step",
        all: "Show all",
        copy: "Copy input",
        copied: "The input is copied.",
        notCopied: "Copying is not possible here.",
        playing: "The example is playing.",
        done: "The example is complete.",
        input: "Input {n} of {m}",
        output: "Output {n} of {m}",
      };

  function reducedMotion() {
    return !!(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
  }

  function button(label, className) {
    var element = document.createElement("button");
    element.type = "button";
    element.className = className;
    element.textContent = label;
    return element;
  }

  function Player(cast) {
    var self = this;
    this.body = cast.querySelector(".cast-body");
    this.steps = Array.prototype.map.call(cast.querySelectorAll(".cast-step"), function (step) {
      var input = step.querySelector(".cast-in");
      return {
        element: step,
        input: input,
        html: input.innerHTML,
        // The lines of the input: the prompt and the code after it.
        lines: Array.prototype.map.call(input.querySelectorAll(".cast-prompt"), function (prompt) {
          var code = prompt.nextSibling ? prompt.nextSibling.textContent : "";
          return { prompt: prompt.textContent, code: code.replace(/\n$/, "") };
        }),
        output: step.querySelector(".cast-out"),
      };
    });
    this.run = 0; // a new number stops the replay that is under way
    this.position = null; // in "Step": [index of the step, output shown?]

    this.status = document.createElement("span");
    this.status.className = "cast-status";
    this.status.setAttribute("role", "status");
    this.playButton = button(TEXT.play, "cast-play");
    this.stepButton = button(TEXT.step, "cast-next");
    this.allButton = button(TEXT.all, "cast-all");
    this.copyButton = button(TEXT.copy, "cast-copy");
    this.allButton.disabled = true;

    var controls = document.createElement("div");
    controls.className = "cast-controls";
    controls.setAttribute("role", "group");
    controls.setAttribute("aria-label", TEXT.controls);
    [this.playButton, this.stepButton, this.allButton, this.copyButton, this.status].forEach(
      function (element) {
        controls.appendChild(element);
      }
    );
    cast.appendChild(controls);

    this.playButton.addEventListener("click", function () {
      self.play();
    });
    this.stepButton.addEventListener("click", function () {
      self.next();
    });
    this.allButton.addEventListener("click", function () {
      self.showAll("");
    });
    this.copyButton.addEventListener("click", function () {
      self.copy();
    });
  }

  Player.prototype.say = function (text, n) {
    this.status.textContent = text.replace("{n}", n).replace("{m}", this.steps.length);
  };

  /* Empty the example. Its height stays, so that the page does not jump. */
  Player.prototype.clear = function () {
    this.run += 1;
    this.body.style.minHeight = this.body.offsetHeight + "px";
    this.steps.forEach(function (step) {
      step.element.hidden = true;
      step.input.innerHTML = step.html;
      if (step.output) step.output.hidden = true;
    });
    this.allButton.disabled = false;
  };

  Player.prototype.showAll = function (message) {
    this.run += 1;
    this.position = null;
    this.steps.forEach(function (step) {
      step.element.hidden = false;
      step.input.innerHTML = step.html;
      if (step.output) step.output.hidden = false;
    });
    this.body.style.minHeight = "";
    this.body.removeAttribute("aria-busy");
    this.playButton.disabled = false;
    this.stepButton.disabled = false;
    this.allButton.disabled = true;
    this.status.textContent = message;
  };

  /* "Step": the next input, or the output of the input that is shown. */
  Player.prototype.next = function () {
    if (this.position === null) {
      this.clear();
      this.position = [-1, true];
    }
    this.run += 1; // stops "Play", if it is running
    this.playButton.disabled = false;
    this.body.removeAttribute("aria-busy");
    var index = this.position[0];
    var step = this.steps[index];
    if (step && step.output && !this.position[1]) {
      step.input.innerHTML = step.html;
      step.output.hidden = false;
      this.position[1] = true;
      this.say(TEXT.output, index + 1);
    } else {
      index += 1;
      step = this.steps[index];
      step.element.hidden = false;
      this.position = [index, !step.output];
      this.say(TEXT.input, index + 1);
    }
    this.body.scrollTop = this.body.scrollHeight;
    if (this.position[0] === this.steps.length - 1 && this.position[1]) {
      this.showAll(TEXT.done);
    }
  };

  /* "Play": type each input, then show its output. */
  Player.prototype.play = function () {
    if (reducedMotion()) return;
    var self = this;
    this.clear();
    this.position = null;
    var run = this.run;
    this.playButton.disabled = true;
    this.body.setAttribute("aria-busy", "true");
    this.status.textContent = TEXT.playing;

    function wait(milliseconds) {
      return new Promise(function (resolve) {
        window.setTimeout(resolve, milliseconds);
      });
    }

    function type(step) {
      var typed = step.lines.map(function () {
        return "";
      });
      var total = step.lines.reduce(function (sum, line) {
        return sum + line.code.length;
      }, 0);
      // A long statement is not typed more slowly than in 1.2 seconds.
      var pause = Math.max(4, Math.min(28, 1200 / Math.max(total, 1)));
      function draw(current) {
        step.input.textContent = "";
        step.lines.forEach(function (line, number) {
          if (number > current) return;
          var prompt = document.createElement("span");
          prompt.className = "cast-prompt";
          prompt.textContent = line.prompt;
          step.input.appendChild(prompt);
          step.input.appendChild(document.createTextNode(typed[number]));
          if (number === current) {
            var cursor = document.createElement("span");
            cursor.className = "cast-cursor";
            step.input.appendChild(cursor);
          }
          step.input.appendChild(document.createTextNode("\n"));
        });
      }
      var chain = Promise.resolve();
      step.lines.forEach(function (line, number) {
        for (var position = 0; position <= line.code.length; position += 1) {
          (function (position) {
            chain = chain.then(function () {
              if (run !== self.run) return undefined;
              typed[number] = line.code.slice(0, position);
              draw(number);
              return wait(pause);
            });
          })(position);
        }
      });
      return chain;
    }

    var chain = Promise.resolve();
    this.steps.forEach(function (step) {
      chain = chain
        .then(function () {
          if (run !== self.run) return undefined;
          step.element.hidden = false;
          self.body.scrollTop = self.body.scrollHeight;
          return type(step);
        })
        .then(function () {
          if (run !== self.run) return undefined;
          return wait(350);
        })
        .then(function () {
          if (run !== self.run) return undefined;
          step.input.innerHTML = step.html;
          if (step.output) step.output.hidden = false;
          self.body.scrollTop = self.body.scrollHeight;
          return wait(step.output ? 700 : 150);
        });
    });
    chain.then(function () {
      if (run === self.run) self.showAll(TEXT.done);
    });
  };

  /* The statements as they are typed: no prompts, no output. */
  Player.prototype.source = function () {
    return this.steps
      .map(function (step) {
        return step.lines
          .map(function (line) {
            return line.code;
          })
          .join("\n");
      })
      .join("\n");
  };

  Player.prototype.copy = function () {
    var self = this;
    var text = this.source() + "\n";
    function report(done) {
      self.status.textContent = done ? TEXT.copied : TEXT.notCopied;
    }
    function withTextArea() {
      var area = document.createElement("textarea");
      area.value = text;
      area.setAttribute("readonly", "");
      area.style.position = "fixed";
      area.style.opacity = "0";
      document.body.appendChild(area);
      area.select();
      var done = false;
      try {
        done = document.execCommand("copy");
      } catch (error) {
        done = false;
      }
      document.body.removeChild(area);
      self.copyButton.focus();
      report(done);
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () {
        report(true);
      }, withTextArea);
    } else {
      withTextArea();
    }
  };

  function start() {
    Array.prototype.forEach.call(document.querySelectorAll(".cast"), function (cast) {
      if (cast.querySelector(".cast-step")) new Player(cast);
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", start);
  } else {
    start();
  }
})();
