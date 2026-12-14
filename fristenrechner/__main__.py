"""Startpunkt: python -m fristenrechner <datum> "<frist>"

Beispiele:
    python -m fristenrechner 18.12.2026 "2 Wochen"
    python -m fristenrechner 2026-01-31 "1 Monat"
    python -m fristenrechner 01.03.2026 "1 Monat" --beginnfrist
    python -m fristenrechner --feiertage 2027
"""

import argparse
import sys

from .feiertage import feiertage_bayern
from .frist import fmt, fristende, lies_datum, lies_frist

HINWEIS = "Lernprojekt, keine Rechtsberatung. Fristen immer von einer Fachkraft prüfen lassen."


def main(argv=None):
    p = argparse.ArgumentParser(description="Fristenrechner nach BGB und ZPO (Bayern)", epilog=HINWEIS)
    p.add_argument("datum", nargs="?", help="Datum des Ereignisses, z. B. Zustellung (18.12.2026)")
    p.add_argument("frist", nargs="?", help='z. B. "2 Wochen", "1 Monat", "14 Tage", "1 Jahr"')
    p.add_argument("--beginnfrist", action="store_true", help="Tag zählt mit (§ 187 Abs. 2 BGB)")
    p.add_argument("--ohne-verschiebung", action="store_true", help="nicht auf Werktag verschieben")
    p.add_argument("--ohne-mariae-himmelfahrt", action="store_true",
                   help="für Gemeinden, in denen der 15.08. kein Feiertag ist")
    p.add_argument("--augsburg", action="store_true", help="Augsburger Friedensfest berücksichtigen")
    p.add_argument("--feiertage", type=int, metavar="JAHR", help="Feiertage eines Jahres anzeigen")
    a = p.parse_args(argv)

    optionen = {"mariae_himmelfahrt": not a.ohne_mariae_himmelfahrt, "augsburg": a.augsburg}

    if a.feiertage:
        for tag, name in feiertage_bayern(a.feiertage, **optionen).items():
            print(f"{fmt(tag):<24} {name}")
        return

    if not a.datum or not a.frist:
        p.error("Datum und Frist angeben, z. B.: 18.12.2026 \"2 Wochen\"")

    try:
        anzahl, einheit = lies_frist(a.frist)
        start = lies_datum(a.datum)
    except ValueError as fehler:
        print(f"Fehler: {fehler}", file=sys.stderr)
        sys.exit(1)

    ergebnis = fristende(start, anzahl, einheit, beginnfrist=a.beginnfrist,
                         verschieben=not a.ohne_verschiebung, **optionen)
    for schritt in ergebnis.schritte:
        print(schritt)
    print(f"\n{HINWEIS}")


if __name__ == "__main__":
    main()
