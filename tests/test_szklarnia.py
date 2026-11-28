#!/usr/bin/env python3
"""Mini szklarnia na parapecie — obliczenia (szklarnia.py) i osobny tor w kolektorze.

Najważniejsze, co może pęknąć: czujnik szklarni wchodzi do pokoi (przy pustym
TUYA_DEVICE_IDS kolektor bierze całe konto, a kategoria wsdcg jest ta sama co u pokoi)
i wtedy 90–100% wilgotności w zamkniętej szklarni zalewa dom alarmami. Testy przebiegu
patrzą więc na pliki: data/*.csv i data/index.json mają zostać bez szklarni.
"""

from __future__ import annotations

import csv
import io
import json
import os
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import fetch  # noqa: E402
import rosliny  # noqa: E402
from test_przyrostowe import AtrapaTuya, GODZ, PrzebiegKolektora, tydzien_odczytow  # noqa: E402

KODY = {"temp": "va_temperature", "wilg": "va_humidity", "bateria": "battery_percentage"}
TERAZ = 1_764_356_400_000          # 28.11.2025 19:00 UTC — stała, testy nie zależą od pory dnia


def konf(**zmiany) -> dict:
    k = {"czujnik": "szk", "nazwa": "Szklarnia", "pokoj": None, "od": None,
         "lampa": {"od": "09:00", "do": "21:00"}, "kody": dict(KODY)}
    k.update(zmiany)
    return k


def wiersze(od: int, do: int, krok: int, temp, wilg=45.0, bateria=100) -> list[dict]:
    """Wiersze CSV czujnika co `krok`; temp/wilg to liczba albo funkcja czasu."""
    out, t = [], od
    while t <= do:
        for kod, v in (("va_temperature", temp), ("va_humidity", wilg), ("battery_percentage", bateria)):
            out.append({"ts": rosliny.iso(t), "device_id": "szk", "code": kod,
                        "value": str(v(t) if callable(v) else v)})
        t += krok
    return out


class TestKonfiguracja(unittest.TestCase):

    def setUp(self):
        import szklarnia
        self.s = szklarnia

    def test_prawdziwy_plik_jest_poprawny(self):
        k = self.s.wczytaj_konfiguracje((REPO / "szklarnia.json").read_text(encoding="utf-8"))
        self.assertEqual(k["kody"]["wilg"], "va_humidity")
        self.assertEqual(k["lampa"], {"od": "09:00", "do": "21:00"})
        rosliny_json = json.loads((REPO / "rosliny.json").read_text(encoding="utf-8"))
        self.assertNotIn(k["czujnik"], {r["czujnik"] for r in rosliny_json["rosliny"]})
        zbieraj = (REPO / ".github" / "workflows" / "zbieraj.yml").read_text(encoding="utf-8")
        self.assertNotIn(k["czujnik"], zbieraj, "czujnik szklarni w TUYA_DEVICE_IDS byłby pokojem")

    def test_bez_szklarni(self):
        self.assertIsNone(self.s.wczytaj_konfiguracje('{"opis": "nic"}'))

    def test_bledy_maja_polski_opis(self):
        zle = [
            "{zepsuty",
            '{"szklarnia": {"nazwa": "S", "kody": {"temp": "a", "wilg": "b"}}}',
            '{"szklarnia": {"czujnik": "x", "nazwa": "S", "kody": {"temp": "a"}}}',
            '{"szklarnia": {"czujnik": "x", "nazwa": "S", "kody": {"temp": "a", "wilg": "a"}}}',
            '{"szklarnia": {"czujnik": "x", "nazwa": "S", "kody": {"temp": "a", "wilg": "b", "gleba": "c"}}}',
            '{"szklarnia": {"czujnik": "x", "nazwa": "S", "od": "2026-11-28", "kody": {"temp": "a", "wilg": "b"}}}',
            '{"szklarnia": {"czujnik": "x", "nazwa": "S", "lampa": {"od": "9:00", "do": "21:00"}, '
            '"kody": {"temp": "a", "wilg": "b"}}}',
            '{"szklarnia": {"czujnik": "x", "nazwa": "S", "lampa": {"od": "21:00", "do": "21:00"}, '
            '"kody": {"temp": "a", "wilg": "b"}}}',
        ]
        for tekst in zle:
            with self.subTest(tekst=tekst), self.assertRaises(ValueError) as e:
                self.s.wczytaj_konfiguracje(tekst)
            self.assertIn("szklarnia.json", str(e.exception))


class TestStan(unittest.TestCase):

    def setUp(self):
        import szklarnia
        self.s = szklarnia

    def stan(self, w, teraz=TERAZ, **k):
        return self.s.stan_szklarni(konf(**k), w, teraz)

    def rodzaje(self, stan) -> list[str]:
        return [u["rodzaj"] for u in stan["uwagi"]]

    def test_zwykly_wieczor(self):
        st = self.stan(wiersze(TERAZ - 30 * GODZ, TERAZ - 60_000, GODZ // 4, 21.5, 45.0))
        self.assertEqual(st["ostatnie"]["temp"]["v"], 21.5)
        self.assertEqual(st["ostatnie"]["wilg"]["v"], 45.0)
        self.assertEqual(st["ostatnie"]["bateria"]["v"], 100)
        self.assertEqual(st["doba"]["temp"], [21.5, 21.5])
        self.assertEqual(st["uwagi"], [])
        self.assertEqual(st["lampa"], {"od": "09:00", "do": "21:00"})
        self.assertEqual(len(st["szereg"]["temp"]), self.s.GODZIN_SZEREGU + 1)

    def test_zimno_dopiero_po_godzinie(self):
        krotko = self.stan(wiersze(TERAZ - 5 * GODZ, TERAZ - 60_000, GODZ // 4,
                                   lambda t: 14.0 if t > TERAZ - GODZ // 2 else 20.0))
        self.assertNotIn("zimno", self.rodzaje(krotko), "chwilowy spadek to nie zimno")
        dlugo = self.stan(wiersze(TERAZ - 5 * GODZ, TERAZ - 60_000, GODZ // 4,
                                  lambda t: 14.0 if t > TERAZ - 2 * GODZ else 20.0))
        self.assertIn("zimno", self.rodzaje(dlugo))
        self.assertIn("14,0 °C", dlugo["uwagi"][0]["tekst"])

    def test_goraco(self):
        st = self.stan(wiersze(TERAZ - 5 * GODZ, TERAZ - 60_000, GODZ // 4, 33.5))
        self.assertEqual(self.rodzaje(st), ["goraco"])
        self.assertEqual(st["do_zgloszenia"], [], "temperatura to rada na karcie, nie awaria")

    def test_paruje_po_szesciu_godzinach(self):
        st = self.stan(wiersze(TERAZ - 7 * GODZ, TERAZ - 60_000, GODZ // 4, 22.0, 97.0))
        self.assertIn("wilgotno", self.rodzaje(st))
        krotko = self.stan(wiersze(TERAZ - 7 * GODZ, TERAZ - 60_000, GODZ // 4, 22.0,
                                   lambda t: 97.0 if t > TERAZ - 3 * GODZ else 70.0))
        self.assertNotIn("wilgotno", self.rodzaje(krotko))

    def test_slaba_bateria_do_watchdoga(self):
        st = self.stan(wiersze(TERAZ - 3 * GODZ, TERAZ - 60_000, GODZ // 4, 21.0, bateria=15))
        self.assertIn("bateria", self.rodzaje(st))
        self.assertTrue(any("bateria" in z for z in st["do_zgloszenia"]))

    def test_cisza_na_ekranie_po_3_h_do_watchdoga_po_6_h(self):
        w = wiersze(TERAZ - 20 * GODZ, TERAZ - 4 * GODZ, GODZ // 4, 21.0)
        st = self.stan(w)
        self.assertEqual(self.rodzaje(st), ["czujnik"])
        self.assertEqual(st["do_zgloszenia"], [])
        st = self.stan(w, teraz=TERAZ + 3 * GODZ)
        self.assertTrue(any("milczy" in z for z in st["do_zgloszenia"]))

    def test_bez_odczytow(self):
        st = self.stan([])
        self.assertEqual(self.rodzaje(st), ["czujnik"])
        self.assertEqual(st["ostatnie"], {})
        self.assertEqual(st["do_zgloszenia"], [], "nowy czujnik bez odczytów to jeszcze nie awaria")


class TorSzklarni(PrzebiegKolektora):
    """main() z pokojem, szklarnią i atrapą Tuya. Ścieżki wpisane wprost — na wersji sprzed
    toru szklarni test ma polec na zachowaniu (szklarnia w pokojach, brak stanu)."""

    URZADZENIA = ("salon",)
    KATALOG = Path("data") / "szklarnia"
    STAN = KATALOG / "stan.json"
    SPEC = {"status": [
        {"code": "va_temperature", "type": "Integer", "values": '{"unit":"℃","min":-200,"max":600,"scale":1}'},
        {"code": "va_humidity", "type": "Integer", "values": '{"unit":"%","min":0,"max":1000,"scale":1}'},
        {"code": "battery_percentage", "type": "Integer", "values": '{"unit":"%","min":0,"max":100,"scale":0}'},
        {"code": "temp_unit_convert", "type": "Enum", "values": '{"range":["c","f"]}'},
    ]}

    def odczyty(self) -> list[dict]:
        """Jak prawdziwy czujnik 28.11: 16 wpisów na godzinę, wilgotność w dziesiątych."""
        out, t = [], self.teraz - 3 * GODZ
        while t < self.teraz - 60_000:
            out += [{"code": "va_temperature", "value": 215, "event_time": t},
                    {"code": "va_humidity", "value": 450, "event_time": t + 1000}]
            t += GODZ // 8
        out.append({"code": "battery_percentage", "value": 100, "event_time": self.teraz - 2 * GODZ})
        return out

    def napisz(self, tekst: str | None = None):
        tresc = tekst if tekst is not None else json.dumps({"szklarnia": {
            "czujnik": "szk", "nazwa": "Szklarnia", "kody": KODY, "lampa": {"od": "09:00", "do": "21:00"}}})
        (self.katalog / "szklarnia.json").write_text(tresc, encoding="utf-8")

    def atrapa(self) -> AtrapaTuya:
        return AtrapaTuya({"salon": tydzien_odczytow(self.teraz), "szk": self.odczyty()},
                          specyfikacje={"szk": self.SPEC})

    def przebieg_z(self, atrapa: AtrapaTuya, lista: str) -> str:
        srodowisko = {"TUYA_CLIENT_ID": "x", "TUYA_CLIENT_SECRET": "y", "TUYA_DEVICE_IDS": lista,
                      "TUYA_SINCE": "", "TZ_LOCAL": "Europe/Warsaw"}
        wyjscie = io.StringIO()
        with mock.patch.dict(os.environ, srodowisko), \
                mock.patch.object(fetch, "Tuya", lambda *a, **k: atrapa), \
                mock.patch.object(fetch, "fetch_outdoor", return_value=([], None)), \
                mock.patch.object(fetch, "fetch_weather", return_value=None), \
                mock.patch.object(sys, "argv", ["fetch.py"]), \
                mock.patch.object(fetch, "ROSLINY_PLIK", self.katalog / "rosliny.json", create=True), \
                mock.patch.object(fetch, "SZKLARNIA_PLIK", self.katalog / "szklarnia.json", create=True), \
                redirect_stdout(wyjscie):
            self.kod = fetch.main()
        return wyjscie.getvalue()

    def csv_pokoi(self) -> set[str]:
        out = set()
        for plik in fetch.DATA_DIR.glob("[0-9]*.csv"):
            with plik.open(encoding="utf-8") as f:
                out |= {r["device_id"] for r in csv.DictReader(f)}
        return out

    def csv_szklarni(self) -> list[dict]:
        out = []
        for plik in self.KATALOG.glob("[0-9]*.csv"):
            with plik.open(encoding="utf-8") as f:
                out += list(csv.DictReader(f))
        return out

    def stan(self) -> dict:
        if not self.STAN.exists():
            return {"blad": "", "szklarnia": None, "urzadzenia": {}, "alerty": []}
        return json.loads(self.STAN.read_text(encoding="utf-8"))


class TestTorSzklarni(TorSzklarni):

    def test_szklarnia_nie_jest_pokojem_nawet_przy_pustej_liscie(self):
        self.napisz()
        self.przebieg_z(self.atrapa(), "")
        self.assertEqual(self.kod, 0)
        manifest = json.loads(fetch.MANIFEST.read_text(encoding="utf-8"))["devices"]
        self.assertNotIn("szk", manifest, "szklarnia weszła jako pokój")
        self.assertEqual(self.csv_pokoi(), {"salon"})
        self.assertEqual({r["device_id"] for r in self.csv_szklarni()}, {"szk"})

    def test_wpisana_do_tuya_device_ids_dalej_nie_jest_pokojem(self):
        self.napisz()
        self.przebieg_z(self.atrapa(), "salon,szk")
        manifest = json.loads(fetch.MANIFEST.read_text(encoding="utf-8"))["devices"]
        self.assertNotIn("szk", manifest)
        self.assertEqual(self.stan()["szklarnia"]["ostatnie"]["temp"]["v"], 21.5)

    def test_stan_skale_i_przerzedzenie(self):
        self.napisz()
        self.przebieg_z(self.atrapa(), "salon")
        stan = self.stan()
        self.assertIsNone(stan["blad"])
        s = stan["szklarnia"]
        self.assertEqual(s["ostatnie"]["temp"]["v"], 21.5)
        self.assertEqual(s["ostatnie"]["wilg"]["v"], 45.0, "wilgotność ma scale=1 (450 = 45,0%)")
        self.assertEqual(s["ostatnie"]["bateria"]["v"], 100)
        self.assertEqual(s["uwagi"], [])
        self.assertNotIn("do_zgloszenia", s, "lista dla watchdoga idzie do „alerty”, nie na stronę")
        temp = [r for r in self.csv_szklarni() if r["code"] == "va_temperature"]
        self.assertLessEqual(len(temp), 4, "ok. 24 stałe odczyty w 3 godz. powinny się zwinąć do kilku")
        self.assertIn("pobrane_do", stan["urzadzenia"]["szk"])

    def test_drugi_przebieg_z_kursora_bez_specyfikacji(self):
        self.napisz()
        atrapa = self.atrapa()
        self.przebieg_z(atrapa, "salon")
        przed = len(atrapa.zapytania)
        self.przebieg_z(atrapa, "salon")
        drugie = atrapa.zapytania[przed:]
        self.assertFalse([p for p, _ in drugie if p == "/v1.0/devices/szk/specifications"],
                         "skale mają być zapamiętane w stan.json")
        logi = [prm for p, prm in drugie if p == "/v1.0/devices/szk/logs"]
        self.assertTrue(logi)
        self.assertGreaterEqual(int(logi[0]["start_time"]), self.teraz - int(1.5 * GODZ))

    def test_zepsuty_plik_nie_zatrzymuje_pokoi_i_alarmuje(self):
        self.napisz("{zepsuty")
        self.przebieg_z(self.atrapa(), "salon")
        self.assertEqual(self.kod, 0)
        self.assertEqual(self.csv_pokoi(), {"salon"})
        stan = self.stan()
        self.assertIn("JSON", stan["blad"] or "")
        self.assertTrue(stan["alerty"], "watchdog nie zobaczy błędu")

    def test_czujnik_pokojowy_w_polu_czujnik_to_blad(self):
        self.napisz(json.dumps({"szklarnia": {"czujnik": "salon", "nazwa": "Szklarnia", "kody": KODY}}))
        self.przebieg_z(self.atrapa(), "salon")
        self.assertEqual(self.kod, 0)
        self.assertIn("pokojowy", self.stan()["blad"] or "")
        self.assertEqual(self.csv_pokoi(), {"salon"})


if __name__ == "__main__":
    unittest.main()
