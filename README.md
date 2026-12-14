# Fristenrechner

Berechnet das Ende einer Frist nach deutschem Recht (§§ 187, 188, 193 BGB und § 222 ZPO), inklusive Verschiebung bei Wochenenden und bayerischen Feiertagen. Jeder Rechenschritt wird mit der passenden Vorschrift erklärt.

> **Lernprojekt, keine Rechtsberatung.** Fristen in echten Verfahren immer von einer Fachkraft prüfen lassen. Sonderregeln, zum Beispiel für bestimmte Rechtsmittel- oder Verwaltungsfristen, sind nicht abgebildet.

## Beispiel

```bash
python -m fristenrechner 18.12.2026 "2 Wochen"
```

```
Ereignis am Freitag, 18.12.2026, der Tag zählt nicht mit (§ 187 Abs. 1 BGB)
Wochenfrist: 2 Woche(n) später, gleicher Wochentag (§ 188 Abs. 2 BGB)
Rechnerisches Fristende: Freitag, 01.01.2027
Freitag, 01.01.2027 ist kein Werktag (Neujahr)
Samstag, 02.01.2027 ist kein Werktag (Wochenende)
Sonntag, 03.01.2027 ist kein Werktag (Wochenende)
Verschoben auf den nächsten Werktag (§ 193 BGB, § 222 Abs. 2 ZPO)
FRISTENDE: Montag, 04.01.2027, 24:00 Uhr
```

## Was berücksichtigt wird

| Regel | Vorschrift |
|---|---|
| Ereignisfrist: Der Tag des Ereignisses (z. B. Zustellung) zählt nicht mit | § 187 Abs. 1 BGB |
| Beginnfrist: Der erste Tag zählt mit (`--beginnfrist`) | § 187 Abs. 2 BGB |
| Tagesfrist endet mit Ablauf des letzten Tages | § 188 Abs. 1 BGB |
| Wochen-, Monats- und Jahresfrist endet am entsprechenden Tag | § 188 Abs. 2 BGB |
| Fehlt der Tag im Monat (31.02.), endet die Frist am Monatsletzten | § 188 Abs. 3 BGB |
| Ende am Samstag, Sonntag oder Feiertag wird auf den nächsten Werktag verschoben | § 193 BGB, § 222 Abs. 2 ZPO |

Feiertage: alle gesetzlichen Feiertage in Bayern. Ostern und die beweglichen Feiertage werden für jedes Jahr berechnet. Mariä Himmelfahrt ist standardmäßig dabei (gilt z. B. in München) und lässt sich mit `--ohne-mariae-himmelfahrt` abschalten, das Augsburger Friedensfest mit `--augsburg` einschalten.

## Benutzung

Keine zusätzlichen Pakete nötig, nur Python 3.10 oder neuer.

```bash
python -m fristenrechner 2026-01-31 "1 Monat"           # Monatsende-Fall
python -m fristenrechner 01.03.2026 "1 Monat" --beginnfrist
python -m fristenrechner 22.12.2026 "3 Tage"
python -m fristenrechner --feiertage 2027               # Feiertage eines Jahres
```

Fristen: `Tage`, `Wochen`, `Monate`, `Jahre`.

## Tests

28 Tests prüfen unter anderem Ostertermine, Feiertage, Monatsende, Schaltjahr und Verschiebungen über Weihnachten, Neujahr und Fronleichnam.

```bash
pip install pytest
python -m pytest
```

## Aufbau

```
fristenrechner/
  feiertage.py    Ostern berechnen, Feiertage in Bayern, Werktag prüfen
  frist.py        Fristberechnung mit Erklärung jedes Schritts
  __main__.py     Kommandozeile
tests/            28 automatische Tests
```

## Entwicklung

Entwickelt von Luka Neumann als eigenes Lernprojekt. Bei der Umsetzung hat mich KI (Claude) unterstützt, die ich auch zum Programmierenlernen nutze.
