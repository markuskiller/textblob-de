# textblob-de in the browser

Python can run inside a web browser, with nothing installed on the computer. textblob-de works there as it does on a computer: one line installs it, and no data is downloaded afterwards. This is meant for courses and workshops in which the participants have a browser and nothing else: a tablet, or a computer of a school, a university or a library on which nothing may be installed.

## Try it here

A Python prompt in this page. It is the prompt of the examples in this handbook: type a line, press Enter, and Python answers.

<div class="live-console"><noscript>The console needs JavaScript.</noscript></div>

- **Nothing is loaded before you press the button.** The button fetches Python for the browser, NLTK, TextBlob and textblob-de: about 9 MB, which takes 4 to 7 seconds on a fast line and longer on a slow one.
- textblob-de itself comes from this handbook, so the console runs the version that these pages describe.
- What you type runs in this tab and is not sent anywhere.
- Below the input field the console names the next line of the first example of this handbook. The line stays there while you type; *Insert* puts it into the field, and Enter runs it.
- After that, try any example of the [quick-start](quickstart.md). *Copy input* under an example copies its lines; paste them here and press Enter.
- A program that never ends stops this tab. Close the tab and open the page again.

## A page to hand out

<a href="textblob-de-im-browser.html"><strong>textblob-de im Browser</strong></a> is a single page in German with a program field, a button *Ausführen* and an output field.

- The page loads Python and textblob-de at the first click on the button, not before: about 9 MB, as the console above. After that every program runs at once.
- The text that someone types is not sent anywhere. The program runs in the browser.
- The page is one file. Save it (right click on the link, *Save link as*) and put it on the learning platform or the website of your course. It works from any web address.
- It is tested in Chrome, Firefox and Safari's engine with every change to the library.

## In a browser notebook

In [JupyterLite](https://jupyter.org/try-jupyter/lab/) and other notebooks that run on Pyodide, the first cell installs the library:

```python
%pip install textblob-de
```

In a plain Pyodide console and in [WebTigerPython](https://webtigerpython.ethz.ch/), the same takes two lines. In WebTigerPython they are the first two lines of the program:

```python
import micropip

await micropip.install("textblob-de")
```

After that, everything in this handbook works as written, beginning with `from textblob_de import TextBlobDE`. Pyodide 0.28 or later is needed. Version 0.5.0 was tested in JupyterLite (Python 3.14) and in WebTigerPython (Python 3.13).

## What is different in a browser

- **The first load takes time.** The browser fetches Python itself, NLTK, TextBlob and textblob-de (about 9 MB together; textblob-de is 0.5 MB of it) and keeps them for the next visit.
- **No files.** A program cannot read a file from the computer. Put the text into the program, or paste it.
- **No network from the program.** A program cannot fetch a web page.
- **No second process and no threads.** This matters only for programs that start them.
- **Memory.** Every open tab holds its own Python. On an old tablet, close the other tabs.
- The methods that are not available on a computer are not available here either; see [the list](limits.md#not-available).

## When the network blocks the download

The console, the page to hand out and the notebooks fetch Python and the packages from three servers:

| Server | What comes from it |
|---|---|
| `cdn.jsdelivr.net` | Python for the browser (Pyodide) and NLTK |
| `pypi.org` | the list of files of TextBlob and textblob-de |
| `files.pythonhosted.org` | TextBlob and textblob-de |

If the console or the page says that loading failed:

1. Try the page at home or on a phone's connection. If it works there, the network of the school, university or company blocks one of the servers.
2. Ask the people who run that network to allow the three servers. They are the standard servers for Python packages; no account is needed and nothing is sent to them.
3. If that is not possible, install Python on your own computer and show the examples with a projector: `pip install textblob-de`, as in the [quick-start](quickstart.md).
