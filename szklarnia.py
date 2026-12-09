#!/usr/bin/env python3
"""Mini szklarnia na parapecie — stan dla osobnego toru w kolektorze.

Szklarnia to nie pokój i nie doniczka. Czujnik powietrza w zamkniętej szklarni pokazuje
90–100% wilgotności przy kiełkowaniu i to jest dobrze, więc reguły pokoi (przewietrz,
granica wilgotności, średnia mieszkania) dawałyby same fałszywe alarmy. Dlatego czujnik
nie jest w TUYA_DEVICE_IDS ani w rosliny.json, tylko w szklarnia.json, a kolektor zbiera
go osobnym torem (fetch.zbierz_szklarnie) do data/szklarnia/.

Tu są tylko obliczenia: konfiguracja, przerzedzenie, stan dla strony i plan powiadomień.
Pobieranie, kursory i zapis plików robi fetch.py.

Etap: „kielkowanie” do wschodów, „siewki” od dnia wpisanego w zmiennej repozytorium
SZKLARNIA ({"wzeszlo": "RRRR-MM-DD"}), którą zapisuje przełącznik „Wzeszło” na stronie
szklarni. Przed wschodami wysoka wilgotność jest dobra, po wschodach długie ≥ 90% sprzyja
zgniliźnie siewek — dlatego progi wilgotności zależą od etapu (właściciel, 30.11).
Osobno każda roślina (od 3.12): ta sama zmienna ma „wzeszly” ({"kwiatki": "RRRR-MM-DD", "melisa":
null}) z przełączników w „Co rośnie”; null to świadome „jeszcze nie”. Etap całej szklarni
(progi wilgotności) zostaje przy jednym przełączniku — właściciel przełącza go, gdy wzejdzie większość.

Uwagi na karcie (każda z własnym rodzajem, żeby strona mogła dobrać ikonę):
  zimno     — od godziny poniżej ZA_ZIMNO_C: bazylia i pomidor stają, kiełkowanie zwalnia;
  goraco    — od godziny powyżej ZA_GORACO_C: zamknięta szyba, lampa i kaloryfer pod parapetem
              (kaloryfera nie zakręcamy — patrz KONTEKST, wilgoć w kuchni), więc rada to uchylić szybę;
  sucho     — od 3 godzin poniżej SUCHO[etap]: wierzch ziemi przesycha (szklarnia jest nieszczelna,
              28–30.11 trzymała tylko 5–12 pkt ponad kuchnię);
  wilgotno  — po wschodach od 6 godzin co najmniej WILGOTNO_SIEWKI;
  paruje    — przed wschodami od 6 godzin co najmniej PARUJE_PROC: tak ma być, sama informacja;
  bateria   — najwyżej BATERIA_SLABA_PROC;
  czujnik   — brak odczytu od CISZA_EKRANU_MS (jak „Czujnik milczy” na ekranie, D5).
Przednia szyba (od 6.12, właściciel: „muszę mieć jasne info, czy ma być otwarte, zamknięte czy
uchylone na patyczkach” — otwarcie wychładza i suszy) — zalecenie `szyba`, jedna z trzech pozycji:
  zamknieta — punkt spoczynku, przed wschodami i po nich;
  szpara    — uchylona na patyczkach, 1–2 cm: gdy zamknięta robi się za ciepło / za wilgotno;
  otwarta   — na podpórce, szeroko: gdy szpara nie wystarcza.
Dlaczego po wschodach zamknięta (9.12, po danych z 6–9.12): szklarnia jest nieszczelna — zamknięta
ma wilgotność tylko 2–8 pkt wyższą niż kuchnia i w nocy jej temperaturę, więc wietrzy się sama
(19–22 °C, 50–80%). Szeroko otwarta 6.12 miała 23–24 °C i 37–40% — o 4 °C cieplej i o 11 pkt
suszej niż w kuchni — najpewniej wpada do niej ciepłe, suche powietrze znad kaloryfera. Do 9.12
punktem wyjścia po wschodach była szpara; właściciel trzymał zamkniętą i odczyty były dobre.
Czujnika szyby nie ma, ale czujnik widzi skutek: zalecenie przesuwa się o jedną pozycję w stronę
otwartej, gdy od godziny > SZYBA_CIEPLO_C albo od 2 godzin ≥ SZYBA_WILGOTNO, a w stronę zamkniętej,
gdy od godziny < SZYBA_ZIMNO_C albo od 2 godzin < SZYBA_SUCHO — albo gdy wartość wróci z zapasem
(SZYBA_POWROT). Między zmianami co najmniej SZYBA_MIN_MS, żeby szklarnia zdążyła zareagować na
poprzednią. Każda zmiana to uwaga przez SZYBA_KOMUNIKAT_MS i powiadomienie (zamknij / uchyl /
otworz); przy alarmie (za zimno, za gorąco, za sucho, za wilgotno) uwagi szyby nie ma — tekst
alarmu mówi, co zrobić z szybą.
Na telefon (zaplanuj_powiadomienia) idą tylko ALARMY — z tą samą treścią co na karcie (D1).
Do watchdoga (`do_zgloszenia`) idą tylko cisza od CISZA_ZGLOSZENIA_MS i słaba bateria.
"""

from __future__ import annotations

import json
import re
from datetime import date, datetime, timezone
from zoneinfo import ZoneInfo

import rosliny
import telefony
from rosliny import GODZ, iso, punkty, szereg_godzinowy

RODZAJE = ("temp", "wilg", "bateria")
LICZBOWE = ("temp", "wilg")

# Progi na kartę i na telefon — jedno miejsce (D1), strona czyta je ze stan.json („progi”).
ZA_ZIMNO_C = 16.0
ZA_GORACO_C = 30.0
SUCHO = {"kielkowanie": 40.0, "siewki": 35.0}
WILGOTNO_SIEWKI = 90.0
PARUJE_PROC = 95.0
BATERIA_SLABA_PROC = 20.0
TRWA_TEMP_MS = GODZ
TRWA_SUCHO_MS = 3 * GODZ
TRWA_WILG_MS = 6 * GODZ
CISZA_EKRANU_MS = 3 * GODZ
CISZA_ZGLOSZENIA_MS = 6 * GODZ
GODZIN_SZEREGU = 7 * 24
ETAPY = ("kielkowanie", "siewki")
SZYBA_POZYCJE = ("zamknieta", "szpara", "otwarta")       # od najbardziej zamkniętej
SZYBA_ZIMNO_C = 17.0          # od godziny poniżej — bliżej zamkniętej
SZYBA_SUCHO = 40.0            # od 2 godzin poniżej — bliżej zamkniętej
SZYBA_CIEPLO_C = 26.0         # od godziny powyżej — bardziej otwarta
SZYBA_WILGOTNO = 85.0         # od 2 godzin co najmniej — bardziej otwarta
SZYBA_POWROT = {"zimno": 18.0, "sucho": 50.0,          # po zamknięciu: powód wraca do zwykłego
                "cieplo": 24.0, "wilgotno": 75.0}      # o pozycję w stronę zamkniętej
SZYBA_MIN_MS = GODZ
SZYBA_KOMUNIKAT_MS = 3 * GODZ

# Powiadomienia: rodzaje uwag, które idą na telefon, i zapas, o jaki wartość musi wrócić,
# żeby epizod się skończył — bez niego wilgotność krążąca wokół 40% w nocy dawałaby
# alarm co kilka godzin. Podlanie (skok o 15–20 pkt) kończy „za sucho”, i dobrze.
ALARMY = ("zimno", "goraco", "sucho", "wilgotno", "zamknij", "uchyl", "otworz")
ZAPAS_KONCA = {"zimno": 1.0, "goraco": 1.0, "sucho": 5.0, "wilgotno": 5.0}
MAKS_NA_DOBE = 2                   # na rodzaj, na lokalną dobę, bez dostarczeń odłożonych
DNI_HISTORII = 60
DOBA = 24 * GODZ
TYTULY = {"zimno": "Szklarnia: za zimno", "goraco": "Szklarnia: za gorąco",
          "sucho": "Szklarnia: za sucho", "wilgotno": "Szklarnia: za wilgotno",
          "zamknij": "Szklarnia: zamknij szybę", "uchyl": "Szklarnia: uchyl szybę na patyczkach",
          "otworz": "Szklarnia: otwórz szybę na podpórce"}
# Martwa strefa przerzedzania: czujnik szklarni wysyła 16 wpisów na godzinę (28.11),
# a różnice 0,1 °C i 0,1% nic nie wnoszą do karty ani wykresu.
MARTWA_STREFA = {"temp": 0.2, "wilg": 1.0}
GODZINA = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")


# Co rośnie (szklarnia.json → „rosliny”, posadzone 28.11). Wschody w dniach od posadzenia, dzień
# posadzenia = dzień 1, dla 18–22 °C na parapecie (analiza 28–30.11: noc 18,7–19,3, dzień przy lampie
# 20,5–22,2 °C) — bazylia i pomidor kiełkują najszybciej w 22–25 °C, więc ich okno sięga dalej niż
# na torebce. Cebula i szalotka z nasion (właściciel 3.12): przy ok. 20 °C kiełkują po 7–14 dniach,
# siewka wychodzi zgiętym „kolankiem”, a szczypior nadaje się do ścinania po 6–8 tygodniach. Kwiatki jadalne bez
# gatunku (właściciel 30.11), więc okno najszersze. To kalendarz, nie pomiar — strona tak to podpisuje.
GATUNKI = {
    "bazylia": {"nazwa": "Bazylia", "wschody": [5, 14], "dalej": "liście do zrywania po 6–8 tygodniach"},
    "melisa": {"nazwa": "Melisa", "wschody": [10, 21], "dalej": "kiełkuje na świetle, nie przysypuj; liście po ok. 2 miesiącach"},
    "cebula": {"nazwa": "Cebula", "wschody": [7, 14],
               "dalej": "z nasion: wschodzi zgiętym „kolankiem”, cienka jak trawa; szczypior po 6–8 tygodniach"},
    "szalotka": {"nazwa": "Szalotka", "wschody": [7, 14],
                 "dalej": "z nasion: wschodzi zgiętym „kolankiem”, cienka jak trawa; szczypior po 6–8 tygodniach"},
    "kwiatki": {"nazwa": "Kwiatki jadalne", "wschody": [7, 21], "dalej": "liście urosną; kwitnienie przy tej lampie niepewne do wiosny"},
    "pomidor": {"nazwa": "Pomidor", "wschody": [5, 14], "dalej": "tu tylko rozsada — gdy dojdzie do lampy, przesadź na jasny parapet"},
}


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
    posadzone = s.get("rosliny", [])
    blad = (f"szklarnia.json: „rosliny” to lista bez powtórzeń, z gatunków: {', '.join(GATUNKI)} — "
            "nazwa albo {\"gatunek\", \"miejsce\": tekst, \"wzeszlo\": \"RRRR-MM-DD\"}")
    if not isinstance(posadzone, list):
        raise ValueError(blad)
    lista = []
    for r in posadzone:
        r = {"gatunek": r} if isinstance(r, str) else r
        if (not isinstance(r, dict) or r.get("gatunek") not in GATUNKI
                or not isinstance(r.get("miejsce", ""), str)
                or (r.get("wzeszlo") is not None and _data(r.get("wzeszlo")) is None)):
            raise ValueError(blad)
        lista.append({"gatunek": r["gatunek"], "miejsce": r.get("miejsce") or None, "wzeszlo": _data(r.get("wzeszlo"))})
    if len({r["gatunek"] for r in lista}) != len(lista):
        raise ValueError(blad)
    return {"czujnik": czujnik, "nazwa": nazwa, "pokoj": pokoj, "od": od, "lampa": lampa,
            "kody": {k: str(v) for k, v in kody.items()}, "rosliny": lista}


def martwa_strefa(konf: dict) -> dict[tuple[str, str], float]:
    return {(konf["czujnik"], konf["kody"][r]): s for r, s in MARTWA_STREFA.items() if r in konf["kody"]}


def _caly_czas(pkt: list[tuple[int, float]], od_ms: int, do_ms: int, warunek) -> bool:
    """Seria przez całe okno spełnia warunek: odczyt sprzed okna (wartość trzymana na
    początku) i każdy w oknie. Bez odczytu sprzed okna nie wiadomo, od kiedy trwa.

    Okno bez odczytu to wartość trzymana: czujnik wysyła tylko przy zmianie, a przerzedzenie
    (martwa strefa 0,2 °C) zostawia stałą temperaturę co 90 min — 28–30.11 godzinne okna bez
    odczytu były codziennie, więc stałe 15 °C nigdy nie dałoby „za zimno”. Nieświeżych danych
    pilnuje cisza (CISZA_EKRANU_MS), która wyłącza wszystkie reguły."""
    przed = [v for t, v in pkt if t <= od_ms]
    w_oknie = [v for t, v in pkt if od_ms < t <= do_ms]
    return bool(przed) and warunek(przed[-1]) and all(warunek(v) for v in w_oknie)


def _data(w) -> str | None:
    """RRRR-MM-DD → ta sama data, wszystko inne → None."""
    if not isinstance(w, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", w):
        return None
    try:
        return date.fromisoformat(w).isoformat()
    except ValueError:
        return None


def _zmienna(tekst) -> dict:
    if not isinstance(tekst, str) or not tekst.strip():
        return {}
    try:
        dane = json.loads(tekst)
    except (ValueError, RecursionError):
        return {}
    return dane if isinstance(dane, dict) else {}


def wzeszly_z_env(tekst) -> dict[str, str | None]:
    """„wzeszly” ze zmiennej SZKLARNIA → {gatunek: data albo None}. None to „jeszcze nie” przełączone
    w aplikacji — ma pierwszeństwo przed datą z szklarnia.json. Nieznane gatunki i złe daty odpadają;
    nie rzuca, jak wzeszlo_z_env."""
    w = _zmienna(tekst).get("wzeszly")
    if not isinstance(w, dict):
        return {}
    return {g: _data(d) for g, d in w.items() if g in GATUNKI and (d is None or _data(d) is not None)}


def wzeszlo_z_env(tekst) -> str | None:
    """Zmienna repozytorium SZKLARNIA → data wschodów (RRRR-MM-DD) albo None. Nie rzuca:
    zmienną zapisuje aplikacja, a może ją zepsuć ręczna edycja na GitHubie."""
    if not isinstance(tekst, str) or not tekst.strip():
        return None
    try:
        dane = json.loads(tekst)
    except (ValueError, RecursionError):
        return None
    w = dane.get("wzeszlo") if isinstance(dane, dict) else None
    if not isinstance(w, str):
        return None
    try:
        return date.fromisoformat(w).isoformat() if re.fullmatch(r"\d{4}-\d{2}-\d{2}", w) else None
    except ValueError:
        return None


def _zakres(pkt: list[tuple[int, float]], od_ms: int, do_ms: int) -> list[float] | None:
    v = [x for t, x in pkt if od_ms <= t <= do_ms]
    return [round(min(v), 1), round(max(v), 1)] if v else None


def _liczba_pl(x: float) -> str:
    return f"{x:.1f}".replace(".", ",")


def _szyba(etap: str, rosl: list[dict], t: list[tuple[int, float]], w: list[tuple[int, float]],
           teraz_ms: int, poprz: dict | None, z_odczytem: bool) -> dict:
    """Zalecenie dla przedniej szyby: {"stan", "kod"} — stan z SZYBA_POZYCJE, kod to powód
    (kielkowanie, siewki, zimno, sucho, cieplo, wilgotno, powrot). „od” i teksty dokleja stan_szklarni.
    Punkt spoczynku to zamknięta — także po wschodach (od 9.12, patrz SZYBA_POWROT)."""
    if etap != "siewki" and not any(r.get("wzeszlo") for r in rosl):
        return {"stan": "zamknieta", "kod": "kielkowanie"}
    if poprz is None or poprz.get("kod") == "kielkowanie":
        return {"stan": "zamknieta", "kod": "siewki"}
    stan, kod = poprz["stan"], poprz.get("kod") or "siewki"
    if not z_odczytem or not t or not w or teraz_ms - (_ms(poprz.get("od")) or 0) < SZYBA_MIN_MS:
        return {"stan": stan, "kod": kod}
    i = SZYBA_POZYCJE.index(stan)
    zimno = _caly_czas(t, teraz_ms - GODZ, teraz_ms, lambda v: v < SZYBA_ZIMNO_C)
    sucho = _caly_czas(w, teraz_ms - 2 * GODZ, teraz_ms, lambda v: v < SZYBA_SUCHO)
    cieplo = _caly_czas(t, teraz_ms - GODZ, teraz_ms, lambda v: v > SZYBA_CIEPLO_C)
    wilg = _caly_czas(w, teraz_ms - 2 * GODZ, teraz_ms, lambda v: v >= SZYBA_WILGOTNO)
    if (zimno or sucho) and i > 0:
        return {"stan": SZYBA_POZYCJE[i - 1], "kod": "zimno" if zimno else "sucho"}
    if (cieplo or wilg) and not (zimno or sucho) and i < 2:
        return {"stan": SZYBA_POZYCJE[i + 1], "kod": "cieplo" if cieplo else "wilgotno"}
    tv, wv = t[-1][1], w[-1][1]
    if stan == "zamknieta":
        # po „za zimno / za sucho” zostaje zamknięta; z zapasem tylko powód wraca do zwykłego
        if kod in ("zimno", "sucho") and tv >= SZYBA_POWROT["zimno"] and wv >= SZYBA_POWROT["sucho"]:
            return {"stan": "zamknieta", "kod": "siewki"}
        return {"stan": stan, "kod": kod}
    if tv <= SZYBA_POWROT["cieplo"] and wv <= SZYBA_POWROT["wilgotno"]:
        return ({"stan": "szpara", "kod": "powrot"} if stan == "otwarta"
                else {"stan": "zamknieta", "kod": "siewki"})
    return {"stan": stan, "kod": kod}


def _szyba_teksty(szyba: dict, poprz: dict | None, tv: float | None, wv: float | None) -> tuple[str, str | None]:
    """(tekst na stronę, tekst uwagi przy zmianie albo None)."""
    stan, kod = szyba["stan"], szyba["kod"]
    t = f"{_liczba_pl(tv)} °C" if tv is not None else "—"
    w = f"{wv:.0f}%" if wv is not None else "—"
    przyczyna = {"zimno": f"{t}, od godziny poniżej {SZYBA_ZIMNO_C:.0f} °C",
                 "sucho": f"wilgotność {w}, od 2 godzin poniżej {SZYBA_SUCHO:.0f}%",
                 "cieplo": f"{t}, od godziny powyżej {SZYBA_CIEPLO_C:.0f} °C",
                 "wilgotno": f"wilgotność {w}, od 2 godzin co najmniej {SZYBA_WILGOTNO:.0f}%"}.get(kod)
    zamknij_przy = f"{SZYBA_POWROT['cieplo']:.0f} °C i {SZYBA_POWROT['wilgotno']:.0f}%"
    if stan == "zamknieta" and kod == "kielkowanie":
        strona = "Zamknięta — do wschodów trzyma ciepło i wilgoć."
    elif stan == "zamknieta" and przyczyna:
        strona = f"Zamknięta — {przyczyna}."
    elif stan == "zamknieta":
        strona = ("Zamknięta — szklarnia jest nieszczelna, więc i tak się wietrzy, a otwarta wpuszcza ciepłe, "
                  f"suche powietrze znad kaloryfera. Uchylić trzeba dopiero przy zaduchu (od {SZYBA_WILGOTNO:.0f}%) "
                  f"albo upale (od {SZYBA_CIEPLO_C:.0f} °C).")
    elif stan == "otwarta":
        strona = (f"Otwarta na podpórce — {przyczyna}. Na patyczki wróci, gdy spadnie do {zamknij_przy}; dam znać.")
    elif kod in ("cieplo", "wilgotno"):
        strona = (f"Uchylona na patyczkach, szpara 1–2 cm — {przyczyna}. "
                  f"Zamkniesz, gdy spadnie do {zamknij_przy}; dam znać.")
    elif przyczyna:
        strona = f"Uchylona na patyczkach, szpara 1–2 cm — {przyczyna}, więc szeroko otwarta byłaby za bardzo."
    else:
        strona = ("Uchylona na patyczkach, szpara 1–2 cm — po szeroko otwartej. "
                  "Za godzinę sprawdzę, czy można już zamknąć; dam znać.")
    if poprz is None or poprz["stan"] == stan:
        return strona, None
    duza = f"{przyczyna[0].upper()}{przyczyna[1:]}" if przyczyna else None
    if stan == "zamknieta":
        uwaga = f"{duza}. Zamknij przednią szybę." if duza else f"Znowu {t} i {w}. Zamknij przednią szybę."
    elif stan == "otwarta":
        uwaga = f"{duza}. Otwórz przednią szybę na podpórce — dam znać, gdy wystarczy szpara."
    elif poprz["stan"] == "zamknieta":
        uwaga = f"{duza}. Uchyl przednią szybę na patyczkach — szpara 1–2 cm. Dam znać, kiedy zamknąć."
    elif duza:
        uwaga = f"{duza}. Opuść przednią szybę na patyczki — szpara 1–2 cm."
    else:
        uwaga = f"{t} i {w} — wystarczy szpara. Opuść przednią szybę na patyczki — szpara 1–2 cm."
    return strona, uwaga


def stan_szklarni(konf: dict, wiersze: list[dict], teraz_ms: int, wzeszlo: str | None = None,
                  wzeszly: dict[str, str | None] | None = None, poprzednia_szyba: dict | None = None) -> dict:
    """Stan dla strony, dla watchdoga i dla planu powiadomień z przerzedzonych wierszy CSV
    jednego czujnika. `wzeszlo` — data wschodów ze zmiennej SZKLARNIA (None: kiełkowanie)."""
    dev, kody = konf["czujnik"], konf["kody"]
    etap = "siewki" if wzeszlo else "kielkowanie"
    sucho = SUCHO[etap]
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

    rosl = [{"gatunek": r["gatunek"], **GATUNKI[r["gatunek"]], "miejsce": r.get("miejsce"),
             "wzeszlo": (wzeszly or {}).get(r["gatunek"], r.get("wzeszlo"))}
            for r in konf.get("rosliny", [])]
    # Rady (nie progi): po wschodach także wtedy, gdy wzeszły rośliny zaznaczone w „Co rośnie”, a „Wzeszło”
    # całej szklarni jeszcze nie przełączone — folia na siewki to zła rada.
    po_wschodach = etap == "siewki" or any(r["wzeszlo"] for r in rosl)
    uwagi, do_zgloszenia = [], []
    cisza = ostatni_ms is None or teraz_ms - ostatni_ms >= CISZA_EKRANU_MS
    if cisza:
        uwagi.append({"rodzaj": "czujnik", "pilne": False,
                      "tekst": "Brak odczytu od ponad 3 godzin. Sprawdź baterię i czy bramka ma zasięg."
                      if ostatni_ms is not None else "Czujnik jeszcze nic nie przysłał."})
        if ostatni_ms is not None and teraz_ms - ostatni_ms >= CISZA_ZGLOSZENIA_MS:
            do_zgloszenia.append(f"czujnik milczy od {iso(ostatni_ms)}")
    else:
        t, w = pkt["temp"], pkt["wilg"]
        if _caly_czas(t, teraz_ms - TRWA_TEMP_MS, teraz_ms, lambda v: v < ZA_ZIMNO_C):
            uwagi.append({"rodzaj": "zimno", "pilne": True,
                          "tekst": f"{_liczba_pl(t[-1][1])} °C, od ponad godziny poniżej {ZA_ZIMNO_C:.0f} °C. "
                                   "Zamknij przednią szybę i sprawdź, czy okno nad szklarnią nie jest uchylone."})
        elif _caly_czas(t, teraz_ms - TRWA_TEMP_MS, teraz_ms, lambda v: v > ZA_GORACO_C):
            uwagi.append({"rodzaj": "goraco", "pilne": True,
                          "tekst": f"{_liczba_pl(t[-1][1])} °C, od ponad godziny powyżej {ZA_GORACO_C:.0f} °C. "
                                   "Otwórz przednią szybę na podpórce."})
        if _caly_czas(w, teraz_ms - TRWA_SUCHO_MS, teraz_ms, lambda v: v < sucho):
            rada = ("Zamknij przednią szybę i spryskaj ziemię wokół siewek, nie liście." if po_wschodach
                    else "Spryskaj wierzch ziemi; do wschodów przykryj doniczki folią.")
            uwagi.append({"rodzaj": "sucho", "pilne": True,
                          "tekst": f"Wilgotność {w[-1][1]:.0f}%, od 3 godzin poniżej {sucho:.0f}%. {rada}"})
        elif etap == "siewki" and _caly_czas(w, teraz_ms - TRWA_WILG_MS, teraz_ms,
                                             lambda v: v >= WILGOTNO_SIEWKI):
            uwagi.append({"rodzaj": "wilgotno", "pilne": True,
                          "tekst": f"Wilgotność {w[-1][1]:.0f}%, od 6 godzin co najmniej {WILGOTNO_SIEWKI:.0f}%. "
                                   "Otwórz przednią szybę na podpórce — siewki w zaduchu gniją."})
        elif not po_wschodach and _caly_czas(w, teraz_ms - TRWA_WILG_MS, teraz_ms,
                                                   lambda v: v >= PARUJE_PROC):
            uwagi.append({"rodzaj": "paruje", "pilne": False,
                          "tekst": "Od 6 godzin szyby parują. Do wschodów tak ma być; "
                                   "gdy rośliny wzejdą, aplikacja powie, jak uchylić szybę."})
    poprz = (poprzednia_szyba if isinstance(poprzednia_szyba, dict) and poprzednia_szyba.get("stan") in SZYBA_POZYCJE
             else None)        # dawne stany (uchylona, wietrz sprzed 6.12) — jak brak poprzedniego
    if poprz and (poprz["stan"], poprz.get("kod")) == ("szpara", "siewki"):
        poprz = None           # 6–9.12 punkt wyjścia po wschodach; szyba i tak stała zamknięta — bez powiadomienia
    szyba = _szyba(etap, rosl, pkt["temp"], pkt["wilg"], teraz_ms, poprz, not cisza)
    zmiana = poprz is None or poprz["stan"] != szyba["stan"] or poprz.get("kod") != szyba["kod"]
    od = None if zmiana else _ms(poprz.get("od"))
    szyba["od"] = iso(od if od is not None else teraz_ms)
    tv = pkt["temp"][-1][1] if pkt["temp"] else None
    wv = pkt["wilg"][-1][1] if pkt["wilg"] else None
    # Przy zmianie pozycji tekst uwagi liczy się z odczytów z chwili zmiany i trwa SZYBA_KOMUNIKAT_MS
    # (planer wyśle go raz); potem zostaje w stanie, żeby karta nie zmieniała treści co godzinę.
    szyba["tekst"], komunikat = _szyba_teksty(szyba, poprz if zmiana else None, tv, wv)
    if not zmiana and isinstance(poprz.get("komunikat"), str):
        komunikat = poprz["komunikat"]
    if komunikat and teraz_ms - _ms(szyba["od"]) < SZYBA_KOMUNIKAT_MS:
        szyba["komunikat"] = komunikat
        if not cisza and not ({u["rodzaj"] for u in uwagi} & {"zimno", "goraco", "sucho", "wilgotno"}):
            rodzaj = {"zamknieta": "zamknij", "szpara": "uchyl", "otwarta": "otworz"}[szyba["stan"]]
            uwagi.append({"rodzaj": rodzaj, "pilne": True, "tekst": komunikat})
    if bat and bat[1] <= BATERIA_SLABA_PROC:
        uwagi.append({"rodzaj": "bateria", "pilne": False,
                      "tekst": f"Bateria czujnika {bat[1]:.0f}%. Wymień ją w ciągu kilku dni."})
        do_zgloszenia.append(f"słaba bateria czujnika ({bat[1]:.0f}%)")

    od_szeregu = teraz_ms - GODZIN_SZEREGU * GODZ
    od_szeregu -= od_szeregu % GODZ
    progi = {"zimno": ZA_ZIMNO_C, "goraco": ZA_GORACO_C, "sucho": sucho}
    if etap == "siewki":
        progi["wilgotno"] = WILGOTNO_SIEWKI
    return {
        "nazwa": konf["nazwa"],
        "czujnik": dev,
        "pokoj": konf.get("pokoj"),
        "od": konf.get("od"),
        "lampa": konf.get("lampa"),
        # wschody każdej rośliny: przełącznik z aplikacji (zmienna SZKLARNIA) przed datą z szklarnia.json
        "rosliny": rosl,
        "szyba": szyba,
        "etap": etap,
        "wzeszlo": wzeszlo,
        "progi": progi,
        "ostatnie": ostatnie,
        "doba": {r: _zakres(p, teraz_ms - 24 * GODZ, teraz_ms) for r, p in pkt.items()},
        "szereg": {"od": iso(od_szeregu), "krok_min": 60,
                   **{r: szereg_godzinowy(p, od_szeregu, teraz_ms) for r, p in pkt.items()}},
        "uwagi": uwagi,
        "do_zgloszenia": do_zgloszenia,
    }


# ---------------------------------------------------------------- powiadomienia

def _ms(tekst) -> int | None:
    return rosliny._ms(tekst) if isinstance(tekst, str) else None


def _epizod(wartosc) -> dict | None:
    if not isinstance(wartosc, dict) or not isinstance(wartosc.get("od"), str):
        return None
    return {k: (wartosc.get(k) if isinstance(wartosc.get(k), str) else None)
            for k in ("od", "wyslano", "na_sucho")}


def _ustawienia(ustawienia) -> dict:
    """Jak dom._ustawienia: None, brak telefonu albo zła wartość pola to telefony.DOMYSLNE."""
    zrodlo = ustawienia if isinstance(ustawienia, dict) else {}
    wynik = {}
    for t in telefony.TELEFONY:
        u = zrodlo.get(t)
        try:
            wynik[t] = telefony.ustawienia_telefonu(json.dumps(u)) if isinstance(u, dict) else dict(telefony.DOMYSLNE)
        except (TypeError, ValueError):
            wynik[t] = dict(telefony.DOMYSLNE)
    return wynik


def _wrocilo(rodzaj: str, stan: dict) -> bool:
    """Czy ostatni odczyt wrócił za próg z zapasem ZAPAS_KONCA — dopiero to kończy epizod.
    Bez progu (np. „wilgotno” po cofnięciu etapu) — tak, bo reguły już nie ma; bez odczytu — nie."""
    progi = stan.get("progi") if isinstance(stan.get("progi"), dict) else {}
    prog = progi.get(rodzaj)
    if not isinstance(prog, (int, float)):
        return True
    ostatnie = stan.get("ostatnie") if isinstance(stan.get("ostatnie"), dict) else {}
    pole = ostatnie.get("temp" if rodzaj in ("zimno", "goraco") else "wilg")
    v = pole.get("v") if isinstance(pole, dict) else None
    if not isinstance(v, (int, float)):
        return False
    if rodzaj in ("zimno", "sucho"):
        return v >= prog + ZAPAS_KONCA[rodzaj]
    return v <= prog - ZAPAS_KONCA[rodzaj]


def zaplanuj_powiadomienia(stan: dict | None, poprzednie: dict | None, teraz_ms: int, strefa: ZoneInfo,
                           tryb: str, przebieg: str, ustawienia: dict | None = None) -> dict:
    """Zwraca NOWĄ zawartość data/szklarnia/powiadomienia.json — wzorem dom.zaplanuj_powiadomienia.

    `stan` — wynik stan_szklarni() z tego przebiegu (None: szklarni nie ma albo stan się nie
    policzył — wtedy epizody stoją bez zmian), reszta jak w dom.py. Bez zmian w stanie
    wynik jest ten sam, więc plik nie zmienia się co przebieg.

    - Epizod rodzaju z ALARMY zaczyna się, gdy uwaga pojawi się na karcie, a kończy, gdy
      jej nie ma i ostatni odczyt wrócił za próg z zapasem (_wrocilo). Czujnik milczy — epizody
      stoją.
    - Jedna wysyłka na epizod, najwyżej MAKS_NA_DOBE na rodzaj na lokalną dobę, treść = tekst
      uwagi z karty (D1). Przełącznik „szklarnia” w ustawieniach telefonu.
    - Wspólna noc wszystkich telefonów: nic nie wychodzi, epizod czeka i idzie rano, jeśli
      trwa. Telefon w ciszy (drugi nie): pozycja w kolejce, rano sprawdzona na świeżym stanie.
    - Na sucho: te same decyzje, wpisy `na_sucho: true`, w stanie znacznik `na_sucho`.
    """
    na_sucho = tryb != "wlaczone"
    tryb = "na-sucho" if na_sucho else "wlaczone"
    poprz = poprzednie if isinstance(poprzednie, dict) else {}
    ust = _ustawienia(ustawienia)
    lokalnie = datetime.fromtimestamp(teraz_ms / 1000, strefa)
    dzis = lokalnie.date()
    noc = telefony.noc_wszystkich(ust, lokalnie)
    teraz_iso = iso(teraz_ms)
    znacznik = "na_sucho" if na_sucho else "wyslano"

    historia = []
    for w in poprz.get("historia") if isinstance(poprz.get("historia"), list) else []:
        ts = _ms(w.get("ts")) if isinstance(w, dict) else None
        if ts is not None and teraz_ms - ts <= DNI_HISTORII * DOBA:
            historia.append(w)

    if na_sucho:
        wlaczone_od = None
    elif poprz.get("tryb") == "wlaczone" and isinstance(poprz.get("wlaczone_od"), str):
        wlaczone_od = poprz["wlaczone_od"]
    else:
        wlaczone_od = teraz_iso

    def wyslane(ep: dict | None) -> bool:
        # na sucho liczą się oba znaczniki, po włączeniu tylko prawdziwe wysyłki
        return bool(ep and (ep.get("wyslano") or (na_sucho and ep.get("na_sucho"))))

    def dzis_wyslane(rodzaj: str) -> int:
        n = 0
        for w in historia:
            if (w.get("regula") == "szklarnia" and w.get("rodzaj") == rodzaj and not w.get("odlozone")
                    and (na_sucho or w.get("na_sucho") is False)
                    and datetime.fromtimestamp(_ms(w["ts"]) / 1000, strefa).date() == dzis):
                n += 1
        return n

    stare = poprz.get("stan_regul") if isinstance(poprz.get("stan_regul"), dict) else {}
    stan_regul = {r: e for r in ALARMY if (e := _epizod(stare.get(r)))}
    uwagi: dict[str, str] = {}
    if isinstance(stan, dict):
        for u in stan.get("uwagi") if isinstance(stan.get("uwagi"), list) else []:
            if isinstance(u, dict) and isinstance(u.get("rodzaj"), str) and isinstance(u.get("tekst"), str):
                uwagi.setdefault(u["rodzaj"], u["tekst"])
    swiezy = isinstance(stan, dict) and "czujnik" not in uwagi

    do_wyslania = []
    if swiezy:
        for r in ALARMY:
            ep = stan_regul.get(r)
            if r in uwagi:
                ep = ep or {"od": teraz_iso, "wyslano": None, "na_sucho": None}
                if not wyslane(ep) and not noc and dzis_wyslane(r) < MAKS_NA_DOBE:
                    do_wyslania.append(r)
                stan_regul[r] = ep
            elif ep and _wrocilo(r, stan):
                del stan_regul[r]

    tel = telefony.stan_telefonow(poprz.get("telefony"))
    for t in telefony.TELEFONY:
        tel[t]["odlozone"] = telefony.przytnij_odlozone(tel[t]["odlozone"], teraz_ms, _ms)

    zajete = {w.get("id") for w in historia if isinstance(w.get("id"), str)}

    def wpis(rodzaj: str, komu: list[str], odlozone: bool = False) -> dict:
        baza = (datetime.fromtimestamp(teraz_ms / 1000, timezone.utc).strftime("%Y%m%dT%H%M%SZ")
                + "-szklarnia-" + rodzaj)
        ident, n = baza, 1
        while ident in zajete:           # „Re-run” w tej samej sekundzie
            n += 1
            ident = f"{baza}-{n}"
        zajete.add(ident)
        w = {"id": ident, "ts": teraz_iso, "przebieg": str(przebieg), "regula": "szklarnia", "rodzaj": rodzaj,
             "tytul": TYTULY[rodzaj], "tresc": uwagi[rodzaj], "tag": "szklarnia-" + rodzaj,
             "url": "#szklarnia", "na_sucho": na_sucho, "telefony": komu}
        if odlozone:
            w["odlozone"] = True
        return w

    swieze, komu_swieze = [], {}
    for r in do_wyslania:
        komu, odloz = telefony.adresaci("szklarnia", ust, lokalnie)
        swieze.append(wpis(r, komu))
        komu_swieze[r] = komu
        stan_regul[r][znacznik] = teraz_iso
        telefony.odloz(tel, odloz, {"regula": "szklarnia", "obiekt": r, "ts": teraz_iso})

    # Odłożone: pierwszy przebieg po końcu ciszy telefonu, tylko to, co dalej jest na karcie.
    # Kolejka czyści się w tym samym wyniku („co najwyżej raz”, jak w dom.py). Bez świeżego
    # stanu (czujnik milczy) kolejka czeka — jej pozycje i tak wygasają po dobie.
    dostarczone: list[dict] = []
    for t in telefony.TELEFONY:
        u = ust[t]
        if not swiezy or telefony.w_ciszy(u, lokalnie) or not tel[t]["odlozone"]:
            continue
        for poz in tel[t]["odlozone"]:
            r = poz.get("obiekt")
            if (poz.get("regula") != "szklarnia" or r not in ALARMY or r not in uwagi or not u.get("szklarnia")
                    or t in komu_swieze.get(r, [])):
                continue
            para = next((d for d in dostarczone if d["rodzaj"] == r), None)
            if para is None:
                dostarczone.append(wpis(r, [t], odlozone=True))
            elif t not in para["telefony"]:
                para["telefony"].append(t)
        tel[t]["odlozone"] = []

    return {"tryb": tryb, "wlaczone_od": wlaczone_od, "historia": historia + dostarczone + swieze,
            "stan_regul": stan_regul, "telefony": tel}
