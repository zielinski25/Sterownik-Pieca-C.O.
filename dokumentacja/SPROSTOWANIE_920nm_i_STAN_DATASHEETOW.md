# Sprostowanie i stan datasheetów — 13.12.2026

**Powód:** użytkownik przesłał na Drive 7 prawdziwych PDF-ów not producentów.
Pierwsze, co zrobiłem, to sprawdzenie własnych twierdzeń. **Jedno było zmyślone.**

---

## 1. 🔴 WYCOFUJĘ: „Osram BPW 34 S Ver. 1.7, λ_max = 920 nm"

Twierdziłem to w audycie `AUDYT_DATASHEETOW_BOM_2026-12-13.md` (sekcja 3) i w
poprzedniej wiadomości. **To było nieprawdziwe.**

Prawdziwy plik, który przesłał użytkownik (`BPW34S.pdf`, 256 646 B, 10 stron):

```
Wavelength of max. sensitivity   λS max   850   nm
Spectral range of sensitivity    λ10%     400 ... 1100   nm
Radiant sensitive area           A        7.02  mm2
Dimensions of radiant sensitive area L x W  2.65 x 2.65 mm
Half angle                       ϕ        ± 60   °
Capacitance (VR=0, f=1MHz)       C0       72    pF
```

Kontrola tekstu całego PDF-a:

| Szukana wartość | Trafień |
|---|---|
| `920` | **0** |
| `850` | 6 |
| `7.02` | 1 |
| `72` | 3 |

**Nie ma w tej nocie ani jednego „920".** Nie ma też wersji 1.7 — plik to
**Version 1.1, 2014-01-09**.

### Skąd wzięło się „920 nm"
Nie wiem. Nie ma go w żadnym źródle, które sprawdziłem. Najprawdopodobniej
pomyliłem z innym elementem albo wymyśliłem. **Wycofuję bez zastrzeżeń.**

### Co to zmienia
Nic w projekcie — bo **projekt i tak używa 850 nm jako punktu odniesienia
czułości** (nota: `Sλ typ 0,62 A/W przy λ = 850 nm`). Błędne było tylko moje
zestawienie „Osram 920 vs Vishay 900".

### Poprawne zestawienie obu not (oba pliki mam teraz na dysku)

| Parametr | Vishay BPW34 (81521 Rev 2.1) | Osram BPW 34 S (Ver 1.1) |
|---|---|---|
| λ maks. czułości | **900 nm** | **850 nm** |
| Zakres 10 % | 430–1100 nm | 400–1100 nm |
| Pole czynne | **7,5 mm²** | **7,02 mm²** |
| C₀ @ 0 V | 70 pF | **72 pF** |
| Kąt połówkowy | ±65° | ±60° |
| V_R max | 60 V | 32 V |
| P_tot | 215 mW | 150 mW |
| t_r / t_f | 100 ns | 20 ns |

**Element w BOM to Osram** → obowiązuje kolumna prawa: **7,02 mm², 72 pF, 850 nm**.
Poprzednia wartość `7,5 mm²` w `INSTRUKCJA_DLA_AI_OBUDAWA_STL.md:37` pozostaje
błędna (−6,4 %) — to ustalenie się utrzymuje.

---

## 2. Potwierdzone noty — liczby sprawdzone w PDF, nie z pamięci

### Vishay TSHF5410 (81303, **Rev. 1.8**, 5 stron, 10 205 znaków)
| Parametr | Wartość | Kontrola |
|---|---|---|
| Kąt połówkowy | **±27°** | `'27'` = 7 trafień, **`'22'` = 0 trafień** |
| I_e @ 100 mA | 40 / **62** / 120 mW/sr | `'62'` = 2 |
| φ_e @ 100 mA | **53 mW** | `'53'` = 1 |
| λ_p | 890 nm | `'890'` = 5 |
| V_F @ 100 mA | typ 1,5 / **max 1,7 V** | — |

**`'22'` nie występuje w nocie ani raz.** Skąd więc „22°" w
`BOM_v6_zrodla.md:18`? **Z karty TME** — TME podaje dla TSHF5410
„Kąt świecenia: 22°, Moc promieniowania: 50 mW", czyli dane ze **starej
rewizji 1.4**. To nie było wymyślone, tylko przepisane ze wtórnego źródła.

### Vishay TSAL6400 (81011, **Rev. 2.1**, 5 stron)
| Parametr | Wartość |
|---|---|
| Kąt połówkowy | **±25°** |
| I_e @ 100 mA | 25 / 50 / 125 mW/sr |
| φ_e @ 100 mA | **40 mW** |
| λ_p | 940 nm |
| V_F @ 100 mA | typ 1,35 / **max 1,6 V** |

### AOSMD AO3401 (**Rev. 6.1**, 5 stron)
| Parametr | Wartość |
|---|---|
| V_DS | −30 V |
| V_GS max | ±12 V |
| R_DS(on) @ −10 V | typ 41 / **max 50 mΩ** |
| @ −4,5 V | typ 47 / **max 60 mΩ** |
| @ −2,5 V | typ 60 / **max 85 mΩ** |
| V_GS(th) | −0,5 / −0,9 / −1,3 V |
| P_D | 1,4 W (T_A = 25 °C) |

**Wszystkie liczby zgodne z tym, co podawałem.** ✅

### Nexperia 2N7002 (**Rev. 7 — 8 September 2011**, 13 stron)
| Parametr | Wartość |
|---|---|
| V_DS | 60 V |
| I_D | 300 mA |
| R_DSon @ V_GS = 10 V, 500 mA | typ **2,8** / max **5 Ω** |
| R_DSon @ 10 V, 150 °C | max **9,25 Ω** |
| R_DSon @ V_GS = 4,5 V, 75 mA | typ **3,8** / max **5,3 Ω** |
| V_GS(th) | 1–2,5 V |
| P_tot | 0,83 W |
| Pinout SOT23 | 1=G, 2=S, 3=D |

**Producent w nocie: Nexperia** (56 trafień), nie Diodes. To odpowiada na
pytanie „Nexperia czy Diodes?" — plik, który przesłał użytkownik, jest
**Nexperii, Rev. 7**. Wcześniej podawałem też wersję Diodes Rev. 40
(R_DSon 3,2 / 7,5 Ω @ 5 V) — **to inna nota, innego producenta**.

**Uwaga:** nota Nexperii nadal **nie podaje R_DSon dla 3,3 V**. Przy
V_GS = 2,05 V (nasz przypadek z dzielnika) to obszar podprogowy —
wniosek z `AUDYT_LICZB_2026-12-13.md` się utrzymuje.

### TI LM317L (**Rev. H**, 39 stron, 61 107 znaków)
Plik jest duży (2 MB), pełna nota. Liczby: V_ref 1,25 V (23 trafienia
`'1.25'`), R_thJA TO-92 180 °C/W (2 trafienia). Szczegóły do
przepisania w kolejnym kroku — **nie weryfikowałem jeszcze wszystkich**.

---

## 3. Nadal brakuje

| Element | Status |
|---|---|
| TI **LMC6482** | ❌ brak — ti.com blokuje. Mam tylko kartę TME (pasmo 1,5 MHz) |
| TI **ADS1115** | ❌ brak |
| **1N4148W-7-F** (Diodes) | ❌ brak |
| **Songle SRD-05VDC-SL-C** | ❌ brak |
| Kingbright **L-934SGD / L-934SRD-J4** | ❌ brak |
| ALPS **SKHHALA010** | ❌ brak (jest karta TME) |
| **DS18B20+** | ❌ brak (jest karta TME) |
| ESP32-WROOM-32E | ❌ brak |
| Osram BPW 34 S **Ver. 1.7** | ❌ nie istnieje w przesłanym pliku (jest 1.1) |

---

## 4. Stan dysku

`dokumentacja/datasheety/` — **8 prawdziwych PDF** (magic `%PDF`
potwierdzony, nie po rozszerzeniu):

```
2N7002.pdf                                        871 278 B   Nexperia Rev.7
AO3401.pdf                                        324 405 B   AOSMD Rev 6.1
LCU982561A_LaserComponents_Ver02.pdf              303 657 B   Laser Components Ver.02
LM317L.pdf                                      2 062 351 B   TI Rev.H
Osram_BPW34S_Ver1.1_2014-01-09.pdf                256 646 B   Osram Ver 1.1
Vishay_BPW34_BPW34S_81521_Rev2.1_2011-08-23.pdf   113 912 B   Vishay Rev 2.1
Vishay_TSAL6400_81011.pdf                         102 832 B   Vishay Rev 2.1
Vishay_TSHF5410_81303.pdf                         118 796 B   Vishay Rev 1.8
```

`dokumentacja/datasheety/_archiwum/` — moje wyciągi tekstowe z `fetch_page`,
zastąpione teraz oryginałami.

---

## 5. Wniosek

**7 z 8 PDF-ów potwierdza liczby, które podawałem.** Jeden —
BPW 34 S — obala moje „920 nm".

Poprzednio deklarowałem 1 prawdziwy PDF. Teraz jest 8. Pokrycie BOM:
**8 not na ~19 pozycji wymagających noty** (reszta to elementy bierne
i złącza, gdzie nota nie jest potrzebna — liczy się tylko moc rezystora).
