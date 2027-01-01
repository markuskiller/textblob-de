# textblob-de

**textblob-de** liest deutsche Texte mit Python. Es teilt einen Text in Sätze und Wörter, nennt die Wortart jedes Wortes, findet Nominalphrasen und Grundformen und sagt, ob ein Text eher positiv oder negativ klingt. Es ist die deutsche Erweiterung von [TextBlob](https://textblob.readthedocs.io/) und wird gleich benutzt.

```{cast} start
```

Jedes Beispiel in diesem Handbuch ist die Aufzeichnung eines echten Laufs. *Abspielen* spielt es ab, *Schritt* zeigt Zeile um Zeile, *Eingabe kopieren* kopiert die Zeilen zum Eintippen.

## Für wen

- **Für Unterricht, Lehre und den Einstieg.** Eine Zeile für die Installation, keine Daten zum Herunterladen, kein Konto: an der Schule, im Einführungskurs an der Hochschule, in der Weiterbildung, im Workshop oder für dich allein. Es läuft auch ohne Installation im Browser: siehe [Im Browser](browser.md).
- **Für den schnellen Blick auf einen Text.** Wie lang sind die Sätze? Welche Nomen sind häufig? Welche Rezensionen klingen negativ?
- **Nicht für Arbeiten, die hohe Genauigkeit brauchen.** Die Bibliothek arbeitet mit Wortlisten und Regeln, nicht mit einem trainierten Modell. Etwa jedes sechste Wort bekommt die falsche Wortart. [Was die Bibliothek kann und was nicht](limits.md) nennt die gemessenen Zahlen, damit du ein Resultat einschätzen kannst.

## Installation

```console
pip install -U textblob-de
```

Das ist alles: Das erste Beispiel oben läuft gleich nach dieser Zeile, auch ohne Netzverbindung. Nötig ist Python 3.10 oder neuer.

## Wie es weitergeht

```{toctree}
:maxdepth: 1
:caption: Lernen

quickstart
classroom
browser
limits
```

```{toctree}
:maxdepth: 1
:caption: Anleitungen

sentences
tagging
sentiment
advanced_usage
pattern
```

```{toctree}
:maxdepth: 1
:caption: Nachschlagen

api_reference
changelog
contributing
authors
license
```
