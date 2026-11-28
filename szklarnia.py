#!/usr/bin/env python3
"""Mini szklarnia na parapecie — stan dla osobnego toru w kolektorze.

Szklarnia to nie pokój i nie doniczka. Czujnik powietrza w zamkniętej szklarni pokazuje
90–100% wilgotności przy kiełkowaniu i to jest dobrze, więc reguły pokoi (przewietrz,
granica wilgotności, średnia mieszkania) dawałyby same fałszywe alarmy. Dlatego czujnik
nie jest w TUYA_DEVICE_IDS ani w rosliny.json, tylko w szklarnia.json, a kolektor zbiera
go osobnym torem (fetch.zbierz_szklarnie) do data/szklarnia/.

Tu są tylko obliczenia: konfiguracja, przerzedzenie i stan dla strony. Pobieranie,
kursory i zapis plików robi fetch.py.

Uwagi na karcie (każda z własnym rodzajem, żeby strona mogła dobrać ikonę):
  zimno     — od godziny poniżej ZA_ZIMNO_C: bazylia i pomidor stają, kiełkowanie zwalnia;
  goraco    — od godziny powyżej ZA_GORACO_C: zamknięta szyba, lampa i kaloryfer pod parapetem
              (kaloryfera nie zakręcamy — patrz KONTEKST, wilgoć w kuchni), więc rada to uchylić szybę;
  wilgotno  — od 6 godzin co najmniej WILGOTNO_PROC: szyby parują; rada na po wschodach;
  bateria   — najwyżej BATERIA_SLABA_PROC;
  czujnik   — brak odczytu od CISZA_EKRANU_MS (jak „Czujnik milczy” na ekranie, D5).
Do watchdoga (`do_zgloszenia`) idą tylko cisza od CISZA_ZGLOSZENIA_MS i słaba bateria —
temperatura to rada na karcie, nie awaria.
"""

from __future__ import annotations

import json
import re

import rosliny
from rosliny import GODZ, iso, punkty, szereg_godzinowy

RODZAJE = ("temp", "wilg", "bateria")
LICZBOWE = ("temp", "wilg")

ZA_ZIMNO_C = 15.0
ZA_GORACO_C = 32.0
WILGOTNO_PROC = 95.0
BATERIA_SLABA_PROC = 20.0
TRWA_TEMP_MS = GODZ
TRWA_WILG_MS = 6 * GODZ
CISZA_EKRANU_MS = 3 * GODZ
CISZA_ZGLOSZENIA_MS = 6 * GODZ
GODZIN_SZEREGU = 72
# Martwa strefa przerzedzania: czujnik szklarni wysyła 16 wpisów na godzinę (28.11),
# a różnice 0,1 °C i 0,1% nic nie wnoszą do karty ani wykresu.
MARTWA_STREFA = {"temp": 0.2, "wilg": 1.0}
GODZINA = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")


def wczytaj_konfiguracje(tekst: str) -> dict | None:
    """szklarnia.json → konfiguracja albo None, gdy szklarni nie ma (pusty obiekt).
    Każdy błąd to ValueError z polskim opisem — kolektor zapisze go w stanie szklarni
    i zbiera resztę dalej."""
    try:
        dane = json.loads(tekst)
    except ValueError as err:
        raise ValueError(f"szklarnia.json to nie jest poprawny JSON: {err}") from None
    if not isinstance(dane, dict):
        raise ValueError("szklarnia.json: plik ma być obiektem")
    s = dane.get("szklarnia")
    if s is None:
        return None
    if not isinstance(s, dict):
        raise ValueError("szklarnia.json: „szklarnia\" ma być obiektem")
    czujnik, nazwa = s.get("czujnik"), s.get("nazwa")
    if not isinstance(czujnik, str) or not czujnik or not isinstance(nazwa, str) or not nazwa:
        raise ValueError("szklarnia.json: brak „czujnik\" albo „nazwa\" (tekstem)")
    kody = s.get("kody")
    if not isinstance(kody, dict) or not kody.get("temp") or not kody.get("wilg"):
        raise ValueError("szklarnia.json: brak „kody\" z kodami temperatury i wilgotności")
    if not all(isinstance(v, str) and v for v in kody.values()):
        raise ValueError("szklarnia.json: kody chmury muszą być niepustym tekstem")
    obce = set(kody) - set(RODZAJE)
    if obce:
        raise ValueError(f"szklarnia.json: nieznane rodzaje kodów: {', '.join(sorted(obce))}")
    if len(set(kody.values())) != len(kody):
        raise ValueError("szklarnia.json: jeden kod chmury wpisany pod dwa rodzaje")
    od = s.get("od")
    if od is not None and rosliny._ms_ze_strefa(od) is None:
        raise ValueError("szklarnia.json: „od\" to nie data ISO z godziną i strefą "
                         "(np. 2026-11-28T20:00:00+01:00)")
    pokoj = s.get("pokoj")
    if pokoj is not None and not isinstance(pokoj, str):
        raise ValueError("szklarnia.json: „pokoj\" to identyfikator czujnika pokojowego tekstem")
    lampa = s.get("lampa")
    if lampa is not None:
        if (not isinstance(lampa, dict) or not all(isinstance(lampa.get(k), str) and GODZINA.match(lampa[k])
                                                   for k in ("od", "do")) or lampa["od"] == lampa["do"]):
            raise ValueError("szklarnia.json: „lampa\" to {\"od\": \"GG:MM\", \"do\": \"GG:MM\"} "
                             "z dwiema różnymi godzinami")
        lampa = {"od": lampa["od"], "do": lampa["do"]}
    return {"czujnik": czujnik, "nazwa": nazwa, "pokoj": pokoj, "od": od, "lampa": lampa,
            "kody": {k: str(v) for k, v in kody.items()}}


def martwa_strefa(konf: dict) -> dict[tuple[str, str], float]:
    return {(konf["czujnik"], konf["kody"][r]): s for r, s in MARTWA_STREFA.items() if r in konf["kody"]}


def _caly_czas(pkt: list[tuple[int, float]], od_ms: int, do_ms: int, warunek) -> bool:
    """Seria przez całe okno spełnia warunek: odczyt sprzed okna (wartość trzymana na
    początku) i każdy w oknie. Bez odczytu sprzed okna nie wiadomo, od kiedy trwa."""
    przed = [v for t, v in pkt if t <= od_ms]
    w_oknie = [v for t, v in pkt if od_ms < t <= do_ms]
    return bool(przed) and bool(w_oknie) and warunek(przed[-1]) and all(warunek(v) for v in w_oknie)


def _zakres(pkt: list[tuple[int, float]], od_ms: int, do_ms: int) -> list[float] | None:
    v = [x for t, x in pkt if od_ms <= t <= do_ms]
    return [round(min(v), 1), round(max(v), 1)] if v else None


def _liczba_pl(x: float) -> str:
    return f"{x:.1f}".replace(".", ",")


def stan_szklarni(konf: dict, wiersze: list[dict], teraz_ms: int) -> dict:
    """Stan dla strony i dla watchdoga z przerzedzonych wierszy CSV jednego czujnika."""
    dev, kody = konf["czujnik"], konf["kody"]
    pkt = {r: punkty(wiersze, dev, kody[r]) for r in LICZBOWE}
    pkt = {r: [(t, v) for t, v in p if t <= teraz_ms] for r, p in pkt.items()}
    bat = None
    if kody.get("bateria"):
        bp = [(t, v) for t, v in punkty(wiersze, dev, kody["bateria"]) if t <= teraz_ms]
        bat = bp[-1] if bp else None

    ostatnie = {r: {"v": round(p[-1][1], 1), "ts": iso(p[-1][0])} for r, p in pkt.items() if p}
    if bat:
        ostatnie["bateria"] = {"v": round(bat[1]), "ts": iso(bat[0])}
    czasy = [p[-1][0] for p in pkt.values() if p]
    ostatni_ms = max(czasy) if czasy else None

    uwagi, do_zgloszenia = [], []
    cisza = ostatni_ms is None or teraz_ms - ostatni_ms >= CISZA_EKRANU_MS
    if cisza:
        uwagi.append({"rodzaj": "czujnik", "pilne": False,
                      "tekst": "Brak odczytu od ponad 3 godzin. Sprawdź baterię i czy bramka ma zasięg."
                      if ostatni_ms is not None else "Czujnik jeszcze nic nie przysłał."})
        if ostatni_ms is not None and teraz_ms - ostatni_ms >= CISZA_ZGLOSZENIA_MS:
            do_zgloszenia.append(f"czujnik milczy od {iso(ostatni_ms)}")
    else:
        t = pkt["temp"]
        if _caly_czas(t, teraz_ms - TRWA_TEMP_MS, teraz_ms, lambda v: v < ZA_ZIMNO_C):
            uwagi.append({"rodzaj": "zimno", "pilne": True,
                          "tekst": f"Od godziny poniżej {ZA_ZIMNO_C:.0f} °C ({_liczba_pl(t[-1][1])} °C). "
                                   "Zamknij przednią szybę i sprawdź, czy okno nad nią nie jest uchylone."})
        elif _caly_czas(t, teraz_ms - TRWA_TEMP_MS, teraz_ms, lambda v: v > ZA_GORACO_C):
            uwagi.append({"rodzaj": "goraco", "pilne": True,
                          "tekst": f"Od godziny powyżej {ZA_GORACO_C:.0f} °C ({_liczba_pl(t[-1][1])} °C). "
                                   "Uchyl przednią szybę na podpórce."})
        if _caly_czas(pkt["wilg"], teraz_ms - TRWA_WILG_MS, teraz_ms, lambda v: v >= WILGOTNO_PROC):
            uwagi.append({"rodzaj": "wilgotno", "pilne": False,
                          "tekst": "Od 6 godzin szyby parują. Do wschodów tak ma być; "
                                   "gdy rośliny wzejdą, uchylaj przednią szybę."})
    if bat and bat[1] <= BATERIA_SLABA_PROC:
        uwagi.append({"rodzaj": "bateria", "pilne": False,
                      "tekst": f"Bateria czujnika {bat[1]:.0f}%. Wymień ją w ciągu kilku dni."})
        do_zgloszenia.append(f"słaba bateria czujnika ({bat[1]:.0f}%)")

    od_szeregu = teraz_ms - GODZIN_SZEREGU * GODZ
    od_szeregu -= od_szeregu % GODZ
    return {
        "nazwa": konf["nazwa"],
        "czujnik": dev,
        "pokoj": konf.get("pokoj"),
        "od": konf.get("od"),
        "lampa": konf.get("lampa"),
        "ostatnie": ostatnie,
        "doba": {r: _zakres(p, teraz_ms - 24 * GODZ, teraz_ms) for r, p in pkt.items()},
        "szereg": {"od": iso(od_szeregu), "krok_min": 60,
                   **{r: szereg_godzinowy(p, od_szeregu, teraz_ms) for r, p in pkt.items()}},
        "uwagi": uwagi,
        "do_zgloszenia": do_zgloszenia,
    }
