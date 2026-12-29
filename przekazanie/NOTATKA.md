# Przekazanie: podlewanie szklarni

Stan na 29.12.2026. Notatka dla sesji Claude Code uruchomionej na komputerze właściciela. Tam działa
Claude in Chrome, a poprzednia sesja (w chmurze) nie mogła otworzyć Allegro.

**Katalog jest tymczasowy:** usuń go, zanim gałąź trafi na `main`.

## Zadanie

Otwórz w Chrome obie oferty z Allegro i porównaj je. Powiedz, która nadaje się do szklarni na parapecie
i czy jest lepsza od wybranego wcześniej RainPoint IK149.

1. **Zestaw z Wi-Fi**, link właściciela:
   <https://allegro.pl/produkt/inteligentny-zestaw-nawadniania-doniczkowego-i-ogrodowego-wi-fi-rainpoint-269c9c31-d827-4ba0-90c9-f82af223d49b?offerId=18675826484>
2. **Zestaw z 8 wężykami i timerem**, z pierwszej listy zakupów:
   <https://allegro.pl/oferta/system-nawadniania-automatyczny-do-roslin-doniczek-donicach-timerem-z-8glow-17451809091>

Właściciel napisał o dwóch linkach z Allegro, a w rozmowie padły tylko te. Jeśli poda inny, weź tamten.

### Co odczytać z każdej oferty

- Zdjęcia i zawartość zestawu: pompka z wężykiem i kroplownikami czy zawór na kran?
- Model, EAN i stan (nowy czy powystawowy).
- Czy podlewa co 12 godzin i jaki jest najkrótszy czas jednego podlewania.
- Zasilanie i co się dzieje z programem po zaniku prądu.
- Przy Wi-Fi: czy działa z Tuya Smart albo Smart Life i czy potrzebuje bramki.
- Cena z dostawą, termin, opinie i zwrot.

### Pułapka w linku 1

Tej oferty nikt jeszcze nie czytał. Allegro ma [drugi produkt o tym samym tytule](https://allegro.pl/produkt/inteligentny-zestaw-nawadniania-doniczkowego-i-ogrodowego-wi-fi-rainpoint-560427fe-8cc0-4b6b-98b0-6ab912a251d9):
według wyszukiwarki w parametrach stoi tam kod producenta IK10PW, a w opisie sterownik TTV102B z bramką
TWG009BW. **Sam kod producenta nie rozstrzyga, tylko zdjęcia i zawartość zestawu:**

- **IK10PW** (w Polsce także IK10PW-DLS, EAN 5902887095221): szara pompka z dwoma przyciskami, 10 m wężyka
  i 10 kroplowników. Bierze wodę z wiaderka, więc **się nadaje**.
- **TTV102B + TWG009BW**: zawór nakręcany na kran i bramka Wi-Fi. Nie ma pompki i potrzebuje wody pod
  ciśnieniem 0,5–8 bar, więc **na parapet się nie nadaje**.

## Co już wiadomo

Gwiazdka: z wyników wyszukiwarki, nie ze strony oferty. Reszta z instrukcji i stron sklepów.

| | IK149 (wybrany) | IK10PW (z Wi-Fi) | 8 wężyków (link 2) |
|---|---|---|---|
| Co ile podlewa | 6, 8, 12 h albo 1–14 dni | od 1 h do 7 dni | niepotwierdzone; podobny model tylko co 1–9 dni |
| Najkrótsze podlewanie | 15 s, ok. 125 ml | 20 s, ok. 167 ml | niepotwierdzone |
| Sterowanie | przyciski na pompce | aplikacja RainPoint, Tuya Smart albo Smart Life; tylko Wi-Fi 2,4 GHz | na pompce |
| Zasilanie | USB-C 5 V/1 A, zasilacz osobno | micro USB, zasilacz osobno; 4×AA jako zapas | wbudowany akumulator* |
| Zanik prądu | kasuje program | instrukcja sobie przeczy (niżej) | akumulator podtrzymuje (podobny model) |
| Brak wody | lampka na pompce | także powiadomienie w telefonie | nie wiadomo |
| Cena 29.12 | all4home 105 zł + 24 zł dostawy; Morele 128,99 zł + dostawa; Allegro 180–193 zł* | Morele 142,36 zł + dostawa; Alertkam 168,64 zł; Patchcord 170,48 zł; Allegro ok. 135 zł* | 55,99 zł* + dostawa, ocena 4,79 z 29 ocen* |

Mililitry są policzone z wydajności 30 l/h, nie zmierzone.

**IK10PW, szczegóły z instrukcji:**

- Wi-Fi działa tylko przy zasilaniu z USB (s. 13).
- Gdy zniknie prąd z USB, pompka przechodzi na baterie (s. 13). Nie wiadomo, czy wtedy podlewa według planu:
  s. 12 mówi, że tak, s. 13, że tylko ręcznie, a s. 27, że nagły zanik prądu kasuje plan. W próbie włóż
  baterie, wyjmij wtyczkę i sprawdź.
- Plan nie ma godziny startu, tylko odstęp, czas i przycisk Auto Run (s. 18 i 24). Stałe godziny można
  ustawić automatyzacją w aplikacji, ale pompka musi być wtedy online (s. 20).
- Na 7 dni przy 20 s co 12 h: 2,3 l zużycia + 1,25 l zapasu, razem ok. 3,6 l. Weź szersze wiadro, bo woda ma
  stać niżej niż kroplowniki.
- Producent w FAQ: pompka ma być wyżej niż woda, inaczej woda płynie sama. Opinie* skarżą się na zrywane
  Wi-Fi i nieszczelne zaworki.
- W środku jest moduł Tuya (w bazie Tasmoty jako TTP106W), więc kolektor być może odczyta prawdziwe podlania.
  Niesprawdzone.

## Wstępny wniosek, do potwierdzenia w Chrome

- **Link 1 to IK10PW:** lepszy od IK149 na wyjazdy, bo dawkę zmienisz z telefonu i dostaniesz alarm o braku
  wody. W zamian jest droższy, trudniejszy w ustawieniu i zależny od Wi-Fi.
- **Link 1 to TTV102B:** odpada. Jeśli właściciel chce Wi-Fi, sprawdź
  [IK10PW na Allegro](https://allegro.pl/produkt/system-nawadniania-rainpoint-automatyczny-wi-fi-10-punktow-d2dbe9af-2acd-4a7f-8d55-de7cf1c8729e)
  albo w Morele.
- **Link 2:** ma sens tylko, gdy oferta potwierdzi podlewanie co 12 h albo wystarczy raz na dobę.
- **Ważniejsza prostota:** IK149 dalej jest dobry, ale z all4home, nie z Allegro.

## Ustalenia właściciela

- Prosto i tanio, ta sama dawka rano i wieczorem. Bez przesady z zakupami.
- Ceny zawsze z dostawą, a z AliExpress także z cłem i opłatami.
- Rysunek ma pokazywać parapet i szklarnię właściciela, a nie ogólny schemat.
- Odrzucone: powiadomienie „chyba dawno niepodlewana” i sterownik na ESP32 z czujnikami ziemi.
- Time-lapse to tylko rekomendacja: przy następnym siewie stary telefon, kamera dopiero, gdy to nie wystarczy
  (Reolink E1 Pro ma time-lapse w aplikacji).

## Stan projektu i co dalej

Na tej gałęzi jest instrukcja dla IK149: `SZKLARNIA.md` („Automatyczne podlewanie”), plan w `TODO.md`
i powody w `KONTEKST.md` (28.12). Na `main` jej nie ma i właściciel jeszcze nie zdecydował, czy ją dołączyć.
Kod aplikacji jest bez zmian.

- **Zostaje IK149:** usuń ten katalog i zapytaj o dołączenie do `main`.
- **Inny zestaw:** popraw sekcję w `SZKLARNIA.md`, plan w `TODO.md`, powody w `KONTEKST.md` i rysunek.
- **Po tygodniu próby:** wpisz zmierzoną dawkę, a potem `podlewanie` w `szklarnia.json` według `TODO.md`.

## Rysunki

- `podlewanie-ik149.png`: aktualny, pod IK149.
- `pierwszy-szkic.png`: pomysł sprzed wyboru zestawu. Nieaktualny: zegar, 2 l wody i 6 regulowanych kroplowników.
- `rysunek.py`: z niego powstaje aktualny rysunek. `python3 przekazanie/rysunek.py` zapisuje obok plik SVG,
  który obejrzysz w Chrome. Napisy układałem czcionką Inter; bez niej mogą się rozjechać.

## Zasady

- Niczego nie kupuj i nie dodawaj do koszyka.
- Repozytorium jest publiczne: bez dat wyjazdów, zdjęć i danych z konta Allegro.
- Bez zgody właściciela nic nie trafia na `main`. Reszta zasad: `KONTEKST.md`, „Jak pracujemy”.

## Źródła

- IK149: [all4home](https://www.all4home.pl/zestaw-do-podlewania-roslin-doniczkowych-rainpoint-ik149.html),
  [Morele](https://www.morele.net/aptel-rainpoint-zestaw-do-podlewania-roslin-doniczkowych-ik149-16049402/),
  [instrukcja](https://www.manualslib.com/manual/4169844/Rainpoint-Ik149.html)
- IK10PW: [instrukcja](https://cdn.shopify.com/s/files/1/0612/6292/1970/files/RainPoint_WiFi_Water_Tank_Pump_Timer_IK10PW-User_Manuals.pdf?v=1681811141),
  [FAQ producenta](https://www.rainpointonline.com/pages/troubleshooting-faq-ik10pw-wifi-water-tank-pump-timer),
  [Morele](https://www.morele.net/automatyczny-system-nawadniania-ik10pw-dls-wi-fi-tuya-smart-rainpoint-14948668/),
  [Alertkam](https://alertkam.pl/automatyczny-system-nawadniania-ik10pw-dls-wi-fi-tuya-smart-rainpoint-p-13075.html),
  [Patchcord](https://patchcord.pl/automatyczny-system-nawadniania-ik10pw-dls-wi-fi-tuya-smart-rainpoint-60674.html),
  [BlitzWolf](https://www.blitzwolfshop.pl/RainPoint-IK10PW-SMART-automatyczne-nawadnianie-w-pomieszczeniach) (Smart Life),
  [Tasmota](https://templates.blakadder.com/rainpoint_TTP106W.html),
  [opinie na Amazon.de](https://www.amazon.de/-/en/RAINPOINT-Automatic-Irrigation-System-IK10PW/dp/B0BN8VDS3G)
- TTV102B: [instrukcja](https://cdn.shopify.com/s/files/1/0612/6292/1970/files/TTV102B_-95x120mm-_6-6-2024.pdf?v=1724832136),
  [BlitzWolf](https://www.blitzwolfshop.pl/RainPoint-Inteligentny-zestaw-system-nawadniania-do-kranu-ogrodowego)
- 8 wężyków, podobny model: [elektrorabaty](https://elektrorabaty.pl/automatyczny-system-nawadniania-roslin-innovagoods-p-1599.html)
