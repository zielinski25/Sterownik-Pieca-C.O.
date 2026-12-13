# Przebudowa płytki pod moduły użytkownika — 2026-12-10

## Co się zmieniło i dlaczego
Poprzednia wersja płytki miała footprinty **gołych układów**:
`X1 = RF_Module:ESP32-WROOM-32` (moduł do wlutowania, pady 1,27 mm) oraz
`U3 = Package_SO:TSSOP-10_3x3mm_P0.5mm` (obudowa TSSOP). Użytkownik montuje
**gotowe moduły ze zdjęć**, więc oba footprinty były nie do użycia:

| element | było | jest |
|---|---|---|
| ESP32 | `ESP32-WROOM-32` (60 padów 1,27 mm) | `NIR_TIA:ESP32_DEVKIT_38P` — 2 rzędy × 19 pinów, raster 2,54 mm, rozstaw rzędów 22,86 mm (0,9") |
| ADC | `Package_SO:TSSOP-10_3x3mm_P0.5mm` (pady 1,10 × 0,25 mm) | `NIR_TIA:ADS1115_MODULE` — 1 rząd × 10 pinów, raster 2,54 mm |

Dodatkowo stwierdzono błąd merytoryczny w poprzedniej wersji: **ADS1115IDGS to
obudowa VSSOP/MSOP-10, nie TSSOP-10** — pady TSSOP (1,10 × 0,25 mm) były o ~35%
za małe. DRC tego nie wykrywa, bo footprint sam w sobie jest poprawny.

## Decyzje projektowe (podjęte samodzielnie, na podstawie dokumentacji w sieci)
1. **Gniazda żeńskie, nie goldpiny** — moduły wpinane, wyjmowalne. Dla ESP32:
   2 × 19 pinów w rzędach 22,86 mm (klony bywają 25,4 mm — sprawdź suwmiarką!).
2. **Płytka powiększona z 80 × 60 do 100 × 70 mm.** Moduł ESP32 ma 25,4 × 48 mm
   i zajmuje 1/3 poprzedniej płytki; przy 80 × 60 nie mieściły się jednocześnie
   moduł, przekaźnik, ADS, analogia i złącza. Obudowa (Punkt 2) nie jest jeszcze
   projektowana, więc wymiar jest nadal otwarty.
3. **ESP32 u góry po prawej**, USB-C przy prawej krawędzi — kabel bez kolizji.
   Analogia (4 × TIA) bez zmian po lewej, w jednym bloku z gwiazdą masy.
4. **ADS1115 pod modułem ESP32**, wejścia A0–A3 skierowane w stronę R5–R8.
5. **Zasilanie:** X3 (5 V) → VCC5 (przekaźnik, op-ampy) **i** pin 5V/VIN modułu
   ESP32. Moduł ma własny stabilizator 3,3 V, z niego zasilany jest ADS1115 oraz
   pull-upy I²C — dzięki temu cała logika I²C pracuje w 3,3 V.
6. **ALRT (pin 6 ADS1115) → GPIO35** z pull-upem 10 k do 3V3 (nowy rezystor R14).
   GPIO35 jest tylko wejściem — idealny dla przerwania.
7. Adres I²C: **ADDR → GND = 0x48**.

## Przypisanie GPIO (nowa netlista)
| sygnał | pin modułu | GPIO |
|---|---|---|
| I2C_SDA | J3-6 | 21 |
| I2C_SCL | J3-3 | 22 |
| DS18B20_DATA | J3-13 | 4 |
| LID_SW | J3-10 | 5 |
| RESET_BTN | J3-9 | 18 |
| LASER_EN | J3-8 | 19 |
| ALERT_RDY | J2-6 | 35 |
| LED1_CTRL | J3-2 | 23 |
| LED2_CTRL | J2-9 | 25 |
| LED4_CTRL | J2-10 | 26 |
| LED_OK | J2-11 | 27 |
| LED_BLOKADA | J2-12 | 14 |
| 3V3 / 5V / GND | J2-1 / J2-19 / J2-14, J3-1, J3-7 | — |

Świadomie **nie użyto**: GPIO6–11 (pamięć flash), GPIO0/2/12/15 (piny strapping),
GPIO34/36/39 (wolne, tylko wejścia).

## Nowe/zmienione pliki
* `NIR_TIA.pretty/ESP32_DEVKIT_38P.kicad_mod`, `NIR_TIA.pretty/ADS1115_MODULE.kicad_mod`
  — generowane przez `tools/gen_fp.py` (geometria padów wg oficjalnych bibliotek
  KiCad 9.0.2: PinSocket_2x54 / PinSocket_1x10, pad 1,7 mm, wiertło 1,0 mm).
* `tools/design.py` — nowa lista komponentów (50), nowa topologia (36 sieci),
  nowe rozmieszczenie (płytka 100 × 70).
* `tools/build_board.py` — obsługa biblioteki projektowej, otwory montażowe
  liczone z wymiarów płytki.
* `tools/finalize.py` — pady jako tuple (po `b.Remove()` wskaźniki SWIG KiCad 9
  się unieważniają), dwa etapy (`STAGE=1` usuwanie, `STAGE=2` strefy),
  wypełnianie stref, naprawa termiki S3.2.
* `tools/render_gerber.py` — nowe rozszerzenia plików Gerber (Protel).

## Bilans
* 54 footprinty (50 elementów + 4 otwory M3), 182 pady, 36 sieci użytkowych,
  618 ścieżek (531 × 0,20 mm, 87 × 0,30 mm), 60 przelotek ⌀0,6/0,3 mm,
  strefa GND na B.Cu + 4 wycięcia pod SUM1–SUM4.
* DRC: **0 naruszeń, 0 niepołączonych** (`reports/DRC_report.txt`).
* Gerbery + Excellon: 144 otwory (T1 0,3 × 60; T2 0,9 × 10; T3 1,0 × 63;
  T4 1,1 × 4; T5 1,3 × 3; T6 3,2 × 4).


---

# Poprawki po recenzji — 2026-12-11

## BŁĄD KRYTYCZNY 1 (naprawiony): cewka K1 na padach styków
W wersji 7298e0c cewka była przypisana do padów 1 i 2. W bibliotece KiCad 9.0.2
(`Relay_THT:Relay_SPDT_SANYOU_SRD_Series_Form_C`) **cewka to pady 2 i 5** (jedyne
cienkie: 2,5×2,5 mm, wiertło 1,0); pady 1/3/4 są grube (3,0×3,0) i są stykami.
COM = 1, NC = 4 (blaszka w symbolu spoczywa na pinie 4), NO = 3.

Skutek starej wersji: COM (VCC5) zwierany ze stykiem NC (GND) w stanie spoczynku
— zwarcie zasilania przez styk; cewka z jednym końcem podłączonym nigdy by nie
zadziałała. **DRC tego nie wykrywa** (zwarcie jest wewnątrz elementu).

Nowe przypisanie: K1.1 = LASER_RET (COM) · K1.2 = VCC5 (cewka) · K1.3 = GND (NO)
· K1.4 = nieużywany (NC) · K1.5 = INTERLOCK_LOOP (cewka).

## BŁĄD KRYTYCZNY 2 (naprawiony): brak diody gaszeniowej
Dodano **D5 = 1N4148 / `Diode_SMD:D_SOD-123`** równolegle do cewki K1:
katoda (pad 1) → VCC5, anoda (pad 2) → INTERLOCK_LOOP.

## ZARZUT ODRZUCONY: numeracja drugiego rzędu X1
Zarzut: pad 20 miał być naprzeciw pada 19. Źródła (Espressif DevKitC V4 User
Guide, tabele J2/J3; deepbluembedded) mówią, że **pin 1 obu headerów jest na
końcu antenowym** (3V3 na J2, GND na J3), czyli pad 20 jest naprzeciw pada 1 —
tak jak w pliku. Proponowana zmiana `(18-i)*2.54` postawiłaby GND na pozycji
CLK/GPIO6 i wywołała bootloop. **Nie zastosowano.** Szczegóły:
`reports/PINOUT_WERYFIKACJA.md`.

## Efekt
* 51 komponentów (doszła D5), 36 sieci, obrys 100,1 × 70,1 mm.
* Zmiana w finalizacji: **wszystkie pady GND łączone ze strefą na stałe**
  (bez termiki) — usuwa klasę błędów `starved_thermal` na padach w wąskich
  gardłach (S3, X1.20, X2.1).
* DRC: **0 naruszeń / 0 niepołączonych**, kod wyjścia 0.
* Gerbery: `gerbers/NIR_TIA_PCB_v3.zip` (13 plików).
