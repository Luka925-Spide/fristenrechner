"""Fristende berechnen nach §§ 187, 188, 193 BGB und § 222 ZPO.

Kurz erklärt:
- § 187 Abs. 1 BGB (Ereignisfrist): Beginnt die Frist mit einem Ereignis,
  zum Beispiel der Zustellung eines Briefs, zählt dieser Tag nicht mit.
- § 187 Abs. 2 BGB (Beginnfrist): Zählt der Anfang des Tages, zum Beispiel
  beim Lebensalter oder einem Vertragsbeginn, zählt der Tag mit.
- § 188 Abs. 1 BGB: Eine Tagesfrist endet mit Ablauf des letzten Tages.
- § 188 Abs. 2 BGB: Eine Wochen-, Monats- oder Jahresfrist endet an dem Tag,
  der vom Namen (Wochentag) oder der Zahl (Datum) her dem Ereignistag entspricht.
  Bei der Beginnfrist endet sie einen Tag davor.
- § 188 Abs. 3 BGB: Gibt es den Tag im letzten Monat nicht (31.02.), endet
  die Frist am letzten Tag dieses Monats.
- § 193 BGB und § 222 Abs. 2 ZPO: Fällt das Ende auf einen Samstag, Sonntag
  oder Feiertag, endet die Frist am nächsten Werktag.
"""

import calendar
import re
from dataclasses import dataclass, field
from datetime import date, timedelta

from .feiertage import feiertage_bayern, ist_werktag

EINHEITEN = {
    "tag": "tage", "tage": "tage", "tagen": "tage",
    "woche": "wochen", "wochen": "wochen",
    "monat": "monate", "monate": "monate", "monaten": "monate",
    "jahr": "jahre", "jahre": "jahre", "jahren": "jahre",
}

WOCHENTAGE = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]


@dataclass
class Ergebnis:
    ende: date
    rechnerisches_ende: date
    schritte: list[str] = field(default_factory=list)


def lies_frist(text: str) -> tuple[int, str]:
    """ "2 Wochen" -> (2, "wochen"), "1 Monat" -> (1, "monate") """
    treffer = re.fullmatch(r"\s*(\d+)\s*([a-zA-ZäÄ]+)\s*", text)
    if not treffer or treffer.group(2).lower() not in EINHEITEN:
        raise ValueError(f"Frist nicht verstanden: {text!r} (Beispiel: '2 Wochen', '1 Monat')")
    anzahl = int(treffer.group(1))
    if anzahl <= 0:
        raise ValueError("Die Frist muss mindestens 1 sein")
    return anzahl, EINHEITEN[treffer.group(2).lower()]


def lies_datum(text: str) -> date:
    """Akzeptiert 2026-12-18 und 18.12.2026."""
    text = text.strip()
    if re.fullmatch(r"\d{1,2}\.\d{1,2}\.\d{4}", text):
        tag, monat, jahr = map(int, text.split("."))
        return date(jahr, monat, tag)
    return date.fromisoformat(text)


def plus_monate(tag: date, monate: int) -> tuple[date, bool]:
    """Gleiche Tageszahl n Monate später. Zweiter Wert: True, wenn es den Tag nicht gab (§ 188 Abs. 3)."""
    index = tag.month - 1 + monate
    jahr, monat = tag.year + index // 12, index % 12 + 1
    letzter = calendar.monthrange(jahr, monat)[1]
    return date(jahr, monat, min(tag.day, letzter)), tag.day > letzter


def fmt(tag: date) -> str:
    return f"{WOCHENTAGE[tag.weekday()]}, {tag:%d.%m.%Y}"


def fristende(start: date, anzahl: int, einheit: str, beginnfrist: bool = False,
              verschieben: bool = True, **feiertag_optionen) -> Ergebnis:
    schritte = []
    if beginnfrist:
        schritte.append(f"Fristbeginn: {fmt(start)}, der Tag zählt mit (§ 187 Abs. 2 BGB)")
    else:
        schritte.append(f"Ereignis am {fmt(start)}, der Tag zählt nicht mit (§ 187 Abs. 1 BGB)")

    if einheit == "tage":
        ende = start + timedelta(days=anzahl - 1 if beginnfrist else anzahl)
        schritte.append(f"Tagesfrist von {anzahl} Tagen endet mit Ablauf des letzten Tages (§ 188 Abs. 1 BGB)")
    elif einheit == "wochen":
        ende = start + timedelta(weeks=anzahl) - timedelta(days=1 if beginnfrist else 0)
        schritte.append(f"Wochenfrist: {anzahl} Woche(n) später, gleicher Wochentag (§ 188 Abs. 2 BGB)")
    else:
        monate = anzahl * 12 if einheit == "jahre" else anzahl
        entsprechend, gab_es_nicht = plus_monate(start, monate)
        if gab_es_nicht:
            ende = entsprechend
            schritte.append(f"Den {start.day}. gibt es im Monat nicht, also letzter Tag des Monats (§ 188 Abs. 3 BGB)")
        else:
            ende = entsprechend - timedelta(days=1 if beginnfrist else 0)
            art = "Jahresfrist" if einheit == "jahre" else "Monatsfrist"
            schritte.append(f"{art}: gleiche Tageszahl {monate} Monat(e) später (§ 188 Abs. 2 BGB)")

    rechnerisch = ende
    schritte.append(f"Rechnerisches Fristende: {fmt(ende)}")

    if verschieben:
        while not ist_werktag(ende, **feiertag_optionen):
            feiertage = feiertage_bayern(ende.year, **feiertag_optionen)
            grund = feiertage.get(ende, "Wochenende")
            schritte.append(f"{fmt(ende)} ist kein Werktag ({grund})")
            ende += timedelta(days=1)
        if ende != rechnerisch:
            schritte.append(f"Verschoben auf den nächsten Werktag (§ 193 BGB, § 222 Abs. 2 ZPO)")

    schritte.append(f"FRISTENDE: {fmt(ende)}, 24:00 Uhr")
    return Ergebnis(ende, rechnerisch, schritte)
