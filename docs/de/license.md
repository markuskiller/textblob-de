# Lizenz

textblob-de wird unter dem SPDX-Lizenzausdruck `MIT AND BSD-3-Clause AND Apache-2.0` verbreitet. Alle drei Lizenzen sind freizügig: Die Bibliothek darf benutzt, verändert und weitergegeben werden, auch in kommerzieller Arbeit, wenn die Lizenztexte erhalten bleiben. Verbindlich sind die englischen Texte.

| Lizenz | Gilt für | Text |
|---|---|---|
| MIT | den eigenen Code des Pakets | Datei `LICENSE`, unten |
| BSD-3-Clause | den mitgelieferten Code von `pattern` und seine deutschen Datendateien (`textblob_de/ext/_pattern`) | Datei `NOTICE`, unten |
| Apache-2.0 | das German Polarity Lexicon (`textblob_de/data/de-sentiment.xml`); `NOTICE` nennt die Quelle und sagt, dass die Datei verändert wurde | [`LICENSES/Apache-2.0.txt`](https://github.com/markuskiller/textblob-de/blob/dev/LICENSES/Apache-2.0.txt) |

Jede mitgelieferte Datendatei ist mit Quelle, Lizenz und Änderungen in [`textblob_de/data/LICENSES.md`](https://github.com/markuskiller/textblob-de/blob/dev/src/textblob_de/data/LICENSES.md) aufgeführt. Die drei Dateien `LICENSE`, `NOTICE` und `LICENSES/Apache-2.0.txt` sind Teil des sdist und des Wheels (`*.dist-info/licenses/`).

## Datei `LICENSE`

```{literalinclude} ../../LICENSE
:language: text
```

## Datei `NOTICE`

```{literalinclude} ../../NOTICE
:language: text
```
