# Lampa IKEA VARMBLIXT 30 cm: gniazdko Zigbee + czujnik obecności

Stan na 13.12.2026. Dane spisane w Chrome z Allegro i z pl.aliexpress.com, bez logowania.
Ceny na AliExpress to często promocje czasowe („Choice”, licznik), więc mogą się zmienić w ciągu kilku dni.

**Założenia:** lampa (zasilacz z wtyczką, 1,5 W, mechaniczny włącznik) zostaje włączona na stałe
przełącznikiem. Prądem steruje gniazdko Zigbee, a gniazdko włącza się na sygnał czujnika obecności.
Automatyzację robisz w Smart Life, przez istniejącą bramkę Tuya Zigbee.

## Ważne: typ wtyczki

- Prawie wszystkie tanie gniazdka „EU” mają **wtyczkę E/F** (unischuko), która pasuje do polskiego
  gniazdka w ścianie, ale ich **gniazdo wyjściowe to typ F (Schuko, bez bolca)**. Wtyczka lampy wejdzie,
  jeśli jest płaska dwubolcowa (Euro) albo E/F. Sprawdź, jaką wtyczkę ma zasilacz VARMBLIXT.
- Gniazdo **z bolcem (typ E)** mają wersje **„FR”** (Francja używa tego samego typu E co Polska).
  Na AliExpress w wariancie „Typ wtyczki: FR”.

## 1. Gniazdko Zigbee Tuya (nie Wi-Fi)

| # | Nazwa / model | Cena | Dostawa do PL (koszt, czas) | Sprzedawca i ocena | Tuya / Smart Life wg opisu | Gniazdo wyjściowe | Link |
|---|---|---|---|---|---|---|---|
| 1 | Inteligentna wtyczka 20A Tuya ZigBee 3.0 (wariant „Zigbee 16A 1PCS”), AliExpress | 32,49 zł | darmowa **od 40 zł**, poniżej nieznana; Choice, ok. 6 dni (77,5% ≤ 9 dni) | SIXWGH Global Smart Store; nowa oferta, 12 sprzedanych, brak opinii | tak (Tuya, Smart Life na zdjęciu) | F (EU) | https://pl.aliexpress.com/item/1005013735038337.html |
| 2 | Gniazdko ZP Zigbee 3.0 Tuya 20A, Allegro | 39,00 zł | +7,99 zł = **46,99 zł**; przed świętami (wt. 15.12) | max2020, 96,9% poleca (564 oceny); produkt 4,77 (146 ocen) | tak (Tuya, Smart Life), wymaga bramki Zigbee | F (Schuko) | https://allegro.pl/produkt/gniazdko-zp-zigbee-3-0-z-lacznoscia-wifi-i-pomiarem-energii-d70362be-7cdd-4070-8584-7734be9df01e (oferta „Najtaniej” w sekcji „Inne oferty produktu”) |
| 3 | Gosund EP2-Z 10A, Allegro | 39,69 zł | +10,49 zł = **50,18 zł**; czw. 17.12 | rowertour_com, 95,4% poleca; produkt 4,44 (9 ocen) | tak (Tuya Smart / Smart Life) | F | https://allegro.pl/produkt/inteligentne-gniazdko-zigbee-gosund-ep2-z-10a-bezprzewodowe-e3e991af-9973-4737-84ce-63044f825291 |
| 4 | Zigbee Smart Plug 16A EU (wariant „Zigbee 3.0 16A”), AliExpress | 41,89 zł | **darmowa**; Choice (czasu dostawy nie odczytałem) | Beston Smart Global Store; produkt 4,5 (61 ocen), 467 sprzedanych | tak (Tuya App) | F (EU) | https://pl.aliexpress.com/item/1005008919037337.html |
| 5 | **Francuska wtyczka Tuya Zigbee 16A** (Rodzaj „Zigbee 3.0 16A”, Typ wtyczki FR), AliExpress | **51,45 zł** | **darmowa**; Choice, ok. 6 dni (77,5% ≤ 9 dni), InPost/DHL | Beston Smart Global Store; produkt 4,2 (21 ocen), 335 sprzedanych | tak (Tuya, Smart Life) | **E (z bolcem)** | https://pl.aliexpress.com/item/1005009347541581.html |

Inne sprawdzone na Allegro (drożej, gniazdo F): „Białe Gniazdo Tuya Zigbee 16A” 47,99 zł (58,48 zł z dostawą,
wsparciezdrowia 99,6%, wtyczka E/F, gniazdo F); Sone Zigbee 16A 49,90 zł (57,69 zł z dostawą,
SmartBudynek_pl 99,9%, Schuko); NOUS A1Z 49,99 zł (60,48 zł z dostawą, 99,4%).

Odrzucone: przekaźniki podtynkowe i „mini switch” (to nie są gniazdka), gniazda ścienne w ramce,
modele tylko Wi-Fi lub Matter Wi-Fi.

## 2. Czujnik obecności Zigbee mmWave 24 GHz

| # | Nazwa / model | Cena | Dostawa do PL (koszt, czas) | Sprzedawca i ocena | Tuya / Smart Life wg opisu | Zasilanie | Link |
|---|---|---|---|---|---|---|---|
| 1 | Czujnik obecności Smart Life Zigbee, radar 24 GHz (wariant „ZigBee Wall 24G”), AliExpress | 53,19 zł | **darmowa** (powyżej 40 zł); Choice, ok. 4 dni (86,6% ≤ 8 dni) | Smart Green Energy Store; produkt 4,6 (17 ocen) | tak (Smart Life, wymaga bramki Tuya) | **5 V DC (USB), bez baterii**, bez PIR | https://pl.aliexpress.com/item/1005008944065442.html |
| 2 | Czujnik obecności Tuya Smart Zigbee 24G radar + PIR, na baterie (**wariant „Tuya”**), AliExpress | **71,05 zł** (wariant Z2M: 62,37 zł) | **darmowa**; Choice, ok. 4 dni (86,6% ≤ 8 dni) | FOXONEER Smart-Lighting Store; produkt 4,7 (58 ocen), ponad 1000 sprzedanych | tak, ale **trzeba wybrać wariant „Tuya”** | bateria | https://pl.aliexpress.com/item/1005012280100914.html |
| 3 | **ZG-204ZM** (24G + PIR + jasność), AliExpress | **73,79 zł** | **darmowa**; Choice, ok. 4 dni (86,6% ≤ 8 dni) | FOXONEER Smart-Lighting Store; produkt 4,6 (32 oceny), ponad 1000 sprzedanych | tak („Tuya Smart Life i Z2M”); jeden wariant „Zigbee 3.0” | bateria | https://pl.aliexpress.com/item/1005006659801710.html |
| 4 | Czujnik obecności Tuya ZigBee 24 GHz (USB), Allegro | 73,27 zł | +13,00 zł = **86,27 zł** | elab43, 100% poleca | tak (Tuya) | USB | wyszukiwarka: https://allegro.pl/listing?string=czujnik%20obecno%C5%9Bci%20zigbee%2024ghz%20tuya&order=p |
| 5 | Bezprzewodowy czujnik obecności ZigBee BATERYJNY, radar 24G + PIR + światło (wygląda na ZG-204ZM, AAA), Allegro | 64,49 zł | +29,00 zł = **93,49 zł** (wysyłka prawdopodobnie z Chin) | pengyuanping004, 100% poleca | tytuł „TUYA Smart”, wymaga huba Zigbee | baterie AAA (brak w zestawie) | jak wyżej (ta sama wyszukiwarka) |
| 6 | Haozee **ZG-204ZM**, Allegro | 88,44 zł | +11,99 zł = **100,43 zł** | HomeBrainz, 100% poleca | **w opisie nie znalazłem wzmianki o Tuya**, trzeba zapytać sprzedawcę | akumulator | https://allegro.pl/produkt/czujnik-obecnosci-haozee-24g-mmwave-z-czujnikiem-swiatla-zigbee-f934a97b-cc2c-4d5d-a2fd-451c01e28585 |

Odrzucone: Sonoff SNZB-06P (radar 5,8 GHz, poza tym nie jest urządzeniem Tuya), „mikrofalowy czujnik
obecności 5G” (5,8 GHz), „Mini czujnik ruchu obecności PIR” (sam PIR, bez radaru), czujniki tylko Wi-Fi.

## Rekomendacja

| Co | Oferta | Cena z dostawą |
|---|---|---|
| Gniazdko | AliExpress, Beston: **Francuska wtyczka Tuya Zigbee 16A, typ FR** (jedyne tanie z bolcem, typ E) | 51,45 zł |
| Czujnik | AliExpress, FOXONEER: **ZG-204ZM** (wprost nazwany model, Tuya / Smart Life, bateria) | 73,79 zł |
| **Razem** | | **125,24 zł** |

- Jeśli zasilacz lampy ma płaską wtyczkę Euro (dwa bolce, bez styku uziemienia), wystarczy tańsze gniazdko z gniazdem F:
  na Allegro ZP Zigbee za **46,99 zł z dostawą**. Razem z ZG-204ZM wyjdzie wtedy **120,78 zł**.
- Taniej o 2,74 zł jest czujnik FOXONEER 1005012280100914 w wariancie „Tuya” (71,05 zł). Wygląda na ten sam
  sprzęt, ale opis nie podaje modelu, więc bezpieczniej wziąć ofertę z nazwą ZG-204ZM.
- Najtańsze gniazdko (SIXWGH, 32,49 zł) jest nowe, nie ma opinii i ma darmową dostawę dopiero od 40 zł.
  Kosztu dostawy poniżej tego progu nie sprawdziłem.
- Ustawienie: w Smart Life dwie automatyzacje: „obecność wykryta → włącz gniazdko” oraz
  „brak obecności przez X min → wyłącz gniazdko”.
