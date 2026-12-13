# Weryfikacja `610bff1` + bundle v18 + PDF v3

**Data:** 13.12.2026 · **Branch:** `arena/b6b60e59-sterownik-pieca-c-o`
**Źródła:** bundle `nir_tia_pcb_bundle_v18_610bff1.bundle` (36 299 711 B, id `1xrYZZk9_K5PeaKDexgnhaB_F3FPq-bsT`),
`STEROWNIK_LASERA_propozycja_v3.pdf` (2 775 750 B, id `1_h3uYD3TiVYBkze4cNdE1pO2SsueMdv4`),
`PROPOZYCJA_sterownik.md` na `610bff1`, `tools/design.py` na `610bff1`, nota LCU982561A Ver. 02.

---

## 0. Wycofuję własny błąd — Q3

W poprzedniej recenzji napisałem: *„GPIO19 → 100 Ω → bramka Q3; Q3: dren → brama Q2 / EN U4;
źródło → GND"*.

**To było błędne i autor ma rację, że to wyłapał.** Q3 to NMOS: GPIO19 = HIGH → Q3 przewodzi
→ dren **zwiera bramkę Q2 do masy** → laser **WYŁĄCZONY**. Przy resecie GPIO19 = Z, R16 trzyma
bramkę Q3 na masie → Q3 zamknięty → dren **wisi w powietrzu** → bramka Q2 nieokreślona.
Odwrotna polaryzacja i nieokreślony stan przy rozruchu — dokładnie to, czego naprawiamy.

**Rozwiązanie z v3 jest poprawne** i lepsze od mojego: Q3 odcina **odniesienie 1,2475 V**,
nie wyjście wzmacniacza. Zgadzam się w całości.

---

## 1. Co sprawdzone i potwierdzone

### 1.1 Zgodność plików — wszystko co do bajtu

```
bundle na Drive          = 36 299 711 B   = zgłoszone                        ✅
bundle verify            = "The bundle records a complete history."         ✅
HEAD                     = 610bff1a11542b973ba7b24fa38011100f9081ef         ✅
md5 PDF v3               = 5150ee77910f4fd662c4c7036ada3021   (zgłoszone)    ✅
md5 PROPOZYCJA_sterownik  = 31798467dddb919f322af0ee17e7ce92   (zgłoszone)    ✅
md5 płytki na HEAD       = 2d12ac47b8e2094cfcd63983ffb554cc   (bez zmian)    ✅
```

### 1.2 Warstwa tekstowa — działa

```
str1: 3063 zn.   str2: 2710 zn.   str3: 1807 zn.
str4: 2301 zn.   str5: 2107 zn.   str6: 2052 zn.
metadata: D:20261210120000+01'00'
```

`extract_text()` zwraca treść — weryfikacja bez renderowania do PNG. Metadata zgodna z treścią
(2026-12-10). **Dobra zmiana.**

### 1.3 Klucz Q3 — rysunek poprawny

Strona 2, pkt 2 — sprawdzone na obrazie w 300 dpi:

```
TL431 → 1 kΩ → węzeł 1,2475 V → Q3 (dren) → U4A "+"
               1 kΩ → GND                      100 kΩ → GND
```

Q3 **szeregowo w torze odniesienia**, źródło → GND, dren → wejście „+" U4, drugi 100 kΩ jako
pull-down. Tabela stanów (`HIGH → otwarty → 1,2475 V → świeci`) jest **zgodna z rysunkiem**.
Elektrycznie poprawnie.

### 1.4 Obliczenie błędu od obciążenia — poprawne

```
Thevenin dzielnika: 1,2475 V / 500 Ω
obciążenie 100 kΩ:  1,2475 × 100k/100,5k = 1,2413 V
1,2413 / 30 Ω = 41,38 mA   vs   41,58 mA   →   −0,20 mA (−0,5 %)
```

Zgadza się. I dobrze, że jest to jawnie policzone, a nie przemilczane.

### 1.5 Pozostałe — naprawione

| Element | Status |
|---|---|
| „Wolne wejście ADC" usunięte, 4 realne opcje (a)–(d) | ✅ `str4`, poprawnie |
| ADS1115 4/4 zajęte, wypisane U3.7–U3.10 | ✅ zgodne z `design.py` |
| Pinout PD jako warunek (3 vs 4 końcówki, wspólna katoda) | ✅ `str4` |
| Pytanie 5 rozszerzone o pinout | ✅ `str6` |
| 1N4148 antyrównolegle | ✅ `str3`, `str4` |
| TL431 1 kΩ/1 kΩ, Ika 1,25 mA | ✅ `str4` |
| Vop 25 mW = 1,8–2,3 V | ✅ `str3` |
| 386 mW ≈ 12 V, VCC5 nie do podniesienia | ✅ `str3` |
| 3a — przełożenie sieci, „NOWA NETLISTA" | ✅ `str5` |

---

## 2. 🔴 KRYTYCZNE: interlock K1 wypada z toru lasera w wariantach 1 i 2

To najpoważniejsza rzecz w tej wersji i **nikt jej dotąd nie podniósł**.

### Stan obecny — sprawdzony w `design.py`

```
# PRZEKAŹNIK K1 — pinout sprawdzony w bibliotece KiCad 9.0.2
#   pady 2 i 5 — CEWKA
#   pad 1 — COM ; pad 3 — NO ; pad 4 — NC
#   VCC5 -> K1.2 [cewka] K1.5 -> INTERLOCK_LOOP -> S1.1 ... S2.2 -> GND
#   Styk: LASER_RET (X6.2) -> K1.1 [COM]; K1.3 [NO] -> GND.
#   Czyli powrót lasera jest uziemiony TYLKO gdy cewka jest zasilona

"LASER_RET": ["X6.2", "K1.1"]
"GND": [..., "K1.3", ...]
```

**Styk K1 jest w torze POWROTU lasera (`X6.2 → K1.1 COM → K1.3 NO → GND`), nie w zasilaniu.**
Cewka jest zasilana przez `S1`/`S2` (styki N.C., czyli klapka/kubek). Otwarcie klapki → cewka
bez zasilania → styk K1 się rozwiera → **powrót lasera odcięty**.

### Co robią warianty 1 i 2

**Wariant 1** (`str3`): `… → laser → katoda (dół) → GND`
**Wariant 2** (`str4`): `+5 V → laser → Q2 → R_sense 30 Ω → GND`

W **obu** katoda lasera idzie **prosto do GND**. `X6.2 → K1.1 → K1.3` **nie występuje**.
Styk K1 zostaje wiszący.

### Skutek

| | Teraz (3b) | Wariant 1 / 2 |
|---|---|---|
| Tor prądu lasera | przez styk K1 | **omija K1** |
| Otwarcie klapki | powrót odcięty **sprzętowo** | **nic się nie dzieje** |
| Kto wyłącza laser | przekaźnik | tylko firmware (GPIO19) |

W `PLAN_BUDOWY.md:90-93` jest wprost: *„Interlock lasera musi być sprzętowy… Przy zawieszeniu
firmware'u laser zostaje włączony"*. Warianty 1 i 2 **usuwają dokładnie to zabezpieczenie**,
a dokument tego nie odnotowuje.

**W całym PDF v3 nie ma ani jednego słowa „interlock", „klapka", „pokrywa"** — sprawdzone
`grep` po wszystkich 6 stronach, 0 trafień. To luka, nie przeoczenie redakcyjne: wybór wariantu 2
bez tego jest nie do przyjęcia dla klasy 3B.

### Poprawka

Styk K1 musi zostać **w szeregu z prądem lasera**. Najprościej: katoda lasera nie idzie do GND,
tylko przez złącze do K1:

```
wariant 1:  LM317 OUT → R_set → ADJ → anoda lasera ; katoda → X6.x → K1.1 COM → K1.3 NO → GND
wariant 2:  +5 V → laser → Q2 dren ; Q2 źródło → R_sense → X6.x → K1.1 COM → K1.3 NO → GND
```

To wymaga X6 **4-pinowego** (anoda, katoda/powrót, monitor PD ×2) — czyli dokładnie tego,
co dokument już przewiduje. Trzeba tylko jawnie napisać, że **jedna z tych par idzie przez K1**,
a nie wprost do masy.

---

## 3. 🔴 „+5 V (po styku K1)" — nieprawda

`str3` i `str4`, pierwszy element schematu: **„+5 V (po styku K1)"**.

**K1 nie ma styku w torze +5 V.** Jego styk jest w powrocie (`K1.1` COM / `K1.3` NO → GND).
`+5 V` = `VCC5` jest szyną stałą, obecną zawsze po włączeniu zasilania.

Jeśli ktoś zbuduje wg tego opisu, będzie szukał styku K1 w zasilaniu i **nie znajdzie** —
albo podłączy się do cewki. Opis trzeba zmienić na **„+5 V (VCC5)"**, a interlock dopisać
osobno w powrocie (pkt 2).

---

## 4. 🔴 Brak analizy prądu załączania (inrush) w pętli

Pętla nie ma **soft-startu**. Scenariusz, który trzeba przeanalizować:

1. Klapka otwarta → cewka K1 bez zasilania → styk rozwiera powrót → prąd lasera = 0.
2. U4 pracuje. Wejście „+" = 1,2475 V. Sprzężenie zwrotne przez R_sense **nie ma sygnału**
   (prąd = 0). Wzmacniacz **nasyca się w kierunku maksymalnym** → bramka Q2 = ~5 V,
   Q2 w pełni otwarty. **Nikt tego nie ogranicza.**
3. Klapka zamyka się → cewka dostaje zasilanie → **styk K1 zwiera w chwilę później**.
4. W tej chwili na laserze pojawia się 5 V przez **całkowicie otwarty Q2 (Rds 1,6–5 Ω)**.
5. Prąd **nie jest ograniczony do 41,7 mA**, dopóki pętla się nie „obudzi".

Policzone:

| Rds(on) Q2 | Prąd udarowy | Moc na laserze | vs punkt pracy |
|---|---|---|---|
| 1,6 Ω (Vgs = 5 V) | **97,8 mA** | **70,3 mW** | 2,3× prąd, **2,9× moc** |
| 5 Ω (max) | 88,3 mA | 62,6 mW | 2,1× prąd, 2,6× moc |

Czas tranzytu styku przekaźnika to **5–10 ms** — pętla zdąży się ustabilizować, więc udar będzie
krótki. **Ale to trzeba policzyć i napisać, a nie zostawić do odkrycia na stanowisku.**
Klasa 3B, brak ograniczenia prądu w pierwszej milisekundzie.

Do rozważenia: kondensator na wejściu „+" (spowolnienie narastania), rezystor w bramce Q2
(już jest 100 Ω), albo — najprościej — **klucz Q3 zamykany dopiero po zamknięciu K1**,
żeby pętla startowała od zera, a nie z nasycenia.

**W PDF v3: 0 trafień na „soft-start", „windup", „nasycenie", „narastanie".** Temat nie istnieje.

---

## 5. 🟠 Q3 siedzi na węźle, który dokument sam nazywa czułym

`str4`, tabela wad: *„nowe miejsce i ścieżki (**wejście »−« czułe**)"*.

W v3 Q3 jest **szeregowo między dzielnikiem a wejściem „+" U4**. Czyli:

- `Q3.1` (dren) i `100 kΩ` pull-down wiszą **bezpośrednio na wejściu wzmacniacza**,
- pojemność dren–źródło Q3 (kilka pF) i pojemność dren–bramka (Ciss ~ 20–30 pF) leżą na tym węźle,
- prądy upływu Q3 (`Idss` ~ 1 µA przy 25 °C, **rośnie wykładniczo z temperaturą**) płyną
  przez 100 kΩ → **1 µA × 100 kΩ = 0,1 V błędu** przy 1,2475 V, czyli **8 %**.

To nie jest katastrofa (0,1 V na 30 Ω to 3,3 mA błędu, kompensowalne nastawą), ale **stoi
w sprzeczności z celem: węzeł ma trzymać 1,2475 V do ±0,5 %**, a dokument sam pisze, że
wejście jest czułe.

**Lepsze miejsce dla Q3: przed dzielnikiem**, np. między TL431 a rezystor 1 kΩ (odcięcie prądu
katody TL431) albo zwieranie katody TL431 do masy. Wtedy węzeł 1,2475 V zostaje **czysty**:
dzielnik dalej dzieli, a Q3 odcina źródło odniesienia. Wartości dzielnika bez zmian, błąd
od obciążenia znika (nie ma już 100 kΩ na wejściu).

Jeśli zostaje wersja z v3 — trzeba dodać do wad: **„upływ Q3 przez 100 kΩ to do 0,1 V błędu
odniesienia (8 %), do skompensowania nastawą"**.

---

## 6. 🟡 Argument o Q4 jest błędny

`str2`, pkt 2: *„spadek na Q4 dodatkowo zmniejsza i tak cienki zapas 1,45–1,95 V"*.

AO3401 przy 41,7 mA:

```
Rds(on) 60 mΩ  → spadek 2,50 mV, strata 0,10 mW
Rds(on) 85 mΩ  → spadek 3,54 mV, strata 0,15 mW
```

**2,5–3,5 mV to 0,6 % zapasu 1,45–1,95 V.** Argument jest nieistotny — nie tak się uzasadnia
wybór wariantu. Prawdziwy argument jest inny i mocniejszy: **+1 element, +1 punkt awarii
w torze zasilania lasera**, i to element, który przy zwarciu przepuszcza pełne 5 V na LM317
bez ograniczenia. To warto napisać zamiast 3 mV.

---

## 7. 🟡 Wybór wariantu zależy od odpowiedzi na pytanie 4 — a dokument tego nie łączy

Pytanie 4 brzmi: *„zasilanie lasera: 5 V z płytki, czy osobne 6–9 V?"*.

Ale rekomendacja wariantu 2 (`str6`) opiera się **wyłącznie na założeniu 5 V**:
*„LM317 przy 5 V ma zapas 1,45–1,95 V, czyli PONIŻEJ dropoutu — nie oddaję tego do produkcji"*.

**Jeśli odpowiedź brzmi „osobne 6–9 V", ten argument znika** — LM317 przy 9 V ma 5,45–5,95 V
zapasu, czyli z ogromnym marginesem, a wariant 1 jest **prostszy** (jeden układ, brak pętli,
brak problemu stabilności, brak nowego wzmacniacza U4).

Dokument powinien to powiedzieć wprost:

> Jeżeli zasilanie lasera będzie osobne 6–9 V → **wariant 1 staje się korzystniejszy**
> (mniej elementów, brak pętli do stabilizowania). Jeżeli 5 V z płytki → wariant 2.

Bez tego pytanie 4 i rekomendacja żyją w dwóch różnych światach.

---

## 8. 🟡 Drobne

| # | Sprawa |
|---|---|
| 1 | Liczba pinów X6 niespójna: `str2` „2 → 4 piny", `str3` „z 2 na 3–4 piny", `str5` „X6 2→4 piny". Ujednolicić na 4 (anoda, powrót, PD+, PD−) — 3 wystarczą tylko przy wspólnej katodzie PD. |
| 2 | Wariant 3b (EN aktywny niski) **zostawia interlock w torze** — bo X6.2 → K1 → GND. Warto to podkreślić: 3b jest jedynym wariantem, który **nie psuje** zabezpieczenia. To dodatkowy argument za 3b, oprócz „bez nowej rewizji płytki". |

---

## 9. Werdykt

| Element | Ocena |
|---|---|
| Zgodność bundle / PDF / MD / płytka | ✅ wszystkie md5 zgodne |
| Warstwa tekstowa PDF | ✅ działa, 1807–3063 zn. |
| Metadata 2026-12-10 | ✅ spójna z treścią |
| Klucz Q3 — koncepcja | ✅ poprawna, **lepsza od mojej propozycji** |
| Klucz Q3 — rysunek | ✅ zgodny z tabelą stanów |
| Błąd od obciążenia −0,5 % | ✅ poprawnie policzony i ujawniony |
| „Wolne wejście ADC" | ✅ usunięte, 4 realne opcje |
| Pinout PD jako warunek | ✅ dopisany |
| **Interlock K1 w wariantach 1/2** | 🔴 **wypada z toru — zabezpieczenie znika** |
| **„+5 V (po styku K1)"** | 🔴 **nieprawda — styk jest w powrocie** |
| **Inrush przy zamykaniu klapki** | 🔴 **brak analizy, do 2,9× punktu pracy** |
| Q3 na węźle czułym | 🟠 do 0,1 V błędu (8 %), lepiej przenieść przed dzielnik |
| Argument o Q4 | 🟡 3 mV to nie argument |
| Wariant 1 vs 2 a pytanie 4 | 🟡 brak powiązania |

**Nie daję „tak" na gerbery.** Wszystko z poprzedniej recenzji jest naprawione — klucz Q3 jest
poprawny i jest lepszy od tego, co sam zaproponowałem (i za mój błąd przepraszam).

Ale warianty 1 i 2 **wyprowadzają prąd lasera wprost do GND, omijając styk K1**. To usuwa
sprzętowy interlock, który `PLAN_BUDOWY.md:90-93` uznaje za obowiązkowy dla klasy 3B.
Do tego „+5 V (po styku K1)" jest nieprawdą, a udar prądowy przy zamykaniu klapki nie został
policzony (88–98 mA, ~70 mW, ~2,9× punkt pracy).

Trzy rzeczy do naprawy: **przywrócić K1 w torze prądu**, **poprawić opis zasilania**,
**dopisać analizę załączania**. Po tym — wariant 2 jest gotowy do rysowania, a wariant 3b
nadal pozostaje jedynym, który nie wymaga nowej rewizji płytki.

---

## 10. Stan plików

- `dokumentacja/WERYFIKACJA_610bff1.md` — ten raport
- `google_drive/nir_tia_pcb_bundle_v18_610bff1.bundle` — 36 299 711 B, HEAD `610bff1`, verify OK
- `google_drive/STEROWNIK_LASERA_propozycja_v3.pdf` — 2 775 750 B, 6 stron, md5 `5150ee77…`,
  **z warstwą tekstową**
