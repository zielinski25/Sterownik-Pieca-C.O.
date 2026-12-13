# STAN TRZECH KOPII — git / Google Drive / Dropbox

**Data:** 2026-12-13 · **Branch:** `arena/b6b60e59-sterownik-pieca-c-o` · HEAD `6340f8a`

Decyzja zapisana w `.gitignore`:
> „Dokumentacja czujnika NIR — W REPO od 7.12.2026. Kopie w chmurze (te same
> pliki, co do bajta): Google Drive folder `11X4qOgFSswfAxH2a5Q-F0RmHgYxPty8l`,
> Dropbox `/Czujnik NIR - dokumentacja (wer. 8)`. **Oba miejsca są lustrem —
> zmiana w jednym wymaga zmiany w pozostałych.**"

Ten plik jest audytem, czy to lustro faktycznie jest lustrem.

---

## 1. GIT — ✅ posprzątany

```
branch   arena/b6b60e59-sterownik-pieca-c-o
HEAD     6340f8a
tracked  790 plików
```

**Zmiany na tym branchu (13.12):**

| Commit | Co |
|---|---|
| `6b7cf3a` | Datasheet BPW34 od użytkownika |
| `ebf837a` | **Odtworzenie `nir_tia_pcb/` — brakowało w całej historii repo** |
| `77c13a4` | Datasheety z TME (tekst) |
| `b20fe03` | 8 prawdziwych PDF + wycofanie błędu 920 nm |
| `dc71510` | Porządki w dokumentacji + pinout lasera |
| `6340f8a` | `.gitignore` — zapis decyzji o lustrze |

**Stan roboczy:** tylko 2 pliki nietrackowane, oba **zamierzone**:
- `_fwstub/` — 5 stubów do kompilacji firmware bez Arduino IDE
  (`.gitignore` ma regułę na `_fwstub/*.o`, czyli same pliki .h **mają** być w repo)
- `generuj_raport_punkt1.py` — generator PDF Punktu 1

**Rekomendacja:** dodać oba do repo. 5 stubów to ~3 kB, generator to 15 kB.
`.gitignore` już je częściowo przewiduje.

---

## 2. DROPBOX — `/Czujnik NIR - dokumentacja (wer. 8)`

**Zawartość:** 32 pozycje (5 folderów + 27 plików).

```
/Czujnik NIR - dokumentacja (wer. 8)/
├── 00_KARTA_KATALOGOWA_elementy_czujnika_NIR.pdf
├── 01_PROJEKT_OBUDOWY_i_KUBKA_POMIAROWEGO.pdf
├── 02_AUDYT_i_SYMULACJA_czujnika_NIR.pdf
├── 03_BILANS_DOKLADNOSCI.pdf
├── 04_ODPOWIEDZ_NA_AUDYT.pdf
├── 05_RAPORT_BADANIA_MODELU.pdf
├── CZYTAJ_MNIE.txt, LINKI_do_zrodel.txt
├── LISTA_TME_do_wklejenia.txt, netlist_TIA.kicad_net
├── DECYZJE_Rf_i_SENS.md, ETAP1_URUCHOMIENIE.md, JAK_POPRAWIC_BLAD_POMIARU.md,
│   LAYOUT_PCB_TIA.md, MAPA_FOLDERU.md, PLAN_BUDOWY.md,
│   POPRAWKA_E1_CZULOSC_BPW34.md, PROPOZYCJE_Z_LITERATURA.md,
│   PROWENIENCJA_LICZB.md, PUNKT1_ZLECENIE_DLA_AI_FINAL.md,
│   SCHEMAT_TIA_C_O.md, STAN_PRZEKAZANIA.md, WYNIKI_ETAP1.md,
│   ZMIANY_W_ZAKUPACH.md
├── symulacja_wyniki_pelny_wydruk.txt
├── wykres_absorpcja_wody_NIR.png, wykres_czulosc_kanalow.png,
│   wykres_monte_carlo_optyka.png
├── 01 - NOTY PDF producentow (datasheets)/     <- 9 plików txt
├── 02 - RYSUNKI obudowy (PNG)/
├── 03 - SKRYPTY generatorow (PY)/
└── 04 - ARCHIWUM materialy zrodlowe (nieaktualne zalozenia)/
```

**Stan ostatniej modyfikacji: 8–10.12.2026.** Lustro zamarło 5 dni temu.

---

## 3. GOOGLE DRIVE — folder `11X4qOgFSswfAxH2a5Q-F0RmHgYxPty8l`

**Zawartość:** 32 pozycje (4 foldery + 28 plików) — **ta sama struktura**.

```
01 - NOTY PDF producentow (datasheets)/   <- 9 plików .txt (te same co Dropbox)
02 - RYSUNKI obudowy (PNG)/
03 - SKRYPTY generatorow (PY)/
04 - ARCHIWUM materialy zrodlowe/
+ te same 23 pliki .md/.pdf/.txt/.png w korzeniu
```

Drive ma **2 pliki więcej** niż Dropbox: `netlist_TIA.kicad_net` i
`LAYOUT_PCB_TIA.md` — ale oba są też w Dropboxie, tylko z inną datą.

---

## 4. ❌ CZY TO JEST LUSTRO? NIE.

Porównałem **rozmiary plików** Dropbox (wer. 8) z repo (13.12):

| Plik | Dropbox | Repo | Różnica |
|---|---|---|---|
| `PLAN_BUDOWY.md` | 17 856 | **18 485** | **+629 B** |
| `00_KARTA_KATALOGOWA...pdf` | 89 020 | 89 339 | +319 B |
| `04_ODPOWIEDZ_NA_AUDYT.pdf` | 71 886 | 72 052 | +166 B |
| `03_BILANS_DOKLADNOSCI.pdf` | 83 796 | 83 878 | +82 B |
| `02_AUDYT_i_SYMULACJA...pdf` | 307 966 | 308 017 | +51 B |
| 13 pozostałych | — | — | **identyczne** ✅ |

**13 identycznych, 5 różnych, 0 brakujących.**

Rozbieżność `PLAN_BUDOWY.md` (+629 B) jest istotna: to ten plik, w którym
jest **§32 — bilans SNR policzony dla 100 mA** i **§117 — rezystor 36 Ω**.
Czyli wersja w chmurze jest **starsza** i nie zawiera poprawek z 13.12.

### Czego w chmurach NIE MA (a jest w repo)

| Co | Gdzie w repo |
|---|---|
| **8 PDF not producentów** | `datasheety/` |
| **`nir_tia_pcb/`** — design.py, 3× .kicad_pcb, 49 raportów, gerbery, footprinty | `nir_tia_pcb/` (13 MB) |
| **`STAN_PROJEKTU_2026-12-13.md`** | nowy dokument zbiorczy |
| **`SPROSTOWANIE_920nm...md`** | wycofanie mojego błędu |
| **43 pliki .md** robocze z 13.12 | `dokumentacja/` |
| **`AUDYT_DATASHEETOW_BOM`, `AUDYT_LICZB`, `WERYFIKACJA_*`** | `dokumentacja/` |

### Czego w repo NIE MA (a jest w chmurach)

| Co | Uwaga |
|---|---|
| `CZYTAJ_MNIE.txt` (12 401 B) | ⚠️ `design.py` cytuje `CZYTAJ_MNIE_dropbox.txt:117` jako źródło „30 Ω / 41,7 mA" — **plik nie istnieje w repo** |
| `LINKI_do_zrodel.txt` | lista 6 URL-i do not PDF |
| `netlist_TIA.kicad_net` (17 147 B) | stary netlist 49 komponentów |
| `symulacja_wyniki_pelny_wydruk.txt` | wyniki Monte Carlo |
| 3× `wykres_*.png` | wykresy do dokumentów |
| `40 CZYTAJ_TO.md` / `README` w folderach | opisy |

---

## 5. WNIOSEK

**Lustro jest zepsute w obie strony.**

- **git → chmury:** nie wysłano 6 dni pracy (13.12), w tym 8 PDF, całego
  `nir_tia_pcb/` i wszystkich audytów.
- **chmury → git:** nie wciągnięto `CZYTAJ_MNIE.txt` (na który powołuje się
  `design.py`), netlisty i wykresów.

Deklaracja w `.gitignore` mówi „zmiana w jednym wymaga zmiany w pozostałych"
— w praktyce od 8.12 nikt tego nie robił.

### Do zrobienia (do decyzji użytkownika)

1. **Wgrać do chmur** 8 PDF + `STAN_PROJEKTU` + `SPROSTOWANIE_920nm` +
   `nir_tia_pcb/` (13 MB) — przez `upload_file` z workspace.
2. **Wciągnąć z chmur** `CZYTAJ_MNIE.txt` i `netlist_TIA.kicad_net` —
   pierwszy jest cytowany przez kod, więc jego brak to luka dowodowa.
3. **Ujednolicić nazwę folderu** — „wer. 8" w chmurze vs 13.12 w repo.
   Numer wersji w nazwie folderu to źródło tego rozjazdu.
4. **Dodać `_fwstub/` i `generuj_raport_punkt1.py`** do repo.

**Nie wykonałem żadnego z tych kroków** — wgrywanie do chmur i zmiana
struktury to operacje na danych użytkownika, wymagają zgody.
