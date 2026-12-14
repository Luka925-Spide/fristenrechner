"""Gesetzliche Feiertage in Bayern.

Stand: Bayerisches Feiertagsgesetz. Mariä Himmelfahrt (15.08.) ist nur in
Gemeinden mit überwiegend katholischer Bevölkerung ein Feiertag, zum Beispiel
in München. Das Augsburger Friedensfest (08.08.) gilt nur in der Stadt Augsburg.
"""

from datetime import date, timedelta
from functools import lru_cache


def ostersonntag(jahr: int) -> date:
    """Ostersonntag im gregorianischen Kalender (Algorithmus von Meeus, Jones und Butcher)."""
    a = jahr % 19
    b, c = divmod(jahr, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7  # noqa: E741
    m = (a + 11 * h + 22 * l) // 451
    monat, tag = divmod(h + l - 7 * m + 114, 31)
    return date(jahr, monat, tag + 1)


@lru_cache(maxsize=None)
def feiertage_bayern(jahr: int, mariae_himmelfahrt: bool = True, augsburg: bool = False) -> dict[date, str]:
    ostern = ostersonntag(jahr)
    tage = {
        date(jahr, 1, 1): "Neujahr",
        date(jahr, 1, 6): "Heilige Drei Könige",
        ostern - timedelta(days=2): "Karfreitag",
        ostern + timedelta(days=1): "Ostermontag",
        date(jahr, 5, 1): "Tag der Arbeit",
        ostern + timedelta(days=39): "Christi Himmelfahrt",
        ostern + timedelta(days=50): "Pfingstmontag",
        ostern + timedelta(days=60): "Fronleichnam",
        date(jahr, 10, 3): "Tag der Deutschen Einheit",
        date(jahr, 11, 1): "Allerheiligen",
        date(jahr, 12, 25): "1. Weihnachtstag",
        date(jahr, 12, 26): "2. Weihnachtstag",
    }
    if mariae_himmelfahrt:
        tage[date(jahr, 8, 15)] = "Mariä Himmelfahrt"
    if augsburg:
        tage[date(jahr, 8, 8)] = "Augsburger Friedensfest"
    return dict(sorted(tage.items()))


def ist_werktag(tag: date, **optionen) -> bool:
    """Werktag im Sinne von § 193 BGB: nicht Samstag, nicht Sonntag, kein Feiertag."""
    return tag.weekday() < 5 and tag not in feiertage_bayern(tag.year, **optionen)
