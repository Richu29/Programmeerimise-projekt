import tempfile
import unittest
from pathlib import Path

from andmed import laadi, salvesta, uus_nadal
from planeerija import (
    kellaajaks,
    leia_soovitused,
    liikumisaeg,
    loengud_kattuvad,
    minutiteks,
    vahendite_hulk,
)


class TestPlaneerija(unittest.TestCase):
    def test_kellaaja_teisendused(self):
        self.assertEqual(minutiteks("09:15"), 555)
        self.assertEqual(kellaajaks(555), "09:15")
        with self.assertRaises(ValueError):
            minutiteks("25:00")
        with self.assertRaises(ValueError):
            minutiteks("abc")

    def test_vahendid_ja_liikumisaeg(self):
        self.assertEqual(vahendite_hulk(" Arvuti,  Raamat , arvuti "), {"arvuti", "raamat"})
        ajad = {"delta|kohvik": 5}
        self.assertEqual(liikumisaeg("delta", "delta", ajad), 0)
        self.assertEqual(liikumisaeg("kohvik", "delta", ajad), 5)
        with self.assertRaises(ValueError):
            liikumisaeg("delta", "peahoone", ajad)

    def test_loengute_kattuvus(self):
        loengud = [{"nimi": "A", "algus": 600, "lopp": 690, "asukoht": "delta"}]
        self.assertTrue(loengud_kattuvad(630, 720, loengud))
        self.assertFalse(loengud_kattuvad(690, 750, loengud))
        self.assertTrue(loengud_kattuvad(610, 680, loengud, valitud_indeks=0))
        self.assertFalse(loengud_kattuvad(610, 680, loengud, valitud_indeks=0) is False)

    def test_soovituste_arvutus(self):
        loengud = [
            {"nimi": "Loeng 1", "algus": 540, "lopp": 630, "asukoht": "delta"},
            {"nimi": "Loeng 2", "algus": 720, "lopp": 810, "asukoht": "peahoone"},
        ]
        tegevused = [
            {"nimi": "Koodimine", "kestus": 45, "asukoht": "delta", "vahendid": ["arvuti"]},
            {"nimi": "Raamatukogu", "kestus": 30, "asukoht": "peahoone", "vahendid": ["raamat"]},
            {"nimi": "Liiga pikk", "kestus": 90, "asukoht": "delta", "vahendid": []},
        ]
        ajad = {"delta|peahoone": 15}
        tulemused = leia_soovitused(loengud, tegevused, {"arvuti"}, ajad)
        self.assertEqual(len(tulemused), 1)
        sobivad_nimed = [s["tegevus"]["nimi"] for s in tulemused[0]["sobivad"]]
        self.assertEqual(sobivad_nimed, ["Koodimine"])
        self.assertEqual(tulemused[0]["sobivad"][0]["varu"], 30)

    def test_andmete_salvestamine_ja_vigane_fail(self):
        with tempfile.TemporaryDirectory() as ajutine_kaust:
            fail = Path(ajutine_kaust) / "test_andmed.json"
            nadal = uus_nadal()
            salvesta(nadal, fail)
            loetud = laadi(fail)
            self.assertEqual(loetud["paev"], "Esmaspäev")

            fail.write_text('{"vigane": true}', encoding="utf-8")
            with self.assertRaises(ValueError):
                laadi(fail)


if __name__ == "__main__":
    unittest.main()