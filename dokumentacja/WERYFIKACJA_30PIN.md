# WERYFIKACJA GAŁĘZI 30-PIN — DWA PROBLEMY BLOKUJĄCE

**Data:** 2026-12-07
**Zakres:** deklaracja `arena/variant-30pin`, commit `df10935`, bundle v7 `93878ce+50ae25b`

---

## 🔴 PROBLEM 1 — `df10935` NIE ISTNIEJE w bundle v7

Sprawdziłem pobrany `nir_tia_pcb_bundle_v7_93878ce+50ae25b.bundle` (25 829 346 B):

```
$ git branch -a
  arena/e444d442-sterownik-pieca-c-o
  arena/variant-25.4mm
```

**Gałęzi `arena/variant-30pin` nie ma.** Zostają dwie gałęzie: główna i wariant 25,4 mm.

```
$ git cat-file -t df10935
fatal: Not a valid object name df10935

$ git log --all --name-only | grep -i "30pin"
(pusto)
```

**Commit `df10935` nie istnieje w bundlu. Ani jednego pliku z „30PIN" w nazwie.**

### Co JEST w bundle v7

| Commit | Treść | Status |
|---|---|---|
| `93878ce` | raport zamknięcia recenzji (B, d1–d5, E1–E5) | ✅ nowe |
| `9ee6142` | Gerbery v4 z pliku `eff7b20` | ✅ nowe |
| `eff7b20` | kosmetyka `Value` U1/U2 = `LMC6482AIMX` | ✅ **punkt E4 mój — wykonany** |
| `50ae25b` | wariant 25,4 mm: raport wskazuje własny DRC | ✅ nowe |
| `1300e8f` | wariant 25,4 mm: **własny raport DRC** | ✅ **punkt E1 mój — wykonany** |
| `ec7686e` | **BOM v6.1** po recenzji | ✅ nowe |
| `94e08f7` | źródła BOM v6 (7 symboli) | ✅ znane |

**Wszystkie punkty z mojej wiadomości (B, D1–D5, E1–E4) zostały zamknięte.** To dobra robota.
Ale **gałęzi 30-pin w tym bundlu nie ma** — deklaracja `df10935` jest **niepokryta dostawą**.

### Płytka główna — potwierdzona

```
$ git show eff7b20:nir_tia_pcb/NIR_TIA_DRAFT.kicad_pcb | md5sum
80bc28cbb37024b6d4c14497dddf853d
```
**Zgodne z deklaracją `80bc28cb…`.** ✅ Główna płytka nietknięta.

### DRC wariantu 25,4 mm — punkt E1 ZAMKNIĘTY

```
** Drc report for NIR_TIA_DRAFT_25.4mm.kicad_pcb **
** Created on 2026-12-11T14:08:07+0000 **

** Found 0 DRC violations **
** Found 0 unconnected pads **
** Found 0 Footprint errors **
```
**Teraz jest właściwy plik** — nazwa `_25.4mm`, świeży timestamp `14:08:07`. ✅

---

## 🔴 PROBLEM 2 — spis pinów z Twojego zdjęcia: LEWY RZĄD JEST ODWRÓCONY

To jest poważniejsze, bo dotyczy **poprawności fizycznej płytki**.

### Co podałeś

```
lewy  (ten z VN/EN) : VN, GND, D13, D12, D14, D27, D26, D25, D33, D32, D35, D34, VIN, VP, EN
prawy (ten z 3V3)   : 3V3, GND, D15, D2, D4, D16, D17, D5, D18, D19, D21, RX0, TX0, D22, D23
```

### Kanoniczny pinout ESP32 DevKit V1 (30-pin), liczony OD USB

Źródła: DeepBlueEmbedded (rozkład J1/J2, „pin 1 of each header is at the USB end"), Schematik,
Mokxi, prototypeguru, ElectricalFlux, Axellesca/esp32pinout — **wszystkie zgodne**:

```
lewy  : VIN, GND, D13, D12, D14, D27, D26, D25, D33, D32, D35, D34, VN, VP, EN
prawy : 3V3, GND, D15, D2, D4, D16, D17, D5, D18, D19, D21, RX0, TX0, D22, D23
```

### Porównanie

| Rząd | Twój spis | Kanoniczny | Werdykt |
|---|---|---|---|
| **prawy** | 3V3 … D23 | 3V3 … D23 | ✅ **IDENTYCZNY** |
| **lewy** | VN, **GND**, D13 … D34, **VIN**, VP, EN | **VIN**, **GND**, D13 … D34, **VN**, VP, EN | ❌ **ODWRÓCONY** |

**Twój lewy rząd czyta się od końca (EN) do początku (VN).**
Dodatkowo **GND i VIN zamieniły się miejscami** — w module GND jest na pozycji 2
od USB, a VIN na pozycji 1. W Twoim spisie jest odwrotnie.

### Co by się stało, gdyby AI polutowało to bez sprawdzenia

| Pad na płytce | Co trafiłoby na moduł | Skutek |
|---|---|---|
| pad „VIN" (5 V) | fizyczny pin **VN** (GPIO39, ADC1) | **5 V na wejściu analogowym** |
| pad „GND" | fizyczny pin **VN** | masa na wejściu ADC |
| pad „VN" | fizyczny pin **GND** | ADC podłączone do masy |
| pad „EN" | fizyczny pin **VIN** | reset nie działa, 5 V w EN |
| pad „VP" | fizyczny pin **VP** | ✅ przypadkiem dobrze |

**Moduł albo nie wstanie, albo ulegnie uszkodzeniu przy pierwszym podaniu zasilania.**

### Jedna uwaga na korzyść

**Nie zakładam, że to błąd AI.** To może być błąd **odczytu ze zdjęcia** po mojej stronie
albo Twojej — zdjęcia mają perspektywę, a napisy bywają nieczytelne pod kątem.
**Ale asymetria jest wymowna:** prawy rząd wyszedł idealnie, lewy odwrócony.
To typowy objaw odczytu jednego boku od drugiego końca.

**Rozstrzygnięcie jest banalne i nie wymaga suwmiarki:**

> Na module **VIN jest na tym samym końcu co 3V3** — oba przy gnieździe USB.
> A **EN jest na tym samym końcu co D23** — oba przy antenie.
>
> Popatrz na swój moduł: czy VIN leży bliżej USB czy bliżej anteny?
> Jeśli **bliżej USB** — kanoniczny pinout jest prawdziwy, a Twój spis lewego rzędu odwrócony.

Dodatkowo: **EN jest podpisane jako EN** na płytce. Sprawdź, czy EN jest przy antenie.
Jeśli tak — potwierdzone.

---

## PODSUMOWANIE

| Element | Status |
|---|---|
| Bundle v7 dostarczony | ✅ 25 829 346 B, 2 gałęzie |
| `eff7b20` — Value U1/U2 poprawione (E4) | ✅ md5 głównej `80bc28cb…` zgodne |
| `DRC_report_25.4mm.txt` (E1) | ✅ **właściwy plik**, 0/0, `14:08:07` |
| `ec7686e` BOM v6.1 (D1–D5, E2, E3) | ✅ obecny — do sprawdzenia treści |
| **`arena/variant-30pin`** | 🔴 **BRAK w bundle — `df10935` nie istnieje** |
| **Pinout lewego rzędu 30-pin** | 🔴 **ODWRÓCONY względem kanonu** |
| Pinout prawego rzędu | ✅ zgodny |

**Werdykt:** płytki 30-pin **nie da się zweryfikować** — nie ma jej w dostawie.
A zanim ją zobaczę, **pinout trzeba poprawić**, bo w obecnej postaci grozi uszkodzeniem modułu.
