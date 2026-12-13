# Recenzja użytkownika z 2026-12-07 — zamknięcie punktów

Gałąź główna: `arena/e444d442-sterownik-pieca-c-o`. Płytka: commit **`eff7b20`**, md5 **`80bc28cbb37024b6d4c14497dddf853d`**.
Wariant 25,4 mm: gałąź `arena/variant-25.4mm`, commit `50ae25b`.

## 1. Punkt B — D1–D4 (BPW34S): footprint NIETKNIĘTY, zarzut wycofany

Nic nie zmieniałem. Dowód z pliku płytki (`pcbnew`, D1):

```
D1 footprint: Osram_BPW34S-SMD   Value: BPW34
  pad 1: lokalnie x=-3.05 y=+0.00  rozmiar 1.4x2.0 mm
  pad 2: lokalnie x=+3.05 y=+0.00  rozmiar 1.4x1.2 mm
  rozstaw srodkow padow: 6.1 mm
  odstep wewnetrzny (rozstaw - miedz 1,4): 4.70 mm  [nota Osram: 4.7]  ZGODNE
  odstep wewnetrzny (rozstaw - maska 1,5): 4.60 mm  [nota Osram: 4.6]  ZGODNE
  odstep wewnetrzny (rozstaw - stencil 1,3): 4.80 mm [nota Osram: 4.8] ZGODNE
```

`git diff 6d1762e HEAD -- nir_tia_pcb/NIR_TIA.pretty/ tools/gen_fp.py tools/design.py` → **pusto** (żadnej zmiany).
Wniosek: rozstaw 6,10 mm jest zgodny z notą ams OSRAM 1.7, asymetria padów (1,4×2,0 i 1,4×1,2) również.

## 2. Punkt D — poprawki BOM (plik `dokumentacja/LISTA_FINALNA_TME_QUICKBUY_v6_1_6d1762e.txt`)

| Punkt | Wykonane |
|---|---|
| D1 | X4: opis **890 nm** (nota Vishay TSHF5410 — potwierdzone na tme.eu: „Nadajnik IR; 5mm; 890nm; 22°; 50mW; THT; 100mA") |
| D2 | X9: **L-934SRD-J4** (super czerwona) zamiast L-934ID — uzasadnienie w sekcji C6 BOM i niżej |
| D3 | TSAL6400: **MOQ 1, 3 306 szt. w TME** — dostępność sztukowa jest, MOQ 4000 dotyczyło innej paczki; zamienniki TSAL6200/TSAL6100 niepotrzebne |
| D4 | K1: dopisana uwaga montażowa „sprawdzić multimetrem przejście 1-3 i 1-4 PRZED i PO podaniu 5 V na cewkę (2-5)" |
| D5 | X7: **nieobsadzone (rezerwa)**, R_LED4 nie montowany, 220R **4 szt.** (było 5); BOM liczy teraz 49 elementów do zamówienia (51 na płytce − 2 DNP) |
| E2 | nagłówek Sekcji A liczony automatycznie: **23 pozycje** = 23 pozycje na liście |
| E3 | „OK" tylko dla **11** symboli sprawdzonych na tme.eu: `BPW34S`, `LMC6482AIMX/NOPB`, `1N4148W-7-F`, `SMD0805-10K-1%`, `SMD0603-49R9-1%`, `CC0603KRX7R9BB104`, `SKHHALA010`, `TSHF5410`, `TSAL6400`, `L-934SRD-J4`, `L-934SGD` — wszystkie z linkami w `BOM_v6_zrodla.md` |

## 3. Punkt D2 — decyzja: L-934SRD-J4 (nie L-934ID)

| | L-934SRD-J4 | L-934ID |
|---|---|---|
| Jasność | **600–1500 mcd** | 8–50 mcd |
| Kąt | 40° | 60° |
| λd | 640 nm | 617/625 nm |
| Vf | 1,85–2,5 V | 2–2,5 V |
| Stan TME | **11 079 szt., MOQ 1** | 40 061 szt., MOQ 5 |
| Wniosek | **WYBRANA** (≈20× jaśniejsza przy tym samym prądzie) | zamiennik awaryjny |

Prąd z 220 Ω przy 3,3 V: ok. 6 mA — obie diody pracują, ale tylko super czerwona jest czytelna
jako sygnalizacja BLOKADA. X8 (LED OK) dostała parę: **L-934SGD** (super zielona, 40–60 mcd) —
uwaga: **0 szt. w magazynie TME** (15 000 w magazynie zewnętrznym) → zamówić wcześniej,
awaryjnie L-934GD.

## 4. Punkt E1 — własny raport DRC wariantu

W gałęzi `arena/variant-25.4mm` dodano **`reports/DRC_report_25.4mm.txt`**:

```
** Drc report for NIR_TIA_DRAFT_25.4mm.kicad_pcb **
** Created on 2026-12-11T14:08:07+0000 **

** Found 0 DRC violations **
** Found 0 unconnected pads **
** Found 0 Footprint errors **
```
`kicad-cli pcb drc --severity-all --exit-code-violations` → **EXIT=0**. Stary `DRC_report.txt`
w tej gałęzi (kopia z głównej płytki, timestamp 12:54:38) został nadpisany tym samym raportem wariantu;
md5 obu plików: `ed3c97a1723efa4aa1ca14bccf21cc36`.

## 5. Punkt E4 — Value U1/U2 na płytce (commit kosmetyczny `eff7b20`)

```
PRZED: 55 fp / 184 pady / 668 obiektow miedzi / 5 stref / 37 sieci
 U1: Value='LMC6482AIN' -> 'LMC6482AIMX'
 U2: Value='LMC6482AIN' -> 'LMC6482AIMX'
PO:    55 fp / 184 pady / 668 obiektow miedzi / 5 stref / 37 sieci
KONTROLA X1 nietkniety: pad1 (140.0,108.0) pad20 (140.0,130.86) rozstaw 22.86
DRC: ** Found 0 DRC violations ** / ** Found 0 unconnected pads ** / EXIT=0
```
`git diff --stat 6d1762e eff7b20 -- .../NIR_TIA_DRAFT.kicad_pcb` → **4 linie** (2× Value + nagłówek/znacznik).
Gerbery przegenerowane z nowego pliku jako `NIR_TIA_PCB_v4_eff7b20.zip` (13 wpisów, te same warstwy co v3);
porównanie v3 vs v4 po odfiltrowaniu linii daty: **0 różnic w 13/13 plikach** — zmiana jest czysto opisowa.

## 6. Punkt E5 — precyzja 2N7002 (`reports/DECYZJE_AB.md`)

Dopisane: klucz **wyłącznie w torze EN** — bramka od `GPIO19` (`X1.27`), dren do `X6.1`, źródło do GND,
100 Ω w szereg z bramką, 100 kΩ pull-down. **NIGDY w torze powrotu `X6.2 → K1`** (omija przekaźnik
i likwiduje sprzętowy interlock). Tor `X6.2 → K1.1 (COM) → K1.3 (NO) → GND` bez elementów czynnych.

## 7. Punkt F — blokada rozstawu X1

**Nie ruszony.** W płytce głównej nadal 22,86 mm (pad1 y=108,0 / pad20 y=130,86). Wariant 25,4 mm
czeka w osobnej gałęzi. Decyzja po pomiarze suwmiarką.

## 8. Otwarte (świadomie, bez zmian)

- X8 `L-934SGD` — 0 szt. w TME (magazyn zewnętrzny).
- D5 `1N4148W-7-F` — 0 szt. w TME; zamiennik SOD-123 `MMSD4148T1G` do potwierdzenia.
- `LMC6482AIMX/NOPB` — 1 szt. w TME, zamówić 2.
- K1 — brak w TME (kup osobno) + test multimetrem przy montażu.
- Płytka **nie jest** oznaczona jako gotowa do produkcji (`reports/CHECKLIST_produkcja.md`).
