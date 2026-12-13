# INSTRUKCJA ZAMÓWIENIA PŁYTEK PCB I OBUDOWY — KROKI D i E

**Status:** GOTOWY DO REALIZACJI (po researchu internetowym).  
**Źródło:** research z internetu (JLCPCB, PCBWay, RGBpro, BaZeKo, LASKAR, P3DRC, FORBOT) + repo branch `arena/b6b60e59-sterownik-pieca-c-o`.

---

## 1. Co trzeba zamówić (podsumowanie kroku D)

| Pozycja | Co zamawiać | Źródło w repo | Format pliku do produkcji |
|---|---|---|---|
| **Płytka elektroniki TIA** | Płytka PCB 2-warstwowa FR-4, Gerbery | `netlist_TIA.kicad_net` + `SCHEMAT_TIA_C_O.md` | Gerber RS274-X + Excellon drill (.drl) |
| **Płytka optyki wer. 6** | Płytka optyki (mechaniczna) | `SPEC_PLYTKA_OPTYKA_WER6.md` | Rysunki techniczne / DXF / STEP |
| **Obudowa** | Wydruk 3D obudowy | `01_PROJEKT_OBUDOWY_i_KUBKA_POMIAROWEGO.pdf` + rysunki PNG | STL / STEP / 3MF |

**Krytyczne:** Nie zamawiać płytek optyki wer. 3 ani wer. 5 (tracą ~89 % światła na ramce).

---

## 2. Krok D1 — Plik PCB z netlistu KiCad

Netlist `netlist_TIA.kicad_net` to **nie jest jeszcze plik płytki**. Trzeba go zaimportować do KiCad i wyprowadzić layout (.kicad_pcb), a potem wygenerować Gerbery.

### Workflow KiCad (z researchu internetowego)

1. **Otwórz KiCad**, utwórz nowy projekt.
2. **Importuj netlist:** `netlist_TIA.kicad_net` → schemat → PCB Editor (Tools → Update PCB from Schematic).
3. **Rozmieść komponenty** na płytce zgodnie z regułami layoutu z `SCHEMAT_TIA_C_O.md` (rozdz. 10):
   - Węzeł sumowania (IN−, kathoda BPW34, Rf, Cf) — ścieżki jak najkrótsze, brak płaszczyzny GND pod węzłem.
   - Rf i Cf bezpośrednio przy wyjściu i IN− LMC6482.
   - Rs 49,9 Ω tuż przy pinie AINx ADS1115.
   - Masy analogowa i cyfrowe łączone w jednym punkcie (gwiazda).
4. **Uruchom DRC** (Inspect → Design Rules Checker) — napraw wszystkie błędy.
5. **Eksport Gerberów:** File → Fabrication Outputs → Gerbers (.gbr).
   - Warstwy: F.Cu, B.Cu, F.Silkscreen, B.Silkscreen, F.Mask, B.Mask, Edge.Cuts.
   - Opcje: Gerber X2, Include netlist attributes, Check zone fills before plotting.
6. **Eksport wierceń:** Generate Drill Files → Excellon, ten sam origin co Gerbery.
7. **Weryfikacja:** Otwórz wyeksportowane pliki w GerbView (w KiCad) — sprawdź czy otwory są na padach, kontur zamknięty.
8. **ZIP:** Spakuj cały folder `gerber/` do jednego archiwum ZIP.

### Producenci PCB i koszty (z researchu)

| Producent | Kraj | Koszt (2-warstwowe, ≤100×100 mm) | Czas produkcji | Wysyłka do PL |
|---|---|---|---|---|
| **JLCPCB** | Chiny | ~$2 / 5 szt. (~8-10 zł) | 24 h | 5-7 dni |
| **PCBWay** | Chiny | podobnie | 24-72 h | 9-50 dni |
| **RGBpro** | Polska | od kilkudziesiętych zł/szt. | 3-5 lub 7-10 dni | krajowy |
| **BaZeKo** | Polska | od kilkudziesiętych zł/szt. | od 3 dni | krajowy |
| **LASKAR** | Polska | 20 dm² dwustronne od 435 zł | 5-10 dni | krajowy / odbiór osobisty |
| **ELEKTRO-PCB** (Allegro) | Polska | 0,85 zł/cm² (min 165 zł) | od 7 dni | kurier/paczkomat 17 zł |

**Przykład z researchu (FORBOT):** 5 PCB z dostawą z Chin = 37,37 zł (ponad 8 razy taniej niż w Polsce).

**Rekomendacja:** Dla prototypu — JLCPCB lub PCBWay (najtaniej, najszybciej). Dla szybkiego kontaktu i wsparcia polskiego — RGBpro lub BaZeKo.

---

## 3. Krok D2 — Plik obudowy STL / STEP

W repo nie ma pliku `.stl` obudowy — tylko PDF (`01_PROJEKT_OBUDOWY_i_KUBKA_POMIAROWEGO.pdf`) i rysunki PNG (`_rys1_bok.png`, `_rys2_gora.png`, `_rys3_przod.png`, `_rys4_optyka.png`). Trzeba przygotować model 3D.

### Formaty plików do druku 3D (z researchu)

| Format | Zastosowanie |
|---|---|
| **STL** | Najpopularniejszy, siatka trójkątów, w mm, zamknięta siatka ("manifold") |
| **STEP / STP** | Format CAD, do modyfikacji i kontroli wymiarów |
| **3MF** | Nowocześniejszy, z jednostkami i metadanymi |

### Wymagania do wyceny druku 3D (z researchu serwisów P3DRC, strefadruku3d.pl, magic3d.pl)

Do wyceny i produkcji trzeba dostarczyć:
1. **Plik modelu:** STL, STEP lub 3MF (jeden plik na obiekt, jednostki mm)
2. **Liczba sztuk** każdego wariantu
3. **Wymiary krytyczne** (np. rozstaw otworów 80 mm, otwór Ø10 mm)
4. **Materiał** (PLA, ABS, PETG — do ustalenia)
5. **Przeznaczenie** (obudowa elektroniki, element techniczny)
6. **Warunki pracy** (wewnątrz / na zewnątrz, temperatura)

### Przygotowanie obudowy (z rysunków w repo)

Na podstawie `01_PROJEKT_OBUDOWY_i_KUBKA_POMIAROWEGO.pdf` i rysunków:
- Kubek wewnętrzny fi 80 mm (R_KUBEK = 40,0 mm)
- Okno komory fi 40 mm (R_WIN = 20,0 mm)
- Płytka optyki z otworami na okręgu R = 10 mm (4× BPW34)
- Wysokość detektora H = 12,25 mm nad ziarnem
- Geometria wer. 6 (nie wer. 3/5)

---

## 4. Krok D3 — Zamówienie płytek (działanie użytkownika)

Ja (agent) **nie wykonuję zamówienia** — wymaga to konta użytkownika i transakcji płatniczej. Użytkownik zamawia samodzielnie:

1. **Generuje Gerbery** z netlistu w KiCad (krok D1).
2. **Przygotowuje plik STL/STEP** obudowy z rysunków (krok D2).
3. **Wybiera producenta PCB** (JLCPCB/PCBWay/Polski) i serwis druku 3D.
4. **Wgrywa pliki Gerber (ZIP)** do kalkulatora producenta PCB, wybiera parametry (2 warstwy, FR-4, 1,6 mm, HASL/ENIG, zielona maska), zatwierdza wycenę i płaci.
5. **Wgrywa plik STL/STEP** do serwisu druku 3D, podaje liczbę sztuk, materiał, wymiary krytyczne, płaci.

**Szacunkowy koszt:**
- Płytki PCB (5 szt., Chiny): ok. 40-100 zł z dostawą
- Płytki PCB (Polska): ok. 300 zł za 5 szt.
- Obudowa drukowana 3D: wycena indywidualna (zależna od objętości i materiału)

---

## 5. Krok E — Etap 1 uruchomienie na stole (po dostarczeniu płytek)

Zgodnie z `PLAN_BUDOWY.md` (Etap 1, 1-2 dni, koszt 0 zł — części już zamówione):

1. Zmontować tor TIA z Rf = 4,7 kΩ **przed** wlutowaniem lasera.
2. Zasilić, zmierzyć napięcie na wyjściu TIA bez światła — powinno być ~0 mV (offset LMC6482 do ±4,5 mV).
3. Podłączyć ADS1115, uruchomić firmware, wpisać `d` — odczyt diagnostyczny.
4. Włączyć laser, zamknąć klapkę, wpisać `r` na wzorcu PTFE.
5. Wsypać ziarno, wpisać `m` — sprawdzić, czy A wychodzi w zakresie 0,10–0,20. Jeśli A > 1 — coś jest źle z normalizacją albo Rf.
6. Wpisać `g` — potwierdzić, że firmware widzi Rf = 4700 Ω.

**Kryterium przejścia dalej:** A stabilne co do ±0,002 przy 5 kolejnych pomiarach tej samej próbki.

**Otwarte punkty do weryfikacji na stoisku (rozdz. 13 SCHEMAT_TIA_C_O.md):**
- GBW LMC6482 ≈ 1,2 MHz to szacunek z wykresu (nie w tabeli) — potwierdzić pasmo i margin fazowy przy Cf = 220 pF.
- Kompensacja offsetu komendą `d` per kanał przy pierwszym uruchomieniu.
- Firmware: `measureChannel_mV()` należy dostosować do odczytów single-ended per kanał (AIN0..AIN3) z odjęciem V_BIAS.

---

## 6. Decyzje końcowe (zamknięcie kroku D)

| # | Decyzja | Wartość |
|---|---|---|
| 1 | Producent PCB | Do wyboru użytkownika: JLCPCB/PCBWay (Chiny, tanio, szybko) lub RGBpro/BaZeKo/LASKAR (Polska, drożej, lokalnie) |
| 2 | Format PCB | Gerber RS274-X + Excellon drill, ZIP |
| 3 | Format obudowy | STL / STEP / 3MF, jednostki mm, zamknięta siatka |
| 4 | Ilość płytek | 1 sztuka prototypu każdej (elektronika + optyka wer. 6) |
| 5 | Zakaz | Nie zamawiać płytek wer. 3 ani wer. 5 |

**Krok D i E — instrukcja gotowa. Czekam na decyzję użytkownika co do producenta i czy chce przejść do wykonania (wygenerowanie Gerberów, pliku STL, zamówienie).**
