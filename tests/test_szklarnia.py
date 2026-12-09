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
        # co posadzone 28.11, w kolejności doniczek od właściciela (3.12): tył od lewej, potem przód od lewej
        self.assertEqual([r["gatunek"] for r in k["rosliny"]],
                         ["szalotka", "kwiatki", "pomidor", "cebula", "melisa", "bazylia"])
        # wschody przekazane w czacie (zdjęcia od właściciela): kwiatki 3.12, bazylia 4.12, reszta 6.12
        self.assertEqual({r["gatunek"]: r["wzeszlo"] for r in k["rosliny"] if r["wzeszlo"]},
                         {"kwiatki": "2026-12-03", "bazylia": "2026-12-04", "szalotka": "2026-12-06",
                          "pomidor": "2026-12-06", "melisa": "2026-12-06", "cebula": "2026-12-06"})
        self.assertTrue(all(r["miejsce"] for r in k["rosliny"]))

    def test_rosliny_nazwami_albo_obiektami(self):
        k = self.s.wczytaj_konfiguracje('{"szklarnia": {"czujnik": "x", "nazwa": "S", "kody": {"temp": "a", "wilg": "b"}, '
                                        '"rosliny": ["bazylia", {"gatunek": "melisa", "miejsce": "przód", "wzeszlo": "2026-12-05"}]}}')
        self.assertEqual(k["rosliny"], [{"gatunek": "bazylia", "miejsce": None, "wzeszlo": None},
                                        {"gatunek": "melisa", "miejsce": "przód", "wzeszlo": "2026-12-05"}])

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
            '{"szklarnia": {"czujnik": "x", "nazwa": "S", "rosliny": ["bazylia", "rzodkiewka"], '
            '"kody": {"temp": "a", "wilg": "b"}}}',
            '{"szklarnia": {"czujnik": "x", "nazwa": "S", "rosliny": ["bazylia", "bazylia"], '
            '"kody": {"temp": "a", "wilg": "b"}}}',
            '{"szklarnia": {"czujnik": "x", "nazwa": "S", "rosliny": "bazylia", "kody": {"temp": "a", "wilg": "b"}}}',
            '{"szklarnia": {"czujnik": "x", "nazwa": "S", "rosliny": [{"gatunek": "bazylia", "wzeszlo": "3.12"}], '
            '"kody": {"temp": "a", "wilg": "b"}}}',
            '{"szklarnia": {"czujnik": "x", "nazwa": "S", "rosliny": [{"gatunek": "bazylia"}, "bazylia"], '
            '"kody": {"temp": "a", "wilg": "b"}}}',
            '{"szklarnia": {"czujnik": "x", "nazwa": "S", "rosliny": [{"miejsce": "tył"}], "kody": {"temp": "a", "wilg": "b"}}}',
        ]
        for tekst in zle:
            with self.subTest(tekst=tekst), self.assertRaises(ValueError) as e:
                self.s.wczytaj_konfiguracje(tekst)
            self.assertIn("szklarnia.json", str(e.exception))


class TestStan(unittest.TestCase):

    def setUp(self):
        import szklarnia
        self.s = szklarnia

    def test_co_rosnie_z_terminami_wschodow(self):
        st = self.stan([], rosliny=[{"gatunek": "bazylia", "miejsce": "przód, środek", "wzeszlo": None},
                                    {"gatunek": "cebula", "miejsce": None, "wzeszlo": None}])
        self.assertEqual([r["nazwa"] for r in st["rosliny"]], ["Bazylia", "Cebula"])
        self.assertEqual(st["rosliny"][0]["miejsce"], "przód, środek")
        self.assertEqual(st["rosliny"][1]["gatunek"], "cebula")
        for r in st["rosliny"]:
            a, b = r["wschody"]
            self.assertLess(a, b)
            self.assertTrue(r["dalej"])
            self.assertIsNone(r["wzeszlo"])
        self.assertEqual(self.stan([])["rosliny"], [], "bez listy w konfiguracji — pusto, nie błąd")

    def test_wzeszlo_kazdej_rosliny_przelacznik_przed_plikiem(self):
        rosl = [{"gatunek": "kwiatki", "miejsce": None, "wzeszlo": "2026-12-03"},
                {"gatunek": "bazylia", "miejsce": None, "wzeszlo": None},
                {"gatunek": "melisa", "miejsce": None, "wzeszlo": None}]
        w = self.s.wzeszly_z_env('{"wzeszlo": "2026-12-01", "wzeszly": {"kwiatki": null, "bazylia": "2026-12-04", '
                                 '"rzodkiewka": "2026-12-01", "melisa": "jutro"}}')
        self.assertEqual(w, {"kwiatki": None, "bazylia": "2026-12-04"}, "nieznane gatunki i złe daty odpadają")
        st = self.s.stan_szklarni(konf(rosliny=rosl), [], TERAZ, wzeszly=w)
        self.assertEqual([r["wzeszlo"] for r in st["rosliny"]], [None, "2026-12-04", None],
                         "„jeszcze nie” z aplikacji zdejmuje datę z pliku")
        st = self.s.stan_szklarni(konf(rosliny=rosl), [], TERAZ)
        self.assertEqual(st["rosliny"][0]["wzeszlo"], "2026-12-03", "bez przełącznika zostaje data z pliku")
        self.assertEqual(st["etap"], "kielkowanie", "wschody jednej rośliny nie zmieniają etapu całej szklarni")

    # ---- przednia szyba (6.12): trzy pozycje — zamknięta, na patyczkach, otwarta na podpórce ----
    def rosl(self, *wzeszle, n=4):
        g = ["szalotka", "kwiatki", "pomidor", "cebula", "melisa", "bazylia"][:n]
        return [{"gatunek": x, "miejsce": None, "wzeszlo": "2026-12-03" if i < len(wzeszle) and wzeszle[i] else None}
                for i, x in enumerate(g)]

    def szyba(self, temp, rosliny, wilg=55.0, wzeszlo=None, poprz=None, teraz=TERAZ):
        return self.s.stan_szklarni(konf(rosliny=rosliny), wiersze(teraz - 5 * GODZ, teraz - 60_000, GODZ // 4, temp, wilg),
                                    teraz, wzeszlo=wzeszlo, poprzednia_szyba=poprz)

    def pozycja(self, stan, kod="siewki", godz_temu=5):
        return {"stan": stan, "kod": kod, "od": rosliny.iso(TERAZ - godz_temu * GODZ)}

    def uwaga(self, st, rodzaj):
        return next((u["tekst"] for u in st["uwagi"] if u["rodzaj"] == rodzaj), None)

    def test_szyba_zamknieta_przed_wschodami_i_po_nich(self):
        """9.12: szklarnia jest nieszczelna i stoi nad kaloryferem — zamknięta po wschodach miała
        19–22 °C i 50–80%, otwarta 6.12 była o 4 °C cieplejsza i o 11 pkt suchsza od kuchni."""
        st = self.szyba(20.0, self.rosl())
        self.assertEqual((st["szyba"]["stan"], st["szyba"]["kod"]), ("zamknieta", "kielkowanie"))
        st = self.szyba(20.0, self.rosl(True), poprz=self.pozycja("zamknieta", "kielkowanie", 50))
        self.assertEqual((st["szyba"]["stan"], st["szyba"]["kod"]), ("zamknieta", "siewki"))
        self.assertIn("znad kaloryfera", st["szyba"]["tekst"])
        self.assertFalse({"zamknij", "uchyl", "otworz"} & set(self.rodzaje(st)), "po wschodach szyby się nie rusza")
        self.assertEqual(self.szyba(20.0, self.rosl(), wzeszlo="2026-12-06")["szyba"]["stan"], "zamknieta",
                         "„Wzeszło” całej szklarni też")
        st = self.szyba(20.0, self.rosl(True, True), poprz=self.pozycja("szpara", "siewki", 60))
        self.assertEqual((st["szyba"]["stan"], st["szyba"]["kod"]), ("zamknieta", "siewki"))
        self.assertFalse({"zamknij", "uchyl", "otworz"} & set(self.rodzaje(st)),
                         "stan sprzed 9.12 (szpara jako punkt wyjścia) — szyba i tak stała zamknięta, bez powiadomienia")

    def test_szyba_o_jedna_pozycje_z_tego_co_mierzy_czujnik(self):
        zamknieta = self.pozycja("zamknieta")
        st = self.szyba(27.0, self.rosl(True), poprz=zamknieta)
        self.assertEqual((st["szyba"]["stan"], st["szyba"]["kod"]), ("szpara", "cieplo"))
        self.assertIn("27,0 °C, od godziny powyżej 26 °C. Uchyl przednią szybę na patyczkach", self.uwaga(st, "uchyl"))
        st = self.szyba(21.0, self.rosl(True), wilg=88.0, poprz=zamknieta)
        self.assertEqual((st["szyba"]["stan"], st["szyba"]["kod"]), ("szpara", "wilgotno"))
        self.assertEqual(self.szyba(16.5, self.rosl(True), poprz=zamknieta)["szyba"]["stan"], "zamknieta",
                         "bardziej zamknąć się nie da — przy 16 °C mówi alarm „za zimno”")
        szpara = self.pozycja("szpara", "wilgotno")
        st = self.szyba(27.0, self.rosl(True), poprz=szpara)
        self.assertEqual((st["szyba"]["stan"], st["szyba"]["kod"]), ("otwarta", "cieplo"))
        self.assertIn("Otwórz przednią szybę na podpórce", self.uwaga(st, "otworz"))
        st = self.szyba(21.0, self.rosl(True), wilg=88.0, poprz=szpara)
        self.assertEqual((st["szyba"]["stan"], st["szyba"]["kod"]), ("otwarta", "wilgotno"))
        st = self.szyba(16.5, self.rosl(True), poprz=szpara)
        self.assertEqual((st["szyba"]["stan"], st["szyba"]["kod"]), ("zamknieta", "zimno"))
        self.assertIn("16,5 °C, od godziny poniżej 17 °C. Zamknij przednią szybę", self.uwaga(st, "zamknij"))
        st = self.szyba(21.0, self.rosl(True), wilg=37.0, poprz=szpara)
        self.assertEqual((st["szyba"]["stan"], st["szyba"]["kod"]), ("zamknieta", "sucho"))
        st = self.szyba(16.5, self.rosl(True), poprz=self.pozycja("otwarta", "wilgotno"))
        self.assertEqual(st["szyba"]["stan"], "szpara", "z otwartej o jedną pozycję, nie od razu do zamkniętej")
        self.assertIn("Opuść przednią szybę na patyczki", self.uwaga(st, "uchyl"))
        st = self.szyba(16.5, self.rosl(True), poprz=self.pozycja("szpara", "wilgotno", godz_temu=0.5))
        self.assertEqual(st["szyba"]["stan"], "szpara", "godzina po zmianie — szklarnia jeszcze nie zareagowała")

    def test_szyba_powrot_do_zamknietej_z_zapasem(self):
        szpara = self.pozycja("szpara", "wilgotno", 2)
        st = self.szyba(21.0, self.rosl(True), wilg=80.0, poprz=szpara)
        self.assertEqual(st["szyba"]["stan"], "szpara", "między 75 a 85% zostaje — histereza")
        self.assertEqual(st["szyba"]["od"], szpara["od"], "ten sam stan — „od” się nie przesuwa")
        self.assertIn("Zamkniesz, gdy spadnie do 24 °C i 75%", st["szyba"]["tekst"])
        st = self.szyba(25.0, self.rosl(True), poprz=self.pozycja("szpara", "cieplo", 2))
        self.assertEqual(st["szyba"]["stan"], "szpara", "25 °C — jeszcze nie z zapasem")
        st = self.szyba(21.0, self.rosl(True), wilg=70.0, poprz=szpara)
        self.assertEqual((st["szyba"]["stan"], st["szyba"]["kod"]), ("zamknieta", "siewki"))
        self.assertEqual(self.uwaga(st, "zamknij"), "Znowu 21,0 °C i 70%. Zamknij przednią szybę.")
        st = self.szyba(23.5, self.rosl(True), wilg=70.0, poprz=self.pozycja("otwarta", "cieplo", 2))
        self.assertEqual((st["szyba"]["stan"], st["szyba"]["kod"]), ("szpara", "powrot"))
        self.assertIn("wystarczy szpara. Opuść przednią szybę na patyczki", self.uwaga(st, "uchyl"))
        zamknieta = self.pozycja("zamknieta", "zimno", 2)
        st = self.szyba(17.5, self.rosl(True), poprz=zamknieta)
        self.assertEqual((st["szyba"]["stan"], st["szyba"]["kod"]), ("zamknieta", "zimno"), "między 17 a 18 °C — histereza")
        st = self.szyba(18.5, self.rosl(True), wilg=55.0, poprz=zamknieta)
        self.assertEqual((st["szyba"]["stan"], st["szyba"]["kod"]), ("zamknieta", "siewki"))
        self.assertIsNone(self.uwaga(st, "zamknij"), "zostaje zamknięta — nie ma czego ogłaszać")
        st = self.szyba(21.0, self.rosl(True), wilg=80.0, poprz={**self.pozycja("szpara", "wilgotno", 4), "komunikat": "stary"})
        self.assertIsNone(self.uwaga(st, "uchyl"), "komunikat o zmianie tylko przez 3 godziny")

    def test_szyba_przy_alarmie_bez_drugiej_uwagi_a_rada_po_wschodach(self):
        st = self.szyba(15.5, self.rosl(True), poprz=self.pozycja("szpara", "wilgotno"))
        self.assertEqual(st["szyba"]["stan"], "zamknieta")
        self.assertEqual([r for r in self.rodzaje(st) if r in ("zimno", "zamknij")], ["zimno"])
        # wzeszło w „Co rośnie”, a „Wzeszło” całej szklarni nie przełączone: rada bez folii na siewki
        st = self.szyba(21.0, self.rosl(True), wilg=36.0)
        self.assertIn("Zamknij przednią szybę i spryskaj ziemię wokół siewek", self.uwaga(st, "sucho"))

    def test_zepsuta_zmienna_nie_przeszkadza(self):
        for tekst in (None, "", "{zepsuty", "[]", '{"wzeszly": []}', '{"wzeszly": {"kwiatki": 5}}'):
            with self.subTest(tekst=tekst):
                self.assertEqual(self.s.wzeszly_z_env(tekst), {})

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
                                   lambda t: 15.0 if t > TERAZ - GODZ // 2 else 20.0))
        self.assertNotIn("zimno", self.rodzaje(krotko), "chwilowy spadek to nie zimno")
        dlugo = self.stan(wiersze(TERAZ - 5 * GODZ, TERAZ - 60_000, GODZ // 4,
                                  lambda t: 15.0 if t > TERAZ - 2 * GODZ else 20.0))
        self.assertIn("zimno", self.rodzaje(dlugo))
        self.assertIn("15,0 °C", dlugo["uwagi"][0]["tekst"])
        self.assertIn("16 °C", dlugo["uwagi"][0]["tekst"])

    def test_stala_temperatura_bez_odczytu_w_oknie_to_dalej_zimno(self):
        """Czujnik wysyła tylko przy zmianie, a przerzedzenie zostawia stałą wartość co 90 min
        (28–30.11): godzina bez odczytu to wartość trzymana, nie „nie wiadomo”."""
        w = [r for r in wiersze(TERAZ - 5 * GODZ, TERAZ - 60_000, GODZ // 4, 15.0)
             if rosliny._ms(r["ts"]) <= TERAZ - 80 * 60_000]
        self.assertIn("zimno", self.rodzaje(self.stan(w)))

    def test_goraco(self):
        st = self.stan(wiersze(TERAZ - 5 * GODZ, TERAZ - 60_000, GODZ // 4, 31.0))
        self.assertEqual(self.rodzaje(st), ["goraco"])
        self.assertEqual(st["do_zgloszenia"], [], "temperatura to rada na karcie, nie awaria")
        self.assertEqual(self.rodzaje(self.stan(wiersze(TERAZ - 5 * GODZ, TERAZ - 60_000, GODZ // 4, 29.5))), [])

    def test_paruje_przed_wschodami_to_informacja(self):
        st = self.stan(wiersze(TERAZ - 7 * GODZ, TERAZ - 60_000, GODZ // 4, 22.0, 97.0))
        self.assertEqual(self.rodzaje(st), ["paruje"])
        self.assertFalse(st["uwagi"][0]["pilne"])
        self.assertEqual(st["etap"], "kielkowanie")
        krotko = self.stan(wiersze(TERAZ - 7 * GODZ, TERAZ - 60_000, GODZ // 4, 22.0,
                                   lambda t: 97.0 if t > TERAZ - 3 * GODZ else 70.0))
        self.assertNotIn("paruje", self.rodzaje(krotko))

    def test_po_wschodach_za_wilgotno_zamiast_paruje(self):
        st = self.s.stan_szklarni(konf(), wiersze(TERAZ - 7 * GODZ, TERAZ - 60_000, GODZ // 4, 22.0, 92.0),
                                  TERAZ, wzeszlo="2026-12-05")
        self.assertEqual(self.rodzaje(st), ["wilgotno"])
        self.assertTrue(st["uwagi"][0]["pilne"])
        self.assertEqual(st["etap"], "siewki")
        self.assertEqual(st["progi"]["wilgotno"], 90.0)
        przed = self.stan(wiersze(TERAZ - 7 * GODZ, TERAZ - 60_000, GODZ // 4, 22.0, 92.0))
        self.assertEqual(self.rodzaje(przed), [], "przed wschodami 92% jest dobre")
        self.assertNotIn("wilgotno", przed["progi"])

    def test_za_sucho_zalezy_od_etapu(self):
        w = wiersze(TERAZ - 5 * GODZ, TERAZ - 60_000, GODZ // 4, 21.0, 38.0)
        st = self.stan(w)
        self.assertEqual(self.rodzaje(st), ["sucho"])
        self.assertIn("folią", st["uwagi"][0]["tekst"])
        self.assertEqual(st["progi"]["sucho"], 40.0)
        po = self.s.stan_szklarni(konf(), w, TERAZ, wzeszlo="2026-12-05")
        self.assertEqual(self.rodzaje(po), [], "po wschodach próg 35%")
        krotko = self.stan(wiersze(TERAZ - 5 * GODZ, TERAZ - 60_000, GODZ // 4, 21.0,
                                   lambda t: 38.0 if t > TERAZ - 2 * GODZ else 50.0))
        self.assertEqual(self.rodzaje(krotko), [], "dopiero po 3 godzinach")

    def test_prawdziwe_odczyty_28_30_11_bez_uwag(self):
        """Pierwsze dwie doby szklarni (noc ~19 °C, dzień 20,5–22 °C, wilgotność 44–74%)
        nie dają żadnej uwagi w żadnym przebiegu godzinowym."""
        with (REPO / "data" / "szklarnia" / "2026-11.csv").open(encoding="utf-8") as f:
            prawdziwe = [r for r in csv.DictReader(f) if r["ts"] <= "2026-11-30T15:00:00Z"]
        dev = prawdziwe[0]["device_id"]
        k = konf(czujnik=dev)
        t = rosliny._ms("2026-11-28T21:19:00Z")
        while t <= rosliny._ms("2026-11-30T15:19:00Z"):
            st = self.s.stan_szklarni(k, prawdziwe, t)
            self.assertEqual(self.rodzaje(st), [], rosliny.iso(t))
            t += GODZ

    def test_wzeszlo_ze_zmiennej(self):
        self.assertEqual(self.s.wzeszlo_z_env('{"wzeszlo": "2026-12-05"}'), "2026-12-05")
        for zle in (None, "", "{zepsuty", "[]", '{"wzeszlo": true}', '{"wzeszlo": "5.12.2026"}',
                    '{"wzeszlo": "2026-13-01"}', '{"wzeszlo": null}'):
            with self.subTest(zle=zle):
                self.assertIsNone(self.s.wzeszlo_z_env(zle))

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


class TestPowiadomienia(unittest.TestCase):
    """Plan powiadomień szklarni (szklarnia.zaplanuj_powiadomienia) — wzorem planera domu."""

    def setUp(self):
        import szklarnia
        import telefony
        from zoneinfo import ZoneInfo
        self.s, self.T = szklarnia, telefony
        self.strefa = ZoneInfo("Europe/Warsaw")
        self.plik = None

    def chwila(self, godz: int, minuta: int = 19, dzien: int = 2) -> int:
        from datetime import datetime
        return int(datetime(2026, 12, dzien, godz, minuta, tzinfo=self.strefa).timestamp() * 1000)

    def stan(self, *rodzaje, temp=21.0, wilg=50.0, wzeszlo=False) -> dict:
        progi = {"zimno": 16.0, "goraco": 30.0, "sucho": 35.0 if wzeszlo else 40.0}
        if wzeszlo:
            progi["wilgotno"] = 90.0
        return {"progi": progi, "ostatnie": {"temp": {"v": temp}, "wilg": {"v": wilg}},
                "uwagi": [{"rodzaj": r, "pilne": True, "tekst": f"tekst {r}"} for r in rodzaje]}

    def przebieg(self, stan, teraz, tryb="wlaczone", ustawienia=None, nr="1-1") -> list[dict]:
        self.plik = json.loads(json.dumps(self.s.zaplanuj_powiadomienia(
            stan, self.plik, teraz, self.strefa, tryb, nr, ustawienia)))
        return [w for w in self.plik["historia"] if w["przebieg"] == nr]

    def test_jedna_wysylka_na_epizod_z_trescia_karty(self):
        nowe = self.przebieg(self.stan("zimno", temp=15.2), self.chwila(10))
        self.assertEqual(len(nowe), 1)
        w = nowe[0]
        self.assertEqual((w["tytul"], w["tresc"], w["tag"], w["url"]),
                         ("Szklarnia: za zimno", "tekst zimno", "szklarnia-zimno", "#szklarnia"))
        self.assertEqual(w["telefony"], ["android", "iphone"])
        self.assertIs(w["na_sucho"], False)
        self.assertEqual(self.przebieg(self.stan("zimno", temp=15.0), self.chwila(11), nr="2-1"), [])

    def test_szyba_zamknij_uchyl_otworz_jako_powiadomienia(self):
        nowe = self.przebieg(self.stan("zamknij", temp=16.6), self.chwila(10))
        self.assertEqual([(w["tytul"], w["tresc"], w["tag"]) for w in nowe],
                         [("Szklarnia: zamknij szybę", "tekst zamknij", "szklarnia-zamknij")])
        self.przebieg(self.stan(temp=17.6), self.chwila(11), nr="2-1")
        nowe = self.przebieg(self.stan("uchyl", temp=18.4), self.chwila(12), nr="3-1")
        self.assertEqual([w["tytul"] for w in nowe], ["Szklarnia: uchyl szybę na patyczkach"])
        self.assertEqual(self.przebieg(self.stan("uchyl", temp=18.6), self.chwila(13), nr="4-1"), [],
                         "jedna wysyłka na zmianę")
        nowe = self.przebieg(self.stan("otworz", temp=27.0), self.chwila(15), nr="5-1")
        self.assertEqual([w["tytul"] for w in nowe], ["Szklarnia: otwórz szybę na podpórce"])

    def test_koniec_epizodu_dopiero_z_zapasem(self):
        self.przebieg(self.stan("sucho", wilg=38.0), self.chwila(10))
        # uwaga zgasła (41%), ale to jeszcze nie koniec — 41 < 40 + 5
        self.przebieg(self.stan(wilg=41.0), self.chwila(11), nr="2-1")
        self.assertEqual(self.przebieg(self.stan("sucho", wilg=39.0), self.chwila(14), nr="3-1"), [])
        # podlanie: 60% kończy epizod, następne przesuszenie to nowe powiadomienie
        self.przebieg(self.stan(wilg=60.0), self.chwila(15), nr="4-1")
        self.assertNotIn("sucho", self.plik["stan_regul"])
        self.assertEqual(len(self.przebieg(self.stan("sucho", wilg=38.0), self.chwila(19), nr="5-1")), 1)

    def test_najwyzej_dwa_na_dobe(self):
        n = 0
        for i, godz in enumerate((9, 11, 13, 15, 17)):
            n += len(self.przebieg(self.stan("goraco", temp=31.0), self.chwila(godz), nr=f"{i}a"))
            self.przebieg(self.stan(temp=25.0), self.chwila(godz, 49), nr=f"{i}b")
        self.assertEqual(n, 2)

    def test_wspolna_noc_czeka_do_rana(self):
        """Domyślna cisza 21–8 na obu telefonach: zimna noc wychodzi rano, jeśli trwa — a jeśli
        minęła, nie wychodzi wcale."""
        self.assertEqual(self.przebieg(self.stan("zimno", temp=15.0), self.chwila(3)), [])
        rano = self.przebieg(self.stan("zimno", temp=15.5), self.chwila(8), nr="2-1")
        self.assertEqual([w["rodzaj"] for w in rano], ["zimno"])
        self.plik = None
        self.przebieg(self.stan("zimno", temp=15.0), self.chwila(3))
        self.assertEqual(self.przebieg(self.stan(temp=18.0), self.chwila(8), nr="2-1"), [])

    def test_telefon_w_ciszy_dostaje_rano_jesli_trwa(self):
        ust = {"android": {**self.T.DOMYSLNE, "od": 21, "do": 8}, "iphone": {**self.T.DOMYSLNE, "cisza": False}}
        nowe = self.przebieg(self.stan("sucho", wilg=37.0), self.chwila(23, dzien=1), ustawienia=ust)
        self.assertEqual(nowe[0]["telefony"], ["iphone"])
        self.assertEqual(self.plik["telefony"]["android"]["odlozone"][0]["obiekt"], "sucho")
        rano = self.przebieg(self.stan("sucho", wilg=38.0), self.chwila(8), ustawienia=ust, nr="2-1")
        self.assertEqual([(w["telefony"], w.get("odlozone")) for w in rano], [(["android"], True)])
        self.assertEqual(self.plik["telefony"]["android"]["odlozone"], [])
        # ten sam scenariusz, ale rano już wilgotno — nic nie wychodzi
        self.plik = None
        self.przebieg(self.stan("sucho", wilg=37.0), self.chwila(23, dzien=1), ustawienia=ust)
        self.assertEqual(self.przebieg(self.stan(wilg=55.0), self.chwila(8), ustawienia=ust, nr="2-1"), [])

    def test_przelacznik_szklarnia(self):
        ust = {"android": {**self.T.DOMYSLNE, "szklarnia": False}, "iphone": dict(self.T.DOMYSLNE)}
        nowe = self.przebieg(self.stan("goraco", temp=31.0), self.chwila(12), ustawienia=ust)
        self.assertEqual(nowe[0]["telefony"], ["iphone"])

    def test_na_sucho(self):
        nowe = self.przebieg(self.stan("zimno", temp=15.0), self.chwila(12), tryb="na-sucho")
        self.assertIs(nowe[0]["na_sucho"], True)
        self.assertEqual(self.plik["tryb"], "na-sucho")
        self.assertTrue(self.plik["stan_regul"]["zimno"]["na_sucho"])
        # po włączeniu trwający epizod idzie naprawdę
        self.assertEqual(len(self.przebieg(self.stan("zimno", temp=15.0), self.chwila(13), nr="2-1")), 1)

    def test_czujnik_milczy_epizody_stoja(self):
        self.przebieg(self.stan("zimno", temp=15.0), self.chwila(10))
        cisza = self.stan("czujnik")
        self.przebieg(cisza, self.chwila(14), nr="2-1")
        self.assertIn("zimno", self.plik["stan_regul"])
        self.assertEqual(self.przebieg(self.stan("zimno", temp=15.0), self.chwila(15), nr="3-1"), [])

    def test_paruje_i_bateria_nie_ida_na_telefon(self):
        self.assertEqual(self.przebieg(self.stan("paruje", "bateria"), self.chwila(12)), [])

    def test_bez_zmian_ten_sam_plik(self):
        self.przebieg(self.stan("zimno", temp=15.0), self.chwila(10))
        przed = json.dumps(self.plik, sort_keys=True)
        self.przebieg(self.stan("zimno", temp=15.0), self.chwila(11), nr="2-1")
        self.assertEqual(json.dumps(self.plik, sort_keys=True), przed)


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

    def test_etap_ze_zmiennej_i_plik_powiadomien(self):
        """Zmienna SZKLARNIA (przełącznik „Wzeszło”) zmienia etap i progi w stan.json, a tor
        zapisuje data/szklarnia/powiadomienia.json (bez POWIADOMIENIA — na sucho)."""
        self.napisz()
        with mock.patch.dict(os.environ, {"SZKLARNIA": '{"wzeszlo": "2026-12-05"}'}):
            self.przebieg_z(self.atrapa(), "salon")
        s = self.stan()["szklarnia"]
        self.assertEqual((s["etap"], s["wzeszlo"]), ("siewki", "2026-12-05"))
        self.assertEqual(s["progi"], {"zimno": 16.0, "goraco": 30.0, "sucho": 35.0, "wilgotno": 90.0})
        self.assertEqual(len(s["szereg"]["temp"]), 7 * 24 + 1, "wykres 7 dni")
        plan = json.loads((self.KATALOG / "powiadomienia.json").read_text(encoding="utf-8"))
        self.assertEqual(plan["tryb"], "na-sucho")
        self.assertEqual(plan["historia"], [], "21,5 °C i 45% to nic do wysłania")


if __name__ == "__main__":
    unittest.main()
