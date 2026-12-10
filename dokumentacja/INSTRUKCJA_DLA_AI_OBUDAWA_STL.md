# INSTRUKCJA DLA AI — PRZYGOTOWANIE PLIKU OBUDOWY .stl / .step (KROK 2)

## Cel
Przygotować plik modelu 3D obudowy czujnika NIR wer. 6 w formacie **.stl lub .step**, na podstawie rysunków i wymiarów z repozytorium. Model ma być gotowy do druku 3D lub frezowania.

## Pliki źródłowe w repo (do wykorzystania)

W repozytorium `https://github.com/zielinski25/Sterownik-Pieca-C.O.` na branchu `arena/b6b60e59-sterownik-pieca-c-o`:

| Plik | Ścieżka | Co zawiera |
|------|---------|------------|
| Dokumentacja obudowy | `dokumentacja/01_PROJEKT_OBUDOWY_i_KUBKA_POMIAROWEGO.pdf` | 14 stron, rys. 1-4, wymiary obudowy i kubka |
| Rysunek bok | `dokumentacja/_rys1_bok.png` | widok boczny obudowy |
| Rysunek góra | `dokumentacja/_rys2_gora.png` | widok od góry |
| Rysunek przód | `dokumentacja/_rys3_przod.png` | widok od przodu |
| Rysunek optyka | `dokumentacja/_rys4_optyka.png` | układ optyki wer. 6 |
| Specyfikacja optyki wer. 6 | `dokumentacja/SPEC_PLYTKA_OPTYKA_WER6.md` | wymiary optyki, geometria diod |
| Jedno źródło prawdy | `dokumentacja/stale_projektu.py` | wszystkie wymiary optyczne |
| Geometria MC | `dokumentacja/optyka_mc.py` | wymiary detektora, okna, kubka |

## Kluczowe wymiary (z stale_projektu.py i optyka_mc.py — źródło prawdy)

### Geometria optyki wer. 6
| Parametr | Wartość [mm] | Źródło |
|----------|--------------|--------|
| Promień okręgu diod (R_DIOD) | **10,0** | stale_projektu.py |
| Wysokość diod nad oknem | **4,0** | stale_projektu.py |
| Wysokość diod nad ziarnem (Z_DIOD) | **14,0** | stale_projektu.py |
| Kąt padania diod | **35,5°** | atan2(10, 14) |
| Promień okna (R_WIN) | **20,0** (fi 40) | stale_projektu.py, optyka_mc.py |
| Promień kubka wewnętrzny (R_KUBEK) | **40,0** (fi 80) | optyka_mc.py |
| Wysokość detektora nad ziarnem (H_DET) | **12,25** | stale_projektu.py, optyka_mc.py |
| Grubość folii PTFE (D_PTFE) | **0,25** | stale_projektu.py |
| Grubość szkła (D_SZKLA) | **2,0** (2 × 1 mm) | stale_projektu.py |
| Szczelina powietrzna | **10,0** | stale_projektu.py |
| Transmisja okna (T_WIN) | **0,92** | optyka_mc.py |
| Połowa boku detektora BPW34 (A_DET) | **1,36931** (pole 7,5 mm²) | optyka_mc.py |

### Warstwy nad ziarnem (od dołu):
1. Ziarno — powierzchnia odniesienia (h = 0)
2. Folia PTFE — 0,25 mm
3. Szkło 2 × 1 mm — 2,0 mm
4. Powietrze — 10,0 mm
5. **Razem: H = 12,25 mm** (musi zgadzać się z H_DET)

### Zakaz (krytyczny):
- **Nie zamawiać/tworzyć obudowy według wer. 3 ani wer. 5** — pierścień diod R = 33–34 mm i okno fi 50 mm tracą ~89 % światła na ramce (optyka_mc.py, rozdz. 1).
- Ziarno **MUSI stykać się z oknem PTFE** (brak luzu między ziarnem a szybą — inaczej strata 45 % sygnału).

## Format pliku wyjściowego

| Format | Zastosowanie | Wymagania |
|--------|--------------|-----------|
| **STL** | Druk 3D (FDM, SLA) | Siatka trójkątów, jednostki **mm**, zamknięta siatka ("manifold"), brak dziur, odwróconych normalnych i nakładających się ścian |
| **STEP / STP** | CAD, modyfikacje | Format inżynierski, zachowuje bryły, jednostki mm |

**Zalecany zestaw:** `obudowa.stl` + `obudowa.step` (STEP jako źródło do ewentualnych modyfikacji, STL jako wersja finalna do druku).

## Co trzeba zaprojektować — elementy obudowy

### 1. Kubek pomiarowy (wewnątrz obudowy)
- Średnica wewnętrzna: **fi 80 mm** (R_KUBEK = 40,0 mm)
- Głębokość: dopasować do H_DET = 12,25 mm + grubość dna kubka
- Otwór na okno: **fi 40 mm** w dnie kubka
- Powierzchnia do wsypania ziarna (otwarta od góry lub z pokrywą)

### 2. Okno komory
- Średnica: **fi 40 mm** (R_WIN = 20,0 mm)
- Materiał: szkło (2 × 1 mm) + folia PTFE 0,25 mm
- Umiejscowienie: w dnie kubka, na poziomie powierzchni ziarnia

### 3. Płytka optyki (na górnej krawędzi kubka)
- 4 otwory montażowe dla BPW34 na okręgu **R = 10 mm** (co 90°)
- Dioda pod kątem **35,5°** od osi komory
- Wysokość diod nad ziarnem: **14,0 mm** (4 mm nad oknem)

### 4. Obudowa zewnętrzna
- Obudowa całości (kubek + pokrywa + mocowanie elektroniki)
- Otwory na przewody (zasilanie, I²C, GPIO)
- Miejsce na płytkę elektroniki TIA (80 × 60 mm z netlistu)
- Miejsce na przekaźnik safety K1 i przyciski (klapka, E-stop, RESET)
- Klapka komory z mikroprełącznikiem (stan otwarte/zamknięte)

## Wymagania techniczne do wyceny i produkcji (dla serwisu druku 3D)

Do wyceny trzeba dostarczyć:
1. **Plik modelu:** STL lub STEP (jeden plik na obiekt, jednostki mm)
2. **Liczba sztuk** każdego elementu
3. **Wymiary krytyczne:** np. fi 80 mm kubek, fi 40 mm okno, R = 10 mm pierścień diod
4. **Materiał:** PLA / ABS / PETG — do ustalenia (obudowa wewnątrz pomieszczenia)
5. **Przeznaczenie:** obudowa elektroniki czujnika NIR (element techniczny)
6. **Warunki pracy:** wewnątrz pomieszczenia, temperatura pokojowa

## Checklista przed accettą modelu

- [ ] Model w jednostkach **mm**
- [ ] Siatka zamknięta ("manifold") — brak dziur w STL
- [ ] Brak odwróconych normalnych
- [ ] Brak nakładających się ścian
- [ ] Kubek wewnętrzny fi 80 mm
- [ ] Okno komory fi 40 mm
- [ ] 4 otwory dla BPW34 na okręgu R = 10 mm
- [ ] Kąt diod 35,5° od osi
- [ ] Wysokość detektora H = 12,25 mm nad ziarnem
- [ ] Ziarno styka się z oknem PTFE (0 mm luzu)
- **Nie wer. 3 ani wer. 5** (pierścień R = 33–34 mm i okno fi 50 mm są zabronione)

## Linki źródłowe
- SPEC optyki: https://github.com/zielinski25/Sterownik-Pieca-C.O./blob/arena/b6b60e59-sterownik-pieca-c-o/dokumentacja/SPEC_PLYTKA_OPTYKA_WER6.md
- Wymiary: https://github.com/zielinski25/Sterownik-Pieca-C.O./blob/arena/b6b60e59-sterownik-pieca-c-o/dokumentacja/stale_projektu.py
- Geometria: https://github.com/zielinski25/Sterownik-Pieca-C.O./blob/arena/b6b60e59-sterownik-pieca-c-o/dokumentacja/optyka_mc.py
- Rysunki PDF: https://github.com/zielinski25/Sterownik-Pieca-C.O./blob/arena/b6b60e59-sterownik-pieca-c-o/dokumentacja/01_PROJEKT_OBUDOWY_i_KUBKA_POMIAROWEGO.pdf

Odpowiedz po polsku.