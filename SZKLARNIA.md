# Szklarnia — instrukcja dla właściciela

Mini szklarnia IKEA ÅKERBÄR na parapecie: lampa, rośliny i czujnik. Tu są czynności;
dlaczego tak, mówi sekcja „28.11 — mini szklarnia” w `KONTEKST.md`.

**Stan na 28.11:** posadzone, lampa podłączona, czujnik sparowany w Smart Life z bramką
Zigbee. Do aplikacji czujnik jeszcze nie trafia (patrz „Czujnik”).

**Do uzupełnienia:** w którym pokoju stoi szklarnia, jakie to kwiatki jadalne (nazwa
z torebki), model czujnika.

---

## Lampa

**Sprzęt:** mr-light 6500 K, 30 cm, 9 W (ok. 10 W), 1300 lm, IP44, zasilacz w środku.
Kabel zasilający 300 cm z czasomierzem.

**Jak działa czasomierz (opis producenta):** trzy tryby — 3 h, 6 h albo 12 h świecenia
na dobę. Czas liczy się **od chwili naciśnięcia przycisku** i powtarza się co dobę
o tej samej porze. Tryb zostaje w pamięci.

### Ustawienie

1. Wybierz tryb **12 h** — najdłuższy, jaki ma kabel. 3 h i 6 h to za mało: producent
   lampy zaleca co najmniej 8–12 h na dobę.
2. Naciśnij przycisk **o 10:00**. Lampa będzie świecić **codziennie 10:00–22:00**.
   - Dlaczego 10:00: w grudniu dzień trwa mniej więcej od 7:30 do 15:30, więc rano parapet
     ma światło z okna, a lampa przedłuża dzień do 22:00. Razem ok. 14,5 godziny jasności.
   - Jeśli lampa przeszkadza wieczorem (np. w sypialni), naciśnij o 9:00 — będzie świecić
     9:00–21:00.
3. Po zaniku prądu albo wyjęciu wtyczki sprawdź, czy lampa świeci o właściwych porach.
   Producent nie pisze, czy zegar przeżywa odłączenie. Jeśli godziny się przesunęły,
   naciśnij przycisk jeszcze raz o 10:00.

### Wysokość

- **Do wschodów:** wysokość nie ma znaczenia. Szyba zamknięta, ziemię spryskiwać, żeby
  nie przeschła. Lampa świeci od pierwszego dnia — melisa kiełkuje na świetle, a lampa
  lekko ogrzewa szklarnię.
- **Po wschodach:** lampa **10–15 cm nad czubkami roślin**. Przy 12 godzinach musi wisieć
  nisko: producent dopuszcza 10–30 cm, ale wyżej każe świecić dłużej (16–18 h), a tego
  ten kabel nie umie. Pomiary producenta pod lampą: z 10 cm 4000–8500 lx, z 20 cm
  2800–3800 lx, z 30 cm ok. 1700 lx.
- **Długie, blade łodyżki** = lampa za wysoko. Opuść ją.
- Gdy rośliny rosną, podnoś lampę, ale żadna roślina nie może być bliżej niż 5 cm.

### Rozstawienie

Lampa ma 30 cm, szklarnia w środku ok. 42 cm, więc na końcach jest ciemniej.

| Miejsce | Rośliny | Dlaczego |
|---|---|---|
| pod środkiem lampy | bazylia, pomidor | potrzebują najwięcej światła |
| obok środka | melisa, kwiatki jadalne | średnio |
| na końcach, poza lampą | cebula, szalotka | rosną najszybciej i najwyżej; szczypior ścinać przy ok. 15 cm |

### Zasady producenta lampy

- swobodny przepływ powietrza wokół lampy — po wschodach przednia szyba uchylona na
  podpórce (przy okazji mniej pleśni);
- nie pryskać lampy;
- wtyczka i czasomierz poza szklarnią, kabel przez szczelinę;
- bez ściemniaczy; najlepiej przez listwę z ochroną przeciwprzepięciową;
- bez bezpośredniego słońca na lampę — zimą nie problem, wiosną na parapecie trzeba pilnować.

---

## Rośliny

| Roślina | Wschody | Czego się spodziewać |
|---|---|---|
| bazylia | 5–10 dni (najlepiej 20–25 °C) | najbardziej ciepłolubna; liście do zrywania po ok. 6–8 tygodniach |
| melisa | 10–20 dni | nasiona kiełkują na świetle, nie przysypywać grubo; liście po ok. 2 miesiącach |
| cebula, szalotka (z cebulek) | szczypior po 1–2 tygodniach | ścinać, odrasta |
| kwiatki jadalne | zależy od gatunku | liście urosną; kwitnienie przy tej lampie niepewne do wiosny |
| pomidor | 5–10 dni (najlepiej 22–25 °C) | tu urośnie tylko rozsada. Pod lampą dojdzie do niej w ok. 4–6 tygodni — wtedy przesadzić do większej doniczki na najjaśniejszy parapet, wiosną na balkon. Na owoce ta lampa i ok. 31 cm wysokości nie wystarczą |

**Podlewanie:** woda nie może stać na metalowej tacy ÅKERBÄR (rdzewieje) — doniczki
na podstawkach. Nie pryskać czujnika.

---

## Czujnik

Sparowany 28.11 w Smart Life z bramką Zigbee. **W aplikacji się nie pojawi:** kolektor
zbiera tylko urządzenia z listy `TUYA_DEVICE_IDS` w `.github/workflows/zbieraj.yml`,
a nowego czujnika na niej nie ma.

### Gdzie przykleić

- **Boczna (krótsza) ściana, od środka**, na wysokości roślin — ok. 10–15 cm od dna.
  Mierzy wtedy powietrze tam, gdzie rosną liście.
- **Wyświetlaczem na zewnątrz**, żeby odczyt było widać przez szybę.
- **Nie** pod lampą ani blisko niej — grzeje i zawyża temperaturę.
- **Nie** na ścianie od strony okna — słońce przez szybę nagrzewa obudowę.
- **Nie** przy dachu — tam skrapla się woda i kapie.
- **Nie** w liściach, przy ziemi ani tam, gdzie spryskujesz.

**Rzepy Command:** miejsce przetrzeć do sucha (najlepiej spirytusem), dociśnij 30 s
i odczekaj godzinę, zanim zawiesisz czujnik. W wilgotnej szklarni klej może słabnąć —
co jakiś czas sprawdź, czy trzyma.

### Podpięcie do aplikacji — następne kroki

0. **Sprawdź:** czujnik sparowany na **swoim** koncie Smart Life i w tym samym domu co
   reszta czujników — tylko to konto jest połączone z projektem Tuya (`ROSLINY-INSTRUKCJA.md`,
   krok 3). Ustawień trybu DP w panelu Tuya nie ruszać: jeśli czujnik to ten sam produkt co
   pokojowe, zmiana trybu zmieniłaby kody czujników pokojowych.
1. **Właściciel:** GitHub → Actions → „Pokaż urządzenia w Tuya” → Run workflow. Wypisze
   identyfikator i pola czujnika (Claude nie może uruchamiać przebiegów).
2. **Claude:** szklarnia jako osobny typ, nie pokój — inaczej przy wysokiej wilgotności
   szłyby powiadomienia „przewietrz” i ostrzeżenia o pleśni jak dla pokoju. Własne reguły
   i kafel w aplikacji — do ustalenia przed pisaniem kodu.
