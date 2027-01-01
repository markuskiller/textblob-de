# textblob-de im Browser

Python kann in einem Webbrowser laufen, ohne dass auf dem Computer etwas installiert ist. textblob-de arbeitet dort wie auf einem Computer: Eine Zeile installiert es, und danach werden keine Daten mehr heruntergeladen. Gedacht ist das für Kurse und Workshops, in denen die Teilnehmenden einen Browser haben und sonst nichts: ein Tablet oder einen Computer einer Schule, Hochschule oder Bibliothek, auf dem nichts installiert werden darf.

## Hier ausprobieren

Eine Python-Eingabe in dieser Seite. Sie ist die Eingabe aus den Beispielen dieses Handbuchs: eine Zeile tippen, die Eingabetaste drücken, und Python antwortet.

<div class="live-console"><noscript>Die Konsole braucht JavaScript.</noscript></div>

- **Vor dem Klick auf den Knopf wird nichts geladen.** Der Knopf holt Python für den Browser, NLTK, TextBlob und textblob-de: etwa 9 MB. Das dauert mit einer schnellen Leitung 4 bis 7 Sekunden, mit einer langsamen länger.
- textblob-de selbst kommt aus diesem Handbuch: Die Konsole läuft mit der Version, die diese Seiten beschreiben.
- Was du eintippst, läuft in diesem Tab und wird nirgendwohin geschickt.
- Unter dem Eingabefeld nennt die Konsole die nächste Zeile des ersten Beispiels dieses Handbuchs. Die Zeile bleibt stehen, während du tippst; *Einfügen* setzt sie ins Feld, und die Eingabetaste führt sie aus.
- Probier danach ein Beispiel aus dem [Schnellstart](quickstart.md). *Eingabe kopieren* unter einem Beispiel kopiert dessen Zeilen; füg sie hier ein und drücke die Eingabetaste.
- Ein Programm, das nie endet, hält diesen Tab an. Schliess den Tab und öffne die Seite neu.

## Eine Seite zum Weitergeben

<a href="textblob-de-im-browser.html"><strong>textblob-de im Browser</strong></a> ist eine einzelne Seite mit einem Programmfeld, einem Knopf *Ausführen* und einem Ausgabefeld.

- Die Seite lädt Python und textblob-de beim ersten Klick auf den Knopf, nicht vorher: etwa 9 MB, wie die Konsole oben. Danach läuft jedes Programm sofort.
- Der Text, den jemand eintippt, wird nirgendwohin geschickt. Das Programm läuft im Browser.
- Die Seite ist eine einzige Datei. Speichere sie (Rechtsklick auf den Link, *Link speichern unter*) und leg sie auf die Lernplattform oder die Website deines Kurses. Sie funktioniert von jeder Webadresse aus.
- Sie wird bei jeder Änderung der Bibliothek in Chrome, in Firefox und mit dem Browserkern von Safari getestet.

## In einem Notebook im Browser

In [JupyterLite](https://jupyter.org/try-jupyter/lab/) und anderen Notebooks, die mit Pyodide laufen, installiert die erste Zelle die Bibliothek:

```python
%pip install textblob-de
```

In einer einfachen Pyodide-Konsole und in [WebTigerPython](https://webtigerpython.ethz.ch/) braucht es dafür zwei Zeilen. In WebTigerPython sind es die ersten zwei Zeilen des Programms:

```python
import micropip

await micropip.install("textblob-de")
```

Danach funktioniert alles in diesem Handbuch so, wie es dasteht, angefangen mit `from textblob_de import TextBlobDE`. Nötig ist Pyodide 0.28 oder neuer. Version 0.5.0 wurde in JupyterLite (Python 3.14) und in WebTigerPython (Python 3.13) getestet.

## Was im Browser anders ist

- **Das erste Laden braucht Zeit.** Der Browser holt Python selbst, NLTK, TextBlob und textblob-de (zusammen etwa 9 MB; textblob-de macht davon 0.5 MB aus) und behält sie für den nächsten Besuch.
- **Keine Dateien.** Ein Programm kann keine Datei vom Computer lesen. Schreib den Text ins Programm oder füg ihn ein.
- **Kein Netz aus dem Programm heraus.** Ein Programm kann keine Webseite abrufen.
- **Kein zweiter Prozess und keine Threads.** Das betrifft nur Programme, die solche starten.
- **Speicher.** Jeder offene Tab hält sein eigenes Python. Auf einem alten Tablet hilft es, die anderen Tabs zu schliessen.
- Die Methoden, die es auf einem Computer nicht gibt, gibt es auch hier nicht; siehe [die Liste](limits.md#nicht-verfügbar).

## Wenn das Netz den Download sperrt

Die Konsole, die Seite zum Weitergeben und die Notebooks holen Python und die Pakete von drei Servern:

| Server | Was von dort kommt |
|---|---|
| `cdn.jsdelivr.net` | Python für den Browser (Pyodide) und NLTK |
| `pypi.org` | die Liste der Dateien von TextBlob und textblob-de |
| `files.pythonhosted.org` | TextBlob und textblob-de |

Wenn die Konsole oder die Seite meldet, dass das Laden fehlgeschlagen ist:

1. Probier die Seite zu Hause oder über die Verbindung eines Handys aus. Wenn sie dort läuft, sperrt das Netz der Schule, der Hochschule oder der Firma einen der Server.
2. Bitte die Leute, die dieses Netz betreuen, die drei Server freizugeben. Es sind die üblichen Server für Python-Pakete; es braucht kein Konto, und es wird nichts an sie geschickt.
3. Wenn das nicht geht, installiere Python auf deinem eigenen Computer und zeig die Beispiele mit dem Beamer: `pip install textblob-de`, wie im [Schnellstart](quickstart.md).
