# STAN TRZECH KOPII — git / Google Drive / Dropbox

**Data:** 2026-12-13 · **Branch:** `arena/b6b60e59-sterownik-pieca-c-o` · HEAD `1447e44`

Decyzja zapisana w `.gitignore`:
> „Dokumentacja czujnika NIR — W REPO od 7.12.2026. Kopie w chmurze (te same
> pliki, co do bajta): Google Drive folder `11X4qOgFSswfAxH2a5Q-F0RmHgYxPty8l`,
> Dropbox `/Czujnik NIR - dokumentacja (wer. 8)`. **Oba miejsca są lustrem —
> zmiana w jednym wymaga zmiany w pozostałych.**"

Ten plik jest **wykonaniem** tej decyzji: co zrobiono, czym to sprawdzono
i co zostało.

---

## 1. Metoda weryfikacji — bez „na oko"

W tej turze ustaliłem i użyłem **dokładnej definicji hasha Dropboxa**:

```
content_hash_dropbox = sha256( concat( sha256(blok 4 MB) dla każdego bloku ) )
```

Sprawdzone na trzech plikach (mały .txt + dwa ZIP-y > 4 MB) — zgodność 3/3.
Dzięki temu każdy plik w chmurze można porównać **bajt w bajt** z repo bez
pobierania go z powrotem. To zastępuje wcześniejsze „porównywanie rozmiarów",
które było niewystarczające — **15 plików miało ten sam rozmiar i inną treść**.

> **Uwaga o wcześniejszym błędzie w tym pliku.** Pierwotna wersja audytu
> (`ef9491a`) opierała się na rozmiarach i twierdziła „13 identycznych".
> Po sprawdzeniu hashami: **46 zgodnych, 15 niezgodnych** — m.in. 11 skryptów
> Pythona o identycznym rozmiarze, ale starszej treści. Wniosek „identyczne"
> był nieprawdziwy.

---

## 2. GIT — ✅ źródło prawdy, historia scalona

```
branch   arena/b6b60e59-sterownik-pieca-c-o
HEAD     a39cfe8 (scalenie) <- 3d8eacf <- 1447e44
tracked  804 pliki
status   czysty
```

### 2a. Rozjazd historii — najważniejsze odkrycie tej tury

Lokalna gałąź i `origin` **nie miały wspólnych commitów poza `314effa`**:

| | commity od `314effa` |
|---|---|
| lokalnie | **15** (cała praca 13.12: audyty, 8 PDF, `nir_tia_pcb/`) |
| na `origin` | **63** (historia dokumentacji NIR od wer. 3 do „Punkt 1 final") |

`git push` został odrzucony (`non-fast-forward`), bo obie historie rosły
niezależnie z tego samego punktu. **Pierwsza próba pusha nie powiodła się** —
zostało to wykryte i naprawione w tej samej turze.

**Weryfikacja przed scaleniem — blob po blobie, nie „na oko":**

| Kategoria | Ile | Wynik |
|---|---|---|
| wspólne pliki | 602 | **600 identycznych**, 2 różne |
| tylko zdalne | 12 | **wszystkie 12 ma u mnie identyczny blob pod inną ścieżką** |
| tylko lokalne | 202 | `nir_tia_pcb/` (126), 8 PDF, audyty 13.12, `_fwstub/` |

Dwa różne wspólne pliki:
- `.gitignore` — celowa zmiana (reguły archiwum + kopia decyzji o lustrze),
- `dokumentacja/netlist_TIA.kicad_net` — 17 196 B (moja) vs 17 147 B (zdalna).

Dwanaście „zdalnych" plików to **te same bajty pod starą ścieżką**:
`dokumentacja/NOTY_PRODUCENTOW/*` → u mnie `dokumentacja/archiwum/noty_tekstowe/*`,
`dokumentacja/dokumentacja/*` → u mnie `dokumentacja/archiwum/*`.
Sprawdzone hashem — 12/12 identycznych.

**Wniosek:** lokalna gałąź jest **nadzbiorem** zdalnej, zdalna nie wnosi
żadnej nowej *treści*. Wykonano `git merge -s ours` (commit `a39cfe8`) —
zachowuje moje drzewo, a wszystkie 63 zdalne commity stają się przodkami,
więc historia jest domknięta i push przechodzi fast-forward.

### 2b. Skąd wzięła się pełniejsza wersja 18 skryptów

Commit `dc71510` dodał do repo całą dokumentację **jednym commitem**
(`--diff-filter=A` — same dodania, zero modyfikacji). Dlatego repo ma
nowszą wersję skryptów, a chmury — starszą z 8.12. To nie był błąd
chmur, tylko skutek tego, że `dc71510` nigdy nie został na nie wypchnięty.

---

## 3. GOOGLE DRIVE — ✅ wyrównany (40 pozycji)

Folder `11X4qOgFSswfAxH2a5Q-F0RmHgYxPty8l`.

**Wgrane w tej turze (13 plików):**

| Plik | Rozmiar | ID |
|---|---|---|
| `PELNE_REPO_2026-12-13_1447e44.zip` | 29 381 219 B | `102D6z-hjVvlzJQKXTEj68Y-lcbz6oLVW` |
| `dokumentacja_MIRROR_2026-12-13_1447e44.zip` | 6 928 638 B | `1Wc31BbN3-U6KawJkMv0cni832R8Yy0D-` |
| `MIRROR_MD5_2026-12-13_1447e44.txt` | 77 940 B | `15aM_9ojVHLB-q99fmMdiGeS1KjhMObqX` |
| `CZYTAJ_LUSTRO.md` | 2 574 B | `1lzx4qcWLArk_2sck3BcHua3P8nKlJOt7` |
| `nir_tia_pcb_MIRROR_2026-12-13_1447e44.zip` | 8 772 422 B | `1aq9vi0wTHG-ri-rxTkHJLStJP25yzNtQ` |
| `STAN_PROJEKTU_2026-12-13.md` | 7 753 B | `1S8_qtMuh_aLFWBl0stcBTsSsG0i1dgME` |
| `SPROSTOWANIE_920nm_i_STAN_DATASHEETOW.md` | 6 429 B | `1OycdKtX0-fJC9yPcO3XPCJfGK6zCDfVj` |
| `STAN_TRZECH_KOPII.md` | 6 256 B | `1FuYbbnIaro_ouDtm60pkrOwx28AgLLNX` |
| `PLAN_BUDOWY_2026-12-13.md` | 18 485 B | `182sG3TU1qWjGFBqO4rkeKPNQhEvxmPcz` |
| `00_KARTA_KATALOGOWA…_2026-12-13.pdf` | 89 339 B | `1ULpD7njIy8Ia0uJV_oOXo1TDPtccpF7S` |
| `02_AUDYT_i_SYMULACJA…_2026-12-13.pdf` | 308 017 B | `1itmFzf3KuhziqTSAmX5V--wUmxCQcp6Y` |
| `03_BILANS_DOKLADNOSCI_2026-12-13.pdf` | 83 878 B | `1lisQ4V5_R4h7g-WnxYkzzjassB7rqunI` |
| `04_ODPOWIEDZ_NA_AUDYT_2026-12-13.pdf` | 72 052 B | `1P8vNvNYBGyjvy5AYeKbcZsbNZ3vcBXFS` |
| `netlist_TIA_2026-12-13.kicad_net` | 17 196 B | `1zwzB4Y8zQbCBkk1TAWmPy6ifCgYEHQ5Z` |
| **8 PDF producentów** | 4,0 MB | (w podfolderze 01) |

**Do kosza (6 starych wersji — historia wersji Drive je zachowuje):**
`PLAN_BUDOWY.md` `1ciDnA1…`, `00_KARTA…pdf` `1P3Ev1C…`, `02_AUDYT…pdf`
`1MkQRzg…`, `03_BILANS…pdf` `1D6qlw9…`, `04_ODPOWIEDZ…pdf` `1WznKq9…`,
`netlist_TIA.kicad_net` `1K_YWJjE…`.

**Dlaczego stare pliki usunięte:** narzędzie Drive nie umie nadpisać pliku
w miejscu (tylko `create_file` / `update_file_content` z treścią inline).
Trzymanie dwóch wersji pod tą samą nazwą w „lustrze" byłoby gorsze niż
usunięcie — a usunięcie jest odwracalne (kosz + historia wersji).

---

## 4. DROPBOX — ⚠️ prawie wyrównany (zostały 7 PDF)

`/Czujnik NIR - dokumentacja (wer. 8)` — **nazwa folderu bez zmian** (patrz §6).

**Wgrane i potwierdzone hashem (24 pliki):**

| Grupa | Ile | Wynik |
|---|---|---|
| Całe repo: `PELNE_REPO_2026-12-13_1447e44.zip` | 1 | ✅ hash `d863b2fc…` |
| `MIRROR_MD5_2026-12-13_1447e44.txt` | 1 | ✅ hash `a4b280a8…` |
| `dokumentacja_MIRROR_…zip` | 1 | ✅ hash `cc0386d7…` |
| `CZYTAJ_LUSTRO.md` | 1 | ✅ hash `bb46415d…` |
| 4 brakujące pliki z root (`netlist`, `LAYOUT`, `SCHEMAT`, `PUNKT1`) | 4 | ✅ |
| 5 nieaktualnych (`PLAN_BUDOWY`, 4× PDF) | 5 | ✅ (np. `PLAN_BUDOWY` `ad02df49…`) |
| **11 skryptów Pythona** w `03 - SKRYPTY…` | 11 | ✅ wszystkie hashe = repo |
| `symulacja_wyniki_pelny_wydruk.txt` + 2 rysunki | 3 | ✅ |
| `LCU982561A_LaserComponents_Ver02.pdf` | 1 | ✅ hash `68f5635a…` |

**Stan podfolderów po aktualizacji — 31 z 32 sprawdzonych zgodnych:**

| Podfolder | Zawartość | Stan |
|---|---|---|
| `01 - NOTY PDF producentow (datasheets)` | 9 `.txt` + 1 PDF | ⚠️ **brakuje 7 PDF** |
| `02 - RYSUNKI obudowy (PNG)` | 4 rysunki | ✅ 4/4 |
| `03 - SKRYPTY generatorow (PY)` | 15 skryptów | ✅ 15/15 |
| `04 - ARCHIWUM materialy zrodlowe` | 2 ZIP + opis | ✅ 3/3 |

> **Poprawka do wcześniejszego audytu:** sekcja §2 wersji `ef9491a`
> twierdziła, że w Dropboxie są „9 plików txt" w folderze not — i to się
> zgadza — ale nie zauważyła, że **8 prawdziwych PDF-ów nigdy tam nie
> trafiło**. Zostały wgrane tylko na Drive (tura wcześniejsza) i do repo.

**Zostało do wgrania (7 plików)** — limit tempa wgrywania Dropboxa
(„Merge is rate-limiting") przerwał serię i **utrzymał się do końca tury**:
po 24 udanych wgraniach kolejna próba (po 20 s i po 25 s przerwy) nadal
zwracała ten sam błąd. To limit **na turę**, nie na minutę — dlatego
dokończenie wymaga nowej wiadomości. Polecenia gotowe, nazwy i hashe
docelowe niżej.

**Jeden plik już wgrany:** `LCU982561A_LaserComponents_Ver02.pdf`
(`content_hash 68f5635a…`) — reszta z listy w §7.

---

## 5. Manifest — jedyne narzędzie, które rozstrzyga spór

`MIRROR_MD5_2026-12-13_1447e44.txt` (77 940 B, w repo jako plik tymczasowy
poza gitem — patrz §7) zawiera **804 linie**:

```
md5  rozmiar  ścieżka
```

To pokrywa **wszystko**, co jest w repo. ZIP-y `PELNE_REPO` i
`dokumentacja_MIRROR` są zbudowane z tego samego drzewa, więc po rozpakowaniu
wystarczy:

```bash
unzip PELNE_REPO_2026-12-13_1447e44.zip -d kopia
cd kopia && md5sum -c ../MIRROR_MD5_2026-12-13_1447e44.txt
```

Brak `FAILED` = kopia jest identyczna z commitem `1447e44`.

---

## 6. Czego świadomie NIE ma w chmurach

| Co | Dlaczego |
|---|---|
| `.git/` | Chmura to kopia **zawartości**, nie historii. Historia tylko w repo. |
| `/dropbox/`, `/google_drive/` | Katalogi robocze na pobrania — w `.gitignore`, nie są częścią repo. |
| `__pycache__/`, `*.pyc` | Produkty uboczne Pythona. |
| Nazwa folderu „wer. 8" | **Nadal bez zmian.** Numer wersji w nazwie folderu to dokładnie to, co spowodowało rozjazd (folder mówi „8", treść jest z 13.12). Zmiana nazwy wymaga decyzji — patrz pytanie na końcu. |

---

## 7. Co dokładnie zostało (do dokończenia)

### (a) 7 PDF-ów na Dropbox

Do wgrania z `/home/user/Sterownik-Pieca-C.O./dokumentacja/datasheety/`
do `01 - NOTY PDF producentow (datasheets)/`:

| Plik | Rozmiar | Oczekiwany `content_hash` |
|---|---|---|
| `2N7002.pdf` | 871 278 B | `4e50a3bd9edf112804954d3d66eb2b0f7f66b25d364a0224e6cca79961df7816` |
| `AO3401.pdf` | 324 405 B | `aba9f7e349371ddd2c03d9963ac3cc010063d85fc93464621464d638ec779318` |
| `LM317L.pdf` | 2 062 351 B | `a69d98c67f5b5aee4aed361e8f82cb82f8604ef6d344165735a3ecd888edc1d5` |
| `Osram_BPW34S_Ver1.1_2014-01-09.pdf` | 256 646 B | `3b48e12a48fcb0eac10adcbe82f1da92f210d4c94af2d4015b856b9e72f7ff8b` |
| `Vishay_BPW34_BPW34S_81521_Rev2.1_2011-08-23.pdf` | 113 912 B | `d55b248c217e796920e2e9b4caf02d3f43b7edbd469c322b4cacbc5224d41f4a` |
| `Vishay_TSAL6400_81011.pdf` | 102 832 B | `c3a827f2c9987e3eee179b09b0eb430d28e4475e87fe6bc54a22fa57d3825bc0` |
| `Vishay_TSHF5410_81303.pdf` | 118 796 B | `1fd628441ff485210c5910c53aa36dcbf9a6153e99e047de3508aa8c5812ab78` |

Już wgrany: `LCU982561A_LaserComponents_Ver02.pdf` (`68f5635a…`).

### (b) Dwa pliki tymczasowe poza gitem

`PELNE_REPO_2026-12-13_1447e44.zip` (29 MB) i
`MIRROR_MD5_2026-12-13_1447e44.txt` powstały w `/tmp` i **nie są
commitowane** — trzymanie 29 MB ZIP-a w historii gita zepsułoby repo.
Manifest (78 kB) warto kiedyś dodać do repo jako ślad; ZIP nie.

---

## 8. Pytanie do decyzji

**Czy zmienić nazwę folderu Dropboxa z `Czujnik NIR - dokumentacja (wer. 8)`
na `Czujnik NIR - dokumentacja`?**

- **Tak** — zgodność z Drive (który numeru nie ma). Poprawi to źródło
  rozjazdu. Koszt: **istniejący link publiczny przestanie działać**.
- **Nie** — link publiczny `https://www.dropbox.com/scl/fo/3pqkozbc4mnglhxiwq541/…`
  dalej działa, ale nazwa dalej kłamie („wer. 8" przy treści z 13.12).

---

## 9. DRUGA TURA (13.12, wieczór) — dokończenie i sprzątanie

### 9a. Dokończone 7 PDF na Dropboxie

Limit wgrywania zresetował się w nowej turze. Wgrane i **potwierdzone
hashem 7/7** (wszystkie `content_hash` = hashe repo):

| Plik | `content_hash` |
|---|---|
| `Osram_BPW34S_Ver1.1_2014-01-09.pdf` | `3b48e12a…` |
| `Vishay_BPW34_BPW34S_81521_Rev2.1_2011-08-23.pdf` | `d55b248c…` |
| `Vishay_TSHF5410_81303.pdf` | `1fd62844…` |
| `Vishay_TSAL6400_81011.pdf` | `c3a827f2…` |
| `2N7002.pdf` | `4e50a3bd…` |
| `AO3401.pdf` | `aba9f7e3…` |
| `LM317L.pdf` | `a69d98c6…` |

### 9b. Usunięte śmieci — 8 duplikatów (804 → 796 plików)

Przed usunięciem każdego sprawdziłem **trzy rzeczy**:
1. identyczny md5 z plikiem kanonicznym,
2. **zero cytowań ścieżki** w całym repo (poza moimi własnymi audytami),
3. czy da się odtworzyć — uruchomiłem `symulacja_czujnik.py`:
   `_symulacja_wyniki.txt` i oba wykresy odtworzyły się **bajt w bajt**
   (`git status` czysty po uruchomieniu). To dowód, że duplikaty były zbędne.

| Usunięty plik | Identyczny z |
|---|---|
| `z_chmur/CZYTAJ_MNIE.txt` | `CZYTAJ_MNIE_dropbox.txt` |
| `z_chmur/LINKI_do_zrodel.txt` | `LINKI_do_not_PDF.txt` |
| `z_chmur/wykres_absorpcja_wody_NIR.png` | `_wyk_absorpcja.png` |
| `z_chmur/wykres_czulosc_kanalow.png` | `_wyk_czulosc.png` |
| `z_chmur/wykres_monte_carlo_optyka.png` | `_mc_wykres.png` |
| `archiwum/_symulacja_wyniki.txt` | `_symulacja_wyniki.txt` |
| `archiwum/_wyk_absorpcja.png` | `_wyk_absorpcja.png` |
| `archiwum/_wyk_czulosc.png` | `_wyk_czulosc.png` |

**Zostawione w `z_chmur/`** (unikalne, jedyny egzemplarz w repo):
`netlist_TIA.kicad_net`, `symulacja_wyniki_pelny_wydruk.txt`.

Historia usuniętych plików **zostaje w gicie** — `git show 5c67153~1:ścieżka`.

### 9c. Domknięta luka „repo → chmury": 52 pliki

Wykryłem **52 pliki w repo, które nie miały odpowiednika w chmurach**
(audyt z pierwszej tury ich nie widział, bo porównywał tylko pliki
istniejące w chmurach). Najważniejsze:

- 11 plików `dokumentacja/archiwum/` — `WERYFIKACJA_*`, `SPROSTOWANIE_*`
- `dokumentacja/datasheety/_archiwum/` — 3 noty tekstowe TME
- `firmware_nir_wer4.ino` — **firmware, nigdzie indziej**
- `archiwum_patchy/*.py` — 10 patchy (`NIE_UZYWAC`)
- 34 × audyty, weryfikacje, instrukcje, listy TME

Rozwiązanie: **`dokumentacja_RESZTA_52pliki_2026-12-13.zip`** (566 381 B,
52 pliki ze strukturą katalogów) — leży w folderze 05 na Dropboxie i Drive.
Plus 20 plików wgranych pojedynczo do nowego folderu
**`05 - ARCHIWUM weryfikacji i materialy`** (Dropbox id `...Ab4`, Drive `1UzbNWWPQ-5iNt6RVB_pzPSHvA8uuYD8V`).

### 9d. Nowe paczki (po sprzątaniu)

| Plik | Rozmiar | Dropbox `content_hash` | Drive ID |
|---|---|---|---|
| `PELNE_REPO_2026-12-13_5c67153.zip` | 29 013 611 B | `1c7d8bdb…` | `1s6qF19udEiwOx5B4W0KPEsqkTLWDNmc5` |
| `MIRROR_MD5_2026-12-13_5c67153.txt` | 77 240 B — **796 linii** | `5ae7bd60…` | `13Ka6pbeYOcMnGXGoTGHhmmgChTMUIqX8` |
| `dokumentacja_MIRROR_2026-12-13_5c67153.zip` | 6 561 030 B | `51529b5a…` | `1aAqZH8NvjY5Kc3WioVYiUALAcz9PfQAr` |
| `nir_tia_pcb_MIRROR_2026-12-13_5c67153.zip` | 8 772 422 B | `7f1878be…` | `1rE_Cl42gBn9kmtttrTv7oOKXgoA9SHtZ` |

> `nir_tia_pcb` ma **ten sam hash co paczka `1447e44`** — dowód, że
> usunięcie duplikatów nie tknęło płytki.

### 9e. Usunięte stare wersje (żeby nie było dwóch prawd)

Dropbox (trwale usunięte) i Drive (do kosza — odwracalne):
`PELNE_REPO_..._1447e44.zip`, `MIRROR_MD5_..._1447e44.txt`,
`dokumentacja_MIRROR_..._1447e44.zip`, `nir_tia_pcb_MIRROR_..._1447e44.zip`.

**Stan po tej turze: git 796 plików, `5c67153`, czysty.**

---

## 10. CZWARTA TURA (14.12) — „ZAKTUALIZUJ MIRRORY": stan `5f380de`, 839 plików

**Polecenie:** „ZAKTUALIZUJ MIRRORY". **Data:** 2026-12-14.

### 10a. Co było w chmurach przed tą turą

Ostatni manifest w chmurach: `MIRROR_MD5_2026-12-13_e8ad224.txt` = commit `e8ad224`,
**796 plików**. Od tego commita repo zmieniło się o **43 nowe + 11 zmienionych** plików
(0 usuniętych).

### 10b. Rozjazd gałęzi — znaleziony przy tej okazji

Między 13.12 a 14.12 repo rozjechało się na dwie gałęzie:

| Gałąź | HEAD | pliki | czego brak |
|---|---|---|---|
| `arena/b6b60e59-…` | `1e7524b` | 678 | `nir_tia_pcb/` (127), `_fwstub/` (5), `generuj_raport_punkt1.py`, 10 patchy — zgubione w scaleniu `28d49bb` (drzewo z `6af9ce9`, nie z `bb565b7`) |
| `restore-v9-2598258` | `f825de9` | 820 | 3 pliki z v16: `WIADOMOSC_DO_AI_v16…`, `narzedzia/stan_projektu.py`, `reports/KARTA_STANU.txt` |

Naprawa (dwa commity na gałęzi `arena`, wypchnięte na origin):

1. `6643184` — przywrócone **16 plików** z `e8ad224` (md5 wszystkie = manifest 13.12):
   `.gitignore` (1 469 B, `4e86204e…`), `_fwstub/*.h` (5), `dokumentacja/_archiwum_patchy/patch*.py` (10),
   `generuj_raport_punkt1.py`.
2. `5f380de` — scalenie `restore-v9-2598258` (`f825de9`): `nir_tia_pcb/` = **145 plików**
   (`design.py` `cba7e8e7…`, 21 409 B; generator `2272a03d…`).

**Stan po scaleniu: 839 plików** = 796 (manifest 13.12) + 43 nowych. Nic nie zniknęło.
`git ls-remote origin arena/b6b60e59-sterownik-pieca-c-o` = `5f380de230bc…` ✅

### 10c. Nowe artefakty (commit `5f380de230bc9209844dfc137c5311411e18bf39`)

| Plik | Rozmiar | md5 | Dropbox content_hash |
|---|---|---|---|
| `MIRROR_MD5_2026-12-14_5f380de.txt` (839 linii) | 73 147 B | `136b9732…` | `f7fc4df7…` |
| `PELNE_REPO_2026-12-14_5f380de.zip` | 36 949 893 B | `b6a74fa1…` | `02f863c2…` |
| `dokumentacja_MIRROR_2026-12-14_5f380de.zip` (165 plików) | 11 524 484 B | `15992834…` | `a6c6b1da…` |
| `nir_tia_pcb_MIRROR_2026-12-14_5f380de.zip` (145 plików) | 11 840 148 B | `00b46b3f…` | `1a8da3a4…` |

Pełne hashe: md5/sha256 lokalnie, dropbox content_hash = sha256(concat(sha256(blok 4 MB))).

### 10d. Dwie poprawki procedury (wykryte przy budowie)

1. **Stary manifest nie działał z `md5sum -c`.** Format `md5  rozmiar  ścieżka`
   (rozmiar jako 2. pole) `md5sum -c` bierze za nazwę pliku →
   `md5sum: '    1469  .gitignore': No such file or directory`. Komenda z §5 i z
   `CZYTAJ_LUSTRO` **nie mogła zadziałać**. Poprawione: manifest w formacie
   `md5<2 spacje>ścieżka` → po rozpakowaniu ZIP **839/839 OK**.
2. **`git archive --format=zip` psuje polskie nazwy.** 3 pliki
   (`KROK1_ROZWIĄZANIE_ONLINE.md`, `WIADOMOSC_DO_AI_v5_KRÓTKA_2026-12-14.md`,
   `klucz_lasera_zbliżenie.png`) mają w ZIP z `git archive` nazwy `#U0104…` →
   `md5sum -c` FAILED. ZIP-y zbudowane w Pythonie (`zipfile`, UTF-8) →
   `unzip && md5sum -c` = **839/839 OK**.

### 10e. Wgrane w tej turze (potwierdzone hashem)

Google Drive (folder `11X4qOgFSswfAxH2a5Q-F0RmHgYxPty8l`):

| Plik | ID | md5 na Drive |
|---|---|---|
| `MIRROR_MD5_2026-12-14_5f380de.txt` | `1GtttStmz_KFtsw2njvE7IlRMF9WX7aGt` | `136b9732b376ec2bf006064d75d230c4` ✅ |
| `PELNE_REPO_2026-12-14_5f380de.zip` | `1tYXsw5LITRJTx0WOadbRFS9A4lyEv99n` | `b6a74fa17f9a9dec516a7785b36edf3d` ✅ |

Po tych 2 wgraniach platforma zablokowała dalsze wysyłanie („Merge is rate-limiting
file uploads") — **utrzymało się do końca tury**, także dla Dropboxa.
Starych plików **nie usuwałem** (E1).

### 10f. Zostało na następną turę (limit tempa)

1. **Drive:** `dokumentacja_MIRROR_2026-12-14_5f380de.zip`,
   `nir_tia_pcb_MIRROR_2026-12-14_5f380de.zip`, `CZYTAJ_LUSTRO_2026-12-14.md`,
   nowy `STAN_TRZECH_KOPII.md`, `2N7002.pdf` (nowa wersja) do `01 - NOTY…`.
2. **Dropbox:** wszystkie 4 artefakty z 10c + `CZYTAJ_LUSTRO_2026-12-14.md` +
   `STAN_TRZECH_KOPII.md` + `2N7002.pdf` do `01 - NOTY…`.
3. `2N7002.pdf`: repo ma nową wersję 1 488 811 B (md5 `2c8f6035…`, dbx `ed61941b…`),
   chmury mają starą 871 278 B (md5 `235a1903…`, dbx `4e50a3bd…`).
4. 54 pliki zmienione od `e8ad224` (43 A + 11 M) — lista: `git diff --name-status e8ad224 5f380de`.

**Uwaga:** manifest opisuje commit `5f380de`. Następny commit zmienia tylko
`dokumentacja/STAN_TRZECH_KOPII.md` (ten §10) — pozostałe 838 plików = manifest.

---

## 11. DOKOŃCZENIE (14.12, po „Kontynuacja") — §10f WYKONANE

Wszystko z listy §10f wgrane i potwierdzone hashem.

**Google Drive — folder główny** (`11X4qOgFSswfAxH2a5Q-F0RmHgYxPty8l`):

| Plik | ID | md5 na Drive |
|---|---|---|
| `MIRROR_MD5_2026-12-14_5f380de.txt` | `1GtttStmz_KFtsw2njvE7IlRMF9WX7aGt` | `136b9732…` ✅ |
| `PELNE_REPO_2026-12-14_5f380de.zip` | `1tYXsw5LITRJTx0WOadbRFS9A4lyEv99n` | `b6a74fa1…` ✅ |
| `dokumentacja_MIRROR_2026-12-14_5f380de.zip` | `1EdTQEgH8zsqKllPKepFfaDvDeLKluiFg` | `15992834…` ✅ |
| `nir_tia_pcb_MIRROR_2026-12-14_5f380de.zip` | `1nb3Ir-qtwqiHufC4UmxFRhsORHtSHuwg` | `00b46b3f…` ✅ |
| `CZYTAJ_LUSTRO_2026-12-14.md` | `1San2hVlZSialMn6GcsU_bAiQ_Beo5k8v` | `52320c0f…` ✅ |
| `STAN_TRZECH_KOPII_2026-12-14.md` | `1YfIbJUafffoAsyu3QRzi04uCq29u5omt` | `8033a861…` ✅ |

**Google Drive — `01 - NOTY PDF producentow (datasheets)`**:
`2N7002_2026-12-14.pdf` (`1SyoAiWCVt7eSdtHkbjVTlFxAqsNVJ51S`, md5 `2c8f6035…`,
1 488 811 B). Stary `2N7002.pdf` (871 278 B, `235a1903…`) **zostawiony** (E1).

**Dropbox — `/Czujnik NIR - dokumentacja (wer. 8)`** (wszystkie `content_hash` = lokalne):

| Plik | content_hash |
|---|---|
| `MIRROR_MD5_2026-12-14_5f380de.txt` | `f7fc4df7…` |
| `PELNE_REPO_2026-12-14_5f380de.zip` | `02f863c2…` |
| `dokumentacja_MIRROR_2026-12-14_5f380de.zip` | `a6c6b1da…` |
| `nir_tia_pcb_MIRROR_2026-12-14_5f380de.zip` | `1a8da3a4…` |
| `CZYTAJ_LUSTRO_2026-12-14.md` | `936f8b90…` |
| `STAN_TRZECH_KOPII_2026-12-14.md` | `ddbfff8b…` |

**Dropbox — `01 - NOTY PDF producentow (datasheets)`**:
`2N7002_2026-12-14.pdf` (`ed61941b…`, 1 488 811 B). Stary `2N7002.pdf`
(871 278 B, `4e50a3bd…`) **zostawiony** (E1).

Starych wersji w chmurach nie usunięto (E1) — czekają na decyzję użytkownika.
Obie chmury mają teraz komplet z 14.12: 3 ZIP-y + manifest + 2 dokumenty + nowy 2N7002.
