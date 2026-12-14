from datetime import date

import pytest

from fristenrechner.__main__ import main
from fristenrechner.feiertage import feiertage_bayern, ist_werktag, ostersonntag
from fristenrechner.frist import fristende, lies_datum, lies_frist


@pytest.mark.parametrize("jahr, ostern", [
    (2000, date(2000, 4, 23)), (2024, date(2024, 3, 31)), (2025, date(2025, 4, 20)),
    (2026, date(2026, 4, 5)), (2027, date(2027, 3, 28)), (2038, date(2038, 4, 25)),
])
def test_ostersonntag(jahr, ostern):
    assert ostersonntag(jahr) == ostern


def test_feiertage_2026():
    tage = feiertage_bayern(2026)
    assert len(tage) == 13
    assert tage[date(2026, 6, 4)] == "Fronleichnam"
    assert tage[date(2026, 4, 3)] == "Karfreitag"
    assert date(2026, 12, 24) not in tage  # Heiligabend ist kein gesetzlicher Feiertag


def test_mariae_himmelfahrt_abschaltbar():
    assert date(2025, 8, 15) in feiertage_bayern(2025)
    assert date(2025, 8, 15) not in feiertage_bayern(2025, mariae_himmelfahrt=False)


def test_werktag():
    assert ist_werktag(date(2026, 12, 14))       # Montag
    assert not ist_werktag(date(2026, 12, 19))   # Samstag
    assert not ist_werktag(date(2026, 12, 25))   # 1. Weihnachtstag


def test_wochenfrist_normal():
    # Ereignis Montag 14.12.2026 + 2 Wochen = Montag 28.12.2026
    assert fristende(date(2026, 12, 14), 2, "wochen").ende == date(2026, 12, 28)


def test_wochenfrist_endet_an_neujahr():
    # Freitag 18.12.2026 + 2 Wochen = Fr 01.01.2027 (Neujahr) -> Mo 04.01.2027
    erg = fristende(date(2026, 12, 18), 2, "wochen")
    assert erg.rechnerisches_ende == date(2027, 1, 1)
    assert erg.ende == date(2027, 1, 4)


def test_monatsfrist_31_januar_und_samstag():
    # 31.01.2026 + 1 Monat: den 31.02. gibt es nicht -> 28.02.2026 (Samstag) -> Mo 02.03.2026
    erg = fristende(date(2026, 1, 31), 1, "monate")
    assert erg.rechnerisches_ende == date(2026, 2, 28)
    assert erg.ende == date(2026, 3, 2)


def test_monatsfrist_schaltjahr():
    assert fristende(date(2028, 1, 31), 1, "monate").ende == date(2028, 2, 29)


def test_tagesfrist_heiligabend_zaehlt_als_werktag():
    assert fristende(date(2026, 12, 14), 10, "tage").ende == date(2026, 12, 24)


def test_tagesfrist_weihnachten():
    # 22.12.2026 + 3 Tage = Fr 25.12. -> Sa, So -> Mo 28.12.2026
    assert fristende(date(2026, 12, 22), 3, "tage").ende == date(2026, 12, 28)


def test_fronleichnam_verschiebt():
    assert fristende(date(2026, 5, 21), 2, "wochen").ende == date(2026, 6, 5)


def test_beginnfrist_monat():
    # § 187 Abs. 2: Beginn 01.03.2026, 1 Monat -> endet 31.03.2026
    erg = fristende(date(2026, 3, 1), 1, "monate", beginnfrist=True, verschieben=False)
    assert erg.ende == date(2026, 3, 31)


def test_jahresfrist_vom_29_februar():
    erg = fristende(date(2028, 2, 29), 1, "jahre", verschieben=False)
    assert erg.ende == date(2029, 2, 28)


@pytest.mark.parametrize("text, erwartet", [
    ("2 Wochen", (2, "wochen")), ("1 Monat", (1, "monate")),
    ("14 Tage", (14, "tage")), ("1 jahr", (1, "jahre")),
])
def test_frist_lesen(text, erwartet):
    assert lies_frist(text) == erwartet


@pytest.mark.parametrize("text", ["zwei Wochen", "2 Stunden", "0 Tage", ""])
def test_frist_ungueltig(text):
    with pytest.raises(ValueError):
        lies_frist(text)


def test_datum_lesen():
    assert lies_datum("18.12.2026") == lies_datum("2026-12-18") == date(2026, 12, 18)


def test_kommandozeile(capsys):
    main(["18.12.2026", "2 Wochen"])
    ausgabe = capsys.readouterr().out
    assert "FRISTENDE: Montag, 04.01.2027" in ausgabe
    assert "Neujahr" in ausgabe
    assert "keine Rechtsberatung" in ausgabe
