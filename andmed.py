"""Töö: loengutevahelise aja planeerija.
Tegijad: Ats Põtter ja Richard Anmann.

Käivitamine: ava projekti kaustas terminal ja sisesta python gui.py.
Tekstiliidese käivitamiseks sisesta python planeerija.py.
Vaja on Python 3.9 või uuemat koos Tkinteri (Tcl/Tk) toega.
Hoia gui.py, planeerija.py, andmed.py ja naidis.json samas kaustas.
Sisestused salvestatakse automaatselt faili kasutaja_andmed.json.

Allikad: aine projekti juhend ja autorite projektiidee.
"""

import json
from pathlib import Path

PAEVAD = ("Esmaspäev", "Teisipäev", "Kolmapäev", "Neljapäev", "Reede")
ANDMEFAIL = Path(__file__).with_name("kasutaja_andmed.json")


def on_taisarf(vaartus):
    """Kontrolli, et väärtus oleks täisarv ja mitte tõeväärtus."""
    return isinstance(vaartus, int) and not isinstance(vaartus, bool)


def uus_nadal():
    """Loo igale nädalapäevale eraldi tühjad andmekogud."""
    return {
        "paev": PAEVAD[0],
        "paevad": {
            paev: {
                "loengud": [],
                "tegevused": [],
                "vahendid": "",
                "ajad": {},
                "mustandid": {},
            }
            for paev in PAEVAD
        },
    }


def laadi(fail=ANDMEFAIL):
    """Loe salvestatud nädal ja kontrolli andmete struktuuri."""
    if not fail.exists():
        return uus_nadal()
    andmed = json.loads(fail.read_text(encoding="utf-8"))
    try:
        assert isinstance(andmed, dict)
        assert andmed["paev"] in PAEVAD
        assert isinstance(andmed["paevad"], dict)
        for paev in PAEVAD:
            rida = andmed["paevad"][paev]
            assert isinstance(rida["vahendid"], str)
            assert isinstance(rida["ajad"], dict)
            assert all(
                isinstance(k, str) and isinstance(v, str)
                for k, v in rida["ajad"].items()
            )
            assert isinstance(rida["mustandid"], dict)
            for liik, valjad in rida["mustandid"].items():
                assert liik in ("loengud", "tegevused")
                assert isinstance(valjad, list) and len(valjad) == 4
                assert all(isinstance(v, str) for v in valjad)
            for liik in ("loengud", "tegevused"):
                assert isinstance(rida[liik], list)
                for kirje in rida[liik]:
                    assert isinstance(kirje["nimi"], str) and kirje["nimi"].strip()
                    assert isinstance(kirje["asukoht"], str) and kirje["asukoht"].strip()
                    if liik == "loengud":
                        assert on_taisarf(kirje["algus"]) and on_taisarf(kirje["lopp"])
                        assert 0 <= kirje["algus"] < kirje["lopp"] <= 1440
                    else:
                        assert on_taisarf(kirje["kestus"]) and kirje["kestus"] > 0
                        assert isinstance(kirje["vahendid"], list)
                        assert all(isinstance(v, str) for v in kirje["vahendid"])
    except (KeyError, TypeError, AssertionError) as viga:
        raise ValueError("Salvestatud andmefaili struktuur on vigane.") from viga
    return andmed


def salvesta(andmed, fail=ANDMEFAIL):
    """Kirjuta andmed ajutisse faili ja asenda seejärel senine salvestus."""
    ajutine = fail.with_suffix(".tmp")
    ajutine.write_text(
        json.dumps(andmed, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    ajutine.replace(fail)