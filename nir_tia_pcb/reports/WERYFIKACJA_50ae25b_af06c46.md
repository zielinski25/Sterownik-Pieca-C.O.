# Weryfikacja na plikach: 50ae25b (25,40 mm) i af06c46 (uniwersalna)

Sprawdzone **na plikach z repozytorium**, nie z pamięci. Każda liczba poniżej ma
dwie niezależne kontrole: odczyt padów z pliku płytki `.kicad_pcb` oraz odczyt
otworów z pliku wierceń `.drl`, który realnie idzie do fabryki.

---

## 1. Wariant 25,40 mm — commit `50ae25b`

| Co sprawdzane | Wynik |
|---|---|
| Plik płytki | `nir_tia_pcb/NIR_TIA_DRAFT_25.4mm.kicad_pcb` |
| **md5 płytki** | **`45ced0c68dfa016ea5cb3cf5203a6b1d`** |
| Footprint X1 | `NIR_TIA:ESP32_DEVKIT_38P` |
| Rzędy w pliku płytki | y = 108,00 → **19 padów** (numery 1–19, x 140,00…185,72)<br>y = 133,40 → **19 padów** (numery 20–38) |
| **Odstęp rzędów** | **25,40 mm** |
| Pady X1 / cała płytka | 38 / 184 |

Kontrola z **pliku wierceń** `gerbers_25.4mm/NIR_TIA_DRAFT.drl`:

```
wiersz y = 108,00 : 19 otworów, x 140,00 … 185,72
wiersz y = 133,40 : 19 otworów, x 140,00 … 185,72
odstęp          : 25,40 mm     ← dokładnie tyle, ile zmierzyłeś
```

**ZIP:** `nir_tia_pcb/NIR_TIA_PCB_wariant_25.4mm_fe0ca64.zip`
**md5 ZIP:** **`50f30ee13fb95d842f29b2b129038bd9`**

Kontrola „czy ZIP jest z tego pliku": rozpakowałem ZIP i porównałem md5
poszczególnych warstw z `gerbers_25.4mm/` z commita `50ae25b`:

| Warstwa | md5 w ZIP | md5 w `gerbers_25.4mm/` | Zgodne |
|---|---|---|---|
| F_Cu (.gtl) | `5b6d59f7…` | `5b6d59f7…` | ✅ |
| B_Cu (.gbl) | `7ec9081b…` | `7ec9081b…` | ✅ |
| wiercenia (.drl) | `2fda2c42…` | `2fda2c42…` | ✅ |
| Edge_Cuts (.gm1) | `e5da350a…` | `e5da350a…` | ✅ |

Warstwy są **bit w bit identyczne**, więc ZIP odpowiada płytce `50ae25b`.
Zastrzeżenie uczciwościowe: **nazwa pliku ZIP mówi `fe0ca64`** (starszy commit).
Płytka nie zmieniła się od tego commita, dlatego zawartość się zgadza — ale nazwa
jest myląca. Mogę przepakować ZIP pod nazwą `..._50ae25b.zip` (bez ruszania
Gerberów) — powiedz „tak", to kwestia minuty.

## 2. Wariant uniwersalny — commit `af06c46`

| Co sprawdzane | Wynik |
|---|---|
| Plik płytki | `nir_tia_pcb/NIR_TIA_DRAFT_UNIWERSALNA.kicad_pcb` |
| **md5 płytki** | **`35f5757b88249da9e2e4f5fcbcea177d`** |
| Footprint X1 | `NIR_TIA:ESP32_DEVKIT_38P` |
| Rzędy w pliku płytki | y = 108,00 → 19 padów (1–19)<br>y = 130,86 → 19 padów (20–38)<br>y = 133,40 → 19 padów (20–38) |
| **Odstępy** | **22,86 mm** i **25,40 mm** (drugi rząd wystawiony dwukrotnie) |
| Pady X1 / cała płytka | 57 / 203 |

Kontrola z **pliku wierceń** `gerbers_uniwersalna/NIR_TIA_DRAFT_UNIWERSALNA.drl`:

```
wiersz y = 108,00 : 19 otworów
wiersz y = 130,86 : 19 otworów      → 22,86 mm
wiersz y = 133,40 : 19 otworów      → 25,40 mm
```

**ZIP:** `nir_tia_pcb/NIR_TIA_PCB_uniwersalna.zip`
**md5 ZIP:** **`f748495fbace49f66858434ce64b44d3`**

**Czy gotowa do produkcji?** Tak, z trzema zastrzeżeniami:

| # | Zastrzeżenie | Znaczenie dla Ciebie |
|---|---|---|
| 1 | DRC tej płytki: **0 naruszeń / 0 niepodłączonych** (`reports/DRC_report_uniwersalna.txt`, generowany z tego samego pliku co Gerbery) | Brak blokady |
| 2 | Reguła „minimalna szerokość ścieżki" w tej gałęzi = 0,15 mm; **realnie na płytce są tylko 0,20 i 0,30 mm** | Reguła luźniejsza, miedź grubsza niż wymóg |
| 3 | Obrys sitodruku wokół X1 rośnie do **26,67 mm** (o 1,27 mm dalej niż w wariancie 25,40) + **19 dodatkowych otworów** (drugi rząd) | Sprawdź, czy w obudowie jest ~1,3 mm luzu; wiercenie 19 otworów więcej nie zmienia ceny |

Zaleta: obsłuży **oba** rozstawy, więc jeśli Twój pomiar dotyczył innego egzemplarza
albo kupisz drugi moduł — płytka dalej pasuje.

## 3. Co pokazują Gerbery wszystkich czterech płytek

| Płytka | Plik wierceń: wiersze X1 | Rozstaw |
|---|---|---|
| główna `93878ce` (md5 `80bc28cb…`) | 19 + 19 | 22,86 mm |
| wariant 25,4 `50ae25b` (md5 `45ced0c6…`) | 19 + 19 | **25,40 mm** |
| uniwersalna `af06c46` (md5 `35f5757b…`) | 19 + 19 + 19 | **22,86 i 25,40 mm** |
| 30-pin `d67c047` (md5 `96357986…`) | **15 + 15 + 15** | 22,86 i 25,40 mm |

## 4. Gdzie jest problem: liczba pinów w rzędzie

Pomiar suwmiarką (24,75 / 26,40 → 25,40) mówi **wyłącznie o rozstawie rzędów**.
O tym, która płytka pasuje, decyduje **liczba pinów w rzędzie**:

| Pinów w rzędzie | Co to jest | Która płytka pasuje |
|---|---|---|
| **19** | standard ESP32-DevKitC / klony 38-pin | **uniwersalna `af06c46`** (oba rozstawy) lub `50ae25b` |
| **15** | DOIT DevKit V1 30-pin | 30-pin `d67c047` |
| 20 | konstrukcja niespotykana | **żadna** z czterech — trzeba nowego footprintu |

**Uwaga: w materiałach z tej sesji są sprzeczne dane.** Zdjęcia, które przysłałeś
(`IMG20261212220651`, `…700`, `…707`), pokazują **15 padów w rzędzie** z napisami
VN…EN i 3V3…D23, czyli moduł 30-pin. Teraz piszesz, że mierzony moduł jest
**38-pin**. To może być ten sam moduł źle policzony albo dwa różne moduły.
Rozstrzyga to jedna czynność: **policz pady tylko z jednego długiego boku** —
19 czy 15. Nic więcej nie trzeba mierzyć.

Do tego czasu **nie generuję nowych Gerberów** (zgodnie z poleceniem). Wszystkie
cztery płytki są gotowe, więc po policzeniu wystarczy wskazać jedną.

## 5. Zapiska: korekta mojego wcześniejszego zdania (Twoja samokrytyka, zapisana)

Zdanie „pomiar linijką zbędny, podwójne pady rozwiązują rozstaw" było prawdziwe
**tylko dla wariantu 30-pin**. Dla modułu 38-pin temat rozwiązywała wyłącznie
płytka uniwersalna `af06c46` — a to nie było wtedy sprawdzone. **Pomiar był
potrzebny.** Zapisane tutaj i w `WARIANT_30PIN.md` (§5), żeby nie zginęło.
