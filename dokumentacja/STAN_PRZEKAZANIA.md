# STAN PRZEKAZANIA — czytaj to PIERWSZE

Ten plik istnieje po to, żeby **dowolna inna AI (albo Ty za miesiąc)** mogła
przejąć projekt w 10 minut, bez czytania historii rozmowy.

Zasada: **ten plik jest aktualizowany na końcu każdej tury roboczej.**
Jeśli data na górze jest starsza niż ostatni commit — najpierw sprawdź
`git log`, potem tu wróć.

| | |
|---|---|
| **Ostatnia aktualizacja** | 2026-12-08 |
| **Ostatni commit** | `e8077b5` — refaktor „jedno źródło liczb" |
| **Gałąź** | `arena/b6b60e59-sterownik-pieca-c-o` |
| **Stan testów** | `test_spojnosci.py` → **45/45 zielonych** |
| **Następny krok** | Etap 1 z `PLAN_BUDOWY.md`: uruchomienie na stole |

---

## 1. Co to za projekt, w trzech zdaniach

Czujnik wilgotności ziarna w podczerwieni. Cztery diody NIR (890 / 940 / 975 /
1050 nm) świecą na próbkę ziarna, jedna fotodioda BPW34 mierzy, ile światła
wraca. Wilgotność wylicza się z absorpcji wody na tych długościach fal.
Projekt jest na etapie **dokumentacji i modelu — nic nie zostało zmierzone
ani zamówione.**

## 2. Gdzie co jest

```
dokumentacja/
├── STAN_PRZEKAZANIA.md      <- TEN PLIK, czytaj pierwszy
├── PROWENIENCJA_LICZB.md    <- skąd bierze się KAŻDA liczba (§7 = refaktor)
├── PLAN_BUDOWY.md           <- etapy, koszty, kolejność prac
├── ETAP1_URUCHOMIENIE.md    <- procedura krok po kroku (7 kroków)
├── WYNIKI_ETAP1.md          <- arkusz do wypełnienia przy płytce
├── ZMIANY_W_ZAKUPACH.md     <- lista zakupowa (koszyk usunięty, od zera)
├── LISTA_TME_do_wklejenia.txt <- GOTOWA lista do wklejenia w TME (generowana)
├── DECYZJE_Rf_i_SENS.md     <- dwie decyzje inżynierskie z uzasadnieniem
├── stale_projektu.py        <- JEDNO ŹRÓDŁO LICZB (licz() + warstwa I/U/...)
├── _weryfikator.py          <- czyta gotowe PDF-y i porównuje z modelem
├── test_spojnosci.py        <- 45 kontroli, w tym 7 niezależnych metod
├── make_*.py + rozdz11.py <- 8 generatorów PDF-ów
└── 00..05_*.pdf             <- gotowe dokumenty (NIE edytuje się ręcznie)
```

**Lustra:** Google Drive (folder `11X4qOgFSswfAxH2a5Q-F0RmHgYxPty8l`) i Dropbox
(`/Czujnik NIR - dokumentacja (wer. 8)/`). Oba mają dokładnie 22 pliki,
jeden na dokument. Drive jest źródłem prawdy przy rozbieżności dat.

## 3. Zasady, których NIE wolno łamać

1. **Liczb nie wpisuje się ręcznie.** Generator woła `S.I("Ch3")`, nie
   `"87,5 uA"`. Powód: było ~230 kopii 8 liczb w 8 plikach i stąd brały się
   błędy wychodzące co turę.
2. **Test musi móc paść.** Test porównujący model z modelem nic nie znaczy.
   `_weryfikator.py` czyta gotowe PDF-y — to, co widzi człowiek.
   Każdy nowy test sprawdź **mutacyjnie** (wstrzyknij błąd, sprawdź, że pada).
3. **Wartości wycofane nie wracają.** `test_spojnosci.py` KONTROLA 5 pilnuje
   listy `WYCOFANE` (PR01-10R, 0,277 %, 978 nm itd.).
4. **Nie „poprawiać" stałej na oko.** `SENS_REL` 0,0135 → 0,0121 było zgadywane
   i zostało cofnięte. Zmiana liczby = przeliczenie + wpis w PROWENIENCJA.
5. **Dwie sprawności to dwie różne liczby.** `sprawnosc()` = z oknem (0,238 %
   dla Ch1), `sprawnosc_geo()` = bez okna (0,259 %). Mieszanie ich to gotowy
   błąd 16 %.
6. **PDF-y są ASCII.** Polskie znaki tylko w plikach `.md`.

## 4. Co jest pewne, a co jest założeniem

### Pewne (potwierdzone notami producentów)
- Fotodiody, diody nadawcze, laser LCU982561A, ADS1115, LMC6482, PR01/02/03.
- Model Monte Carlo geometrii — zgodny z wzorem analitycznym w granicach 3 %.

### Założone (ŻADEN test tego nie zamknie — tylko pomiar)
| Założenie | Wartość | Skąd | Jak zamknąć |
|---|---|---|---|
| Współczynnik rozpraszania S | 2,0 1/cm | literatura (rho_b = 0,78) | pomiar na próbkach o znanej wilgotności |
| Moc Ch4 | 55 mW / 60° | karta sklepu | pomiar mocy optycznej |
| R_MAX BPW34 | 0,775 A/W | jeden punkt z noty | pomiar porównawczy |
| **Cały model** | — | **nigdy nie zmierzony** | etap 1 + 2 |

## 5. Stan liczbowy (z `stale_projektu.py`, nie z pamięci)

| Kanał | λ | Fotoprąd | U @4,7 kΩ | % skali | SNR |
|---|---|---|---|---|---|
| Ch1 | 890 nm | 82,1 µA | 386 mV | 75 % | 96 |
| Ch2 | 940 nm | 63,8 µA | 300 mV | 59 % | 143 |
| Ch3 | 975 nm | 87,5 µA | 411 mV | 80 % | 283 |
| Ch4 | 1050 nm | 13,7 µA | 65 mV | 13 % | **24 ← najsłabszy** |

Wspólny Rf = **4,7 kΩ**, PGA przełącza się automatycznie (±0,512 V).
Ch4 nie nadaje się na wzorzec mocy lasera.

## 6. Co dalej — kolejność i dlaczego

**Etap 1 — uruchomienie na stole (1–2 dni, 0 zł poza zamówieniem).**
Zmontować TIA, sprawdzić offset bez światła (~0 mV), uruchomić firmware,
zmierzyć PTFE. Kryterium: A stabilne ±0,002 przy 5 pomiarach.

**Etap 2 — opanowanie próbki (~122 zł).** Waga 0,1 g, objętość kubka,
DS18B20. To jest etap, który decyduje o dokładności — bez wagi cztery kanały
próbują policzyć dwie niewiadome z tych samych danych.

**Dlaczego nie dalej z dokumentami:** tabele są już na jednym źródle
i pilnuje ich automat. Dalsze poprawianie zdań to ta sama praca, która nie
ma końca. Reszta niepewności to założenia fizyczne — zamyka je pomiar,
nie kolejny PDF.

## 7. Jak sprawdzić, że wszystko działa (60 sekund)

### Najpierw środowisko (sandbox czyści pakiety między sesjami!)

Mierzalny fakt z 8.12.2026: `numpy`, `fpdf2`, `pymupdf` i `matplotlib`
**zniknęły** między turami, mimo że tura wcześniej działały.

```bash
cd <repo>
python3 -m venv .venv
.venv/bin/pip install numpy fpdf2 pymupdf matplotlib
```

`.venv/` nie jest w repo — trzeba je odtworzyć za każdym razem.

### Potem testy

```bash
.venv/bin/python dokumentacja/test_spojnosci.py   # ma dać: 45/45, kod 0
.venv/bin/python dokumentacja/make_pdf.py         # regeneracja dokumentu 00
.venv/bin/python dokumentacja/_weryfikator.py     # 88 komórek, 0 rozjazdów
.venv/bin/python dokumentacja/make_lista_tme.py   # lista zakupowa
```

Jeśli `test_spojnosci.py` pada — najpierw przeczytaj **która** kontrola padła.
KONTROLA 4 = rozjazd PDF vs model. KONTROLA 5 = wróciła wycofana wartość.

## 8. Pułapki techniczne (kosztowały już czas)

- `import symulacja_czujnik` **wypluwa ~20 000 linii** na stdout i zapisuje
  pliki. Importuj tylko przez `stale_projektu._sym()`.
- `fitz`/`pymupdf` rzuca `FutureWarning` — nieszkodliwe, ignorować.
- Piaskownica: dostępne tylko github/pypi. Strony Vishay/TI/TME **nie
  odpowiadają** (HTTP 000). Noty są w `NOTY_PRODUCENTOW/` jako tekst.
- **Lokalne repo bywa resetowane do commita bazowego między turami.**
  Sprawdzone 8.12.2026: `git log` pokazywał `314effa` (baza), choć commit
  `456aa1d` był wypchnięty. Pliki na dysku zostały, historia zniknęła.
  Ratunek: `git fetch origin <gałąź> && git reset --hard FETCH_HEAD`.
  **Wniosek: commituj i wypychaj po każdym kroku, nie na koniec tury.**
  Zdalna gałąź jest jedynym trwałym miejscem.
- `git reset --hard` **kasuje niezacommitowane zmiany** — przed nim sprawdź
  `git status`, albo najpierw commituj.
- `google_drive.upload_file` **cicho duplikuje** plik — po uploadzie zawsze
  przenieś stary ID do kosza i sprawdź, że zostało 22 pliki.
- Generatory uruchamiać **z katalogu głównego repo**, nie z `dokumentacja/`.
- Kompilacja firmware: `cd _fwstub && g++ -std=c++17 -fsyntax-only -I.
  -include Arduino.h fw.cpp`. Stuby są **w repo** (od 8.12.2026) — wcześniej
  były ignorowane i zniknęły razem z resetem repo. KONTROLA 7 w teście
  robi to samo automatycznie.
