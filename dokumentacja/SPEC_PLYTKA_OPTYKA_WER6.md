# SPECYFIKACJA PŁYTKI OPTYKI WER. 6

**Status:** GOTOWY DO REALIZACJI (projekt mechaniczy/płytek).  
**Temat:** Krok B — płytka optyki wer. 6 (po zatwierdzeniu Kroku A — netlist TIA).  
**Źródło prawdy:** `dokumentacja/stale_projektu.py`, `dokumentacja/optyka_mc.py`, `dokumentacja/PLAN_BUDOWY.md`.

> **UWAGA KRITICALNA:** Nie zamawiać płytek optyki według wer. 3 ani wer. 5. Wer. 3 i wer. 5 zakładały pierścień diod na okręgu R = 33–34 mm i okno fi 50 mm — tracą 89 % światła na ramce (optyka_mc.py, rozdz. 1). Wer. 6 to nowa geometria: pierścień R = 10 mm, okno fi 40 mm.

---

## 1. Geometria płytki optyki (wymiary [mm])

| Parametr | Wartość | Źródło |
|---|---|---|
| Promień okręgu montażu diod (R_DIOD) | **10,0** | stale_projektu.py |
| Wysokość diod nad oknem (Z_DIOD_NAD_OKNEM) | **4,0** | stale_projektu.py |
| Wysokość diod nad ziarnem (Z_DIOD) | **14,0** | stale_projektu.py = Z_WIN + 4,0 |
| Kąt padania diod od osi | **35,5°** | atan2(10, 14) — eliminuje odbicie lustrzane |
| Średnica okna komory (fi) | **40** (R_WIN = 20,0) | stale_projektu.py, optyka_mc.py |
| Średnica kubka wewnętrzna | **80** (R_KUBEK = 40,0) | optyka_mc.py |
| Wysokość detektora nad ziarnem (H_DET) | **12,25** | stale_projektu.py = optyka_mc.H_DET |
| Warstwa 1: ziarno styka się z oknem PTFE | **0,00** | PLAN_BUDOWY (ziarno MUSI dotykać okna) |
| Warstwa 2: folia PTFE | **0,25** | D_PTFE (było błędnie 1,0 mm) |
| Warstwa 3: szkło 2 × 1 mm | **2,00** | D_SZKLA |
| Warstwa 4: szczelina powietrzna | **10,00** | D_POWIETRZA |
| **RAZEM H** | **12,25** | H_DET_CHECK = 0,25 + 2,0 + 10,0 = 12,25 |

**Kontrola wewnętrzna:** stale_projektu.py przy uruchomieniu sprawdza, czy H_DET_CHECK == M.H_DET (12,25 mm). Przy rozjeździe skrypt kończy się kodem 1.

---

## 2. Elementy na płytce optyki

| Element | Ilość | Położenie | Uwagi |
|---|---|---|---|
| BPW34 (fotodioda PIN, THT DIP-2, wypr. 2,54 mm) | 4 | Na okręgu R = 10 mm, co 90° | Kathoda do węzła sumowania TIA, anoda do GND |
| Okno komory (PTFE, fi 40 mm) | 1 | W centrum płytki | Transmisja T_WIN = 0,92 |
| Przekrój płytek pod diody | 4 otwory | Na okręgu R = 10 mm | Dioda pod kątem 35,5° od osi |

**Biegunowość BPW34 (krytyczne):** kathoda (oznaczona na obudowie) do węzła sumowania IN− op-amp LMC6482; anoda do GND. Tryb fotowoltaiczny (0 V bias).

---

## 3. Sprawność zbioru i fotoprądy (wer. 6, z oknem)

| Kanał | Dioda | Moc | λ | Sprawność (z oknem) | Fotoprąd | U@4k7 | % zakresu ±0,512 V |
|---|---|---|---|---|---|---|---|
| Ch1 | TSHF5410 | 53 mW | 890 nm | 0,238 % | 82,1 µA | 386 mV | 75 % |
| Ch2 | LED cosinus | 40 mW | 940 nm | 0,317 % | 63,8 µA | 300 mV | 59 % |
| Ch3 | LED 975 nm | 23 mW | 975 nm | 1,106 % | 87,5 µA | 411 mV | 80 % |
| Ch4 | LED 1050 nm | 55 mW | 1050 nm | 0,292 % | 13,7 µA | 65 mV | 13 % |

**Uwagi:**
- Wszystkie kanały mieszczą się w jednym zakresie PGA ±0,512 V (max Ch3 = 80 % FS).
- Ch3 jest najbliżej sufitu — przy suchej ziarnie i laserze +20 % może dojść do przesterowania (rozwiązanie: auto-gain w firmware na ±1,024 V, nie zmiana płytek).
- Ch4 jest najsłabszym ogniwem (SNR 24) — nie nadaje się na wzorzec mocy lasera.

Źródło: `stale_projektu.py`, funkcja `licz()` — liczona z `optyka_mc.calka()` (Monte Carlo + calka po siatce + analityka, zgodne do 1,2 %).

---

## 4. Dlaczego nie wer. 3 ani wer. 5

| Wersja | Geometria diod | Okno | Strata światła | Uwaga |
|---|---|---|---|---|
| Wer. 3 | Diody na osi, h = 12,25 mm | fi 50 | — | Stara geometria, nie zgodna z dokumentem 01 |
| Wer. 5 | Pierścień R = 33–34 mm, 45° | fi 50 | **89 %** | Tracenie światła na ramce — błąd konstrukcyjny |
| **Wer. 6** | **Pierścień R = 10 mm, 35,5°, 4 mm nad oknem** | **fi 40** | Minimalna | Odbicie lustrzane idzie w bok |

Źródło: `optyka_mc.py`, rozdz. 1 — "WNIOSEK: okrąg R = 33,5 mm gubi ~90 % światła na zasłonie okna".

---

## 5. Co nie należy robić przy płytce optyki wer. 6

| Pomysł | Dlaczego nie |
|---|---|
| Diody na okręgu R = 33–34 mm | Tracą 89 % światła na ramce (optyka_mc.py) |
| Okno fi 50 mm | Sprzeczne z rys. 2/3/4 i PLAN_BUDOWY (fi 40) |
| Folia PTFE 1,0 mm | Transmisja spada do 8,4 % — czujnik nie ma szans (stale_projektu.py) |
| Ziarno 10 mm pod szybą (szczelina powietrzna) | Strata 45 % sygnału (0,932 % → 0,42 %) |
| Osobny Rf na każdy kanał | Niepotrzebne — jeden Rf = 4,7 kΩ, auto-gain w firmware |

---

## 6. Dokumenty powiązane

- `dokumentacja/stale_projektu.py` — jedno źródło prawdy dla liczb optycznych wer. 8
- `dokumentacja/optyka_mc.py` — Monte Carlo + calka po siatce + analityka (3 metody zgodne do 1,2 %)
- `dokumentacja/PLAN_BUDOWY.md` — etapy 1–5, wer. 6/7/8, uwaga o wer. 3/5
- `dokumentacja/_rys4_optyka.png` — rysunek podglądowy optyki
- `dokumentacja/SCHEMAT_TIA_C_O.md` — schemat elektryczny TIA (Krok A, zatwierdzony)
- `dokumentacja/netlist_TIA.kicad_net` — netlist KiCad TIA (Krok A, zatwierdzony)

---

## 7. Decyzja końcowa Kroku B

| # | Decyzja | Wartość |
|---|---|---|
| 1 | Geometria diod | Pierścień R = 10 mm, kąt 35,5°, 4 mm nad oknem |
| 2 | Okno komory | fi 40 mm (R_WIN = 20,0 mm) |
| 3 | Wysokość detektora | H = 12,25 mm (PTFE 0,25 + szkło 2,0 + powietrze 10,0) |
| 4 | Ziarno | Styka się z oknem PTFE (0 mm luzu) |
| 5 | Elementy optyki | 4 × BPW34 na płytce optyki wer. 6 |
| 6 | Zakaz | Nie zamawiać płytek wer. 3 ani wer. 5 |

**Krok B wykonany — specyfikacja płytki optyki wer. 6 gotowa. Czekam na zatwierdzenie przed przejściem do Kroku C (korekta koszyka TME).**
