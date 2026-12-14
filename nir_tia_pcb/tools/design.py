# -*- coding: utf-8 -*-
"""
Model projektu NIR-TIA — wspólne źródło prawdy dla netlisty i płytki PCB.

Zawiera:
  * COMPONENTS  — 67 komponentów (ref, wartość, footprint z oficjalnej biblioteki KiCad 9)
  * NETS        — topologia połączeń (naprawiona, patrz SEKCJA 0 zlecenia)
  * PLACEMENT   — rozmieszczenie na płytce 100 x 70 mm (13 pozycji z A = PROWIZORYCZNE)

RUNDA A (14.12.2026; decyzje użytkownika: „robimy A” + D-1(a) TP1 = etykieta węzła):
  sterownik prądu lasera wg reports/PROPOZYCJA_sterownik.md, wariant 2.
  Q1 (klucz EN) -> Q3 (ta sama rola, nowa nazwa): Q2 = wykonawczy pętli, Q3 = klucz
  wejścia, Q4 = klucz sieci odniesienia. X6 2 -> 4 piny. X1.13 wychodzi z NC_PINS.

Zmiany względem netlisty wejściowej (dokumentacja/netlist_TIA.kicad_net) opisuje
plik nir_tia_pcb/reports/NETLIST_CHANGELOG.md.
"""

MM = 1.0

# ---------------------------------------------------------------------------
# 1. KOMPONENTY
# ---------------------------------------------------------------------------
# (ref, value, footprint "Lib:Pretty/Name", opis)
COMPONENTS = [
    # --- TIA: 4 x transimpedancja na LMC6482 ---
    ("U1", "LMC6482AIN", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", "TIA kanały 1+2"),
    ("U2", "LMC6482AIN", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", "TIA kanały 3+4"),
    ("D1", "BPW34", "OptoDevice:Osram_BPW34S-SMD", "fotodioda kanał 1"),
    ("D2", "BPW34", "OptoDevice:Osram_BPW34S-SMD", "fotodioda kanał 2"),
    ("D3", "BPW34", "OptoDevice:Osram_BPW34S-SMD", "fotodioda kanał 3"),
    ("D4", "BPW34", "OptoDevice:Osram_BPW34S-SMD", "fotodioda kanał 4"),
    ("R1", "4k7", "Resistor_SMD:R_0805_2012Metric", "Rf kanał 1"),
    ("R2", "4k7", "Resistor_SMD:R_0805_2012Metric", "Rf kanał 2"),
    ("R3", "4k7", "Resistor_SMD:R_0805_2012Metric", "Rf kanał 3"),
    ("R4", "4k7", "Resistor_SMD:R_0805_2012Metric", "Rf kanał 4"),
    ("C1", "220p", "Capacitor_SMD:C_0603_1608Metric", "Cf kanał 1 (C0G)"),
    ("C2", "220p", "Capacitor_SMD:C_0603_1608Metric", "Cf kanał 2 (C0G)"),
    ("C3", "220p", "Capacitor_SMD:C_0603_1608Metric", "Cf kanał 3 (C0G)"),
    ("C4", "220p", "Capacitor_SMD:C_0603_1608Metric", "Cf kanał 4 (C0G)"),
    ("R5", "49R9", "Resistor_SMD:R_0603_1608Metric", "Rs kanał 1"),
    ("R6", "49R9", "Resistor_SMD:R_0603_1608Metric", "Rs kanał 2"),
    ("R7", "49R9", "Resistor_SMD:R_0603_1608Metric", "Rs kanał 3"),
    ("R8", "49R9", "Resistor_SMD:R_0603_1608Metric", "Rs kanał 4"),
    # --- ADC + dzielnik biasu ---
    ("U3", "ADS1115_MODULE", "NIR_TIA:ADS1115_MODULE", "moduł ADC 16 bit I2C (1x10)"),
    ("R9", "47k", "Resistor_SMD:R_0805_2012Metric", "dzielnik V_BIAS góra"),
    ("R10", "1k", "Resistor_SMD:R_0805_2012Metric", "dzielnik V_BIAS dół"),
    ("R11", "4k7", "Resistor_SMD:R_0805_2012Metric", "pull-up SDA"),
    ("R12", "4k7", "Resistor_SMD:R_0805_2012Metric", "pull-up SCL"),
    ("R13", "4k7", "Resistor_SMD:R_0805_2012Metric", "pull-up 1-Wire"),
    ("R14", "10k", "Resistor_SMD:R_0805_2012Metric", "pull-up ALERT/RDY"),
    ("D5", "1N4148", "Diode_SMD:D_SOD-123", "dioda gaszeniowa cewki K1"),
    ("C5", "100n", "Capacitor_SMD:C_0603_1608Metric", "decoupling U1"),
    ("C6", "100n", "Capacitor_SMD:C_0603_1608Metric", "decoupling U2"),
    ("C7", "100n", "Capacitor_SMD:C_0603_1608Metric", "decoupling U3"),
    ("C8", "100n", "Capacitor_SMD:C_0603_1608Metric", "decoupling ESP32"),
    ("C9", "10u", "Capacitor_SMD:C_0805_2012Metric", "wejście 5 V"),
    # --- interlock / wejścia ---
    ("K1", "SRD-05VDC-SL-C", "Relay_THT:Relay_SPDT_SANYOU_SRD_Series_Form_C", "przekaźnik safety 5 V"),
    ("S1", "Klapka_NC", "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical", "klapka komory N.C."),
    ("S2", "E_stop_NC", "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical", "E-stop N.C."),
    ("S3", "RESET_NO", "Button_Switch_THT:SW_PUSH_6mm", "przycisk RESET N.O."),
    ("S4", "Klapka_odczyt_NC", "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical", "styk klapki (GPIO32)"),
    ("R_LID", "4k7", "Resistor_SMD:R_0805_2012Metric", "pull-up LID_SW"),
    # --- złącza / moduły ---
    ("X1", "ESP32_DEVKIT_30P", "NIR_TIA:ESP32_DEVKIT_30P", "moduł ESP32 30-pin (2x15, uniwersalny 22,86/25,40)"),
    ("X2", "DS18B20", "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical", "sonda 1-Wire"),
    ("X3", "Zasilanie_5V", "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical", "wejście 5 V"),
    ("X4", "LED_880nm", "LED_THT:LED_D5.0mm", "emiter IR 880 nm"),
    ("X5", "LED_940nm", "LED_THT:LED_D5.0mm", "emiter IR 940 nm"),
    ("X6", "Sterownik_lasera", "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical",
     "laser 980 nm: 1=anoda (=VCC5) 2=katoda (LASER_K) 3=fotodioda (PD_MON) 4=GND"),
    ("X7", "LED_1050nm", "LED_THT:LED_D5.0mm", "emiter IR 1050 nm"),
    ("X8", "LED_OK", "LED_THT:LED_D3.0mm", "sygnalizacja OK"),
    ("X9", "LED_BLOKADA", "LED_THT:LED_D3.0mm", "sygnalizacja BLOKADA"),
    # --- klucz lasera (decyzja użytkownika 2026-12-13: wariant B, 2N7002) ---
    ("Q3", "2N7002", "Package_TO_SOT_SMD:SOT-23", "klucz NMOS toru EN lasera (dawne Q1)"),
    ("R15", "100R", "Resistor_SMD:R_0603_1608Metric", "rezystor bramki Q3"),
    ("R16", "100k", "Resistor_SMD:R_0603_1608Metric", "pull-down bramki Q3"),
    ("R_LED1", "220R", "Resistor_SMD:R_0805_2012Metric", "ogranicznik LED 880"),
    ("R_LED2", "220R", "Resistor_SMD:R_0805_2012Metric", "ogranicznik LED 940"),
    ("R_LED4", "220R", "Resistor_SMD:R_0805_2012Metric", "ogranicznik LED 1050"),
    ("R_OK", "220R", "Resistor_SMD:R_0805_2012Metric", "ogranicznik LED OK"),
    ("R_BLOKADA", "220R", "Resistor_SMD:R_0805_2012Metric", "ogranicznik LED BLOKADA"),
    # === RUNDA A: sterownik prądu lasera (PROPOZYCJA_sterownik.md, wariant 2) ===
    ("U4", "LMC6482AIN", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
     "wzmacniacz błędu pętli prądowej (U4A); U4B nieużywany, wejścia do GND"),
    ("Q2", "2N7002", "Package_TO_SOT_SMD:SOT-23",
     "wykonawczy pętli prądowej — Nexperia 300 mA (onsemi 115 mA = 95 % przy 109,7 mA)"),
    ("Q4", "AO3401A", "Package_TO_SOT_SMD:SOT-23",
     "klucz high-side sieci odniesienia; 85 mΩ max @125 °C -> 3,5 mV, 0,15 mW"),
    ("D6", "TL431BIDBZR", "Package_TO_SOT_SMD:SOT-23", "odniesienie 2,495 V, gradacja B (±0,5 %)"),
    ("R_FEED", "680R", "Resistor_SMD:R_0805_2012Metric",
     "zasilanie TL431: Ika 2,44 mA przy Imin max 1 mA (+144 %); 1 kΩ daje +26 % — za mało"),
    ("R_SENSE1", "15R", "Resistor_SMD:R_2512_6332Metric",
     "nastawa 30 R = R_SENSE1+R_SENSE2; 2512 bo AWARIA (zwarcie Q2): 181 mW/szt vs 500 mW"),
    ("R_SENSE2", "15R", "Resistor_SMD:R_2512_6332Metric", "druga połowa 30 R"),
    ("R_REF1", "1k", "Resistor_SMD:R_0805_2012Metric", "dzielnik odniesienia (góra)"),
    ("R_REF2", "1k", "Resistor_SMD:R_0805_2012Metric", "dzielnik odniesienia (dół) -> 1,2475 V"),
    ("R_PU_Q4", "100k", "Resistor_SMD:R_0805_2012Metric",
     "JEDYNY rezystor bramki Q4; dwa 100k dalyby dzielnik -> Vgs -2,5 V -> Q4 OTWARTY przy LOW"),
    ("C_REF", "100n", "Capacitor_SMD:C_0805_2012Metric", "filtracja węzła odniesienia 1,2475 V"),
    ("R_G2", "100R", "Resistor_SMD:R_0805_2012Metric", "bramka Q2 od wyjścia U4A"),
    ("R_PD", "10k", "Resistor_SMD:R_0805_2012Metric", "fotodioda monitorująca: 0,10 mA -> 1,0 V"),
]

# ---------------------------------------------------------------------------
# 2. TOPOLOGIA SIECI (NAPRAWIONA)
# ---------------------------------------------------------------------------
# PRZEKAŹNIK K1 — pinout sprawdzony w bibliotece KiCad 9.0.2
# (Relay_THT:Relay_SPDT_SANYOU_SRD_Series_Form_C) ORAZ w symbolu SANYOU_SRD_Form_C:
#   pady 2 i 5  — CEWKA (jedyne cienkie: 2,5x2,5 mm, wiertło 1,0)
#   pad 1       — COM (gruby 3,0x3,0, wiertło 1,3)
#   pad 4       — NC  (gruby; blaszka w symbolu spoczywa na pinie 4)
#   pad 3       — NO  (gruby)
# Sprzętowy łańcuch interlocka:
#   VCC5 -> K1.2 [cewka] K1.5 -> INTERLOCK_LOOP -> S1.1 ... S2.2 -> GND
#   Styk: LASER_RET (X6.2) -> K1.1 [COM]; K1.3 [NO] -> GND.
#   Czyli powrót lasera jest uziemiony TYLKO gdy cewka jest zasilona,
#   a cewka jest zasilona tylko przy zamkniętych OBU stykach N.C. (S1, S2).
#   D5 (1N4148) — dioda gaszeniowa równolegle do cewki, katoda na VCC5.
#   K1.4 (NC) — nieużywany.
NETS = {
    "GND": [
        "U1.4", "U2.4", "U3.2", "U3.5",
        "D1.1", "D2.1", "D3.1", "D4.1",
        "R10.2",
        "C5.2", "C6.2", "C7.2", "C8.2", "C9.2",
        "S2.2", "S3.2", "S4.2",
        "X1.2", "X1.17",          # GND: rząd L (2) + rząd R (17)
        "X2.1", "X3.2",
        "X4.1", "X5.1", "X7.1", "X8.1", "X9.1",
        "Q3.2", "R16.2",        # źródło klucza EN + pull-down bramki
        # RUNDA A: masy sterownika
        "U4.4", "U4.5", "U4.6", "D6.3", "R_REF2.2", "C_REF.2", "R_SENSE2.2",   # D6.3 = ANODE
        "R_PD.2", "X6.4",
    ],
    "VCC5": [
        "U1.8", "U2.8", "R9.1", "K1.2", "D5.1", "C9.1", "C5.1", "C6.1",
        "X1.1", "X3.1",           # VIN modułu (pad 1, koniec USB)
        # RUNDA A: Q4 źródło, pull-up bramki Q4, zasilanie U4, anoda lasera
        "Q4.2", "R_PU_Q4.1", "U4.8", "X6.1",
    ],
    "VDD3V3": [
        "U3.1", "X1.16", "X2.2", "C8.1", "C7.1",   # 3V3 modułu
        "R13.1", "R_LID.1", "R11.1", "R12.1", "R14.1",
    ],
    "V_BIAS": ["R9.2", "R10.1", "U1.3", "U1.5", "U2.3", "U2.5"],
    "SUM1": ["U1.2", "D1.2", "R1.1", "C1.1"],
    "SUM2": ["U1.6", "D2.2", "R2.1", "C2.1"],
    "SUM3": ["U2.2", "D3.2", "R3.1", "C3.1"],
    "SUM4": ["U2.6", "D4.2", "R4.1", "C4.1"],
    "FB1": ["U1.1", "R1.2", "C1.2", "R5.1"],
    "FB2": ["U1.7", "R2.2", "C2.2", "R6.1"],
    "FB3": ["U2.1", "R3.2", "C3.2", "R7.1"],
    "FB4": ["U2.7", "R4.2", "C4.2", "R8.1"],
    "AIN1": ["R5.2", "U3.7"],
    "AIN2": ["R6.2", "U3.8"],
    "AIN3": ["R7.2", "U3.9"],
    "AIN4": ["R8.2", "U3.10"],
    "I2C_SDA": ["U3.4", "X1.26", "R11.2"],
    "I2C_SCL": ["U3.3", "X1.29", "R12.2"],
    "ALERT_RDY": ["U3.6", "X1.11", "R14.2"],
    "LED1_CTRL": ["X1.30", "R_LED1.1"],
    "LED1_A": ["R_LED1.2", "X4.2"],
    "LED2_CTRL": ["X1.8", "R_LED2.1"],
    "LED2_A": ["R_LED2.2", "X5.2"],
    "LED4_CTRL": ["X1.7", "R_LED4.1"],
    "LED4_A": ["R_LED4.2", "X7.2"],
    "LED_OK": ["X1.6", "R_OK.1"],
    "LED_OK_A": ["R_OK.2", "X8.2"],
    "LED_BLOKADA": ["X1.5", "R_BLOKADA.1"],
    "LED_BLOKADA_A": ["R_BLOKADA.2", "X9.2"],
    # TOR EN LASERA — klucz EN (dawne Q1, dziś Q3), decyzja 2026-12-13:
    #   X1.25 (GPIO19) -> R15 (100R) -> bramka Q3 (1); pull-down R16 100k bramka-GND
    #   Q3.3 (dren) -> bramka Q4 (REF_GATE); Q3.2 (źródło) -> GND
    # RUNDA A — łańcuch mocy (PROPOZYCJA_sterownik.md §4):
    #   VCC5 -> X6.1 (anoda) -> laser -> X6.2 (katoda, LASER_K) -> K1.1 [COM]
    #   -> K1.3 [NO] (LASER_SW) -> Q2.3 [dren] -> Q2.2 [źródło] -> SENSE_TOP
    #   -> R_SENSE1 -> SENSE_MID -> R_SENSE2 -> GND
    #   Interlock ZOSTAJE: powrót lasera ma masę tylko przy zasilonej cewce K1.
    "LASER_EN": ["X1.25", "R15.1"],
    "LASER_G": ["R15.2", "Q3.1", "R16.1"],
    "LASER_K": ["X6.2", "K1.1"],
    "LASER_SW": ["K1.3", "Q2.3"],
    # PĘTLA PRĄDOWA: U4A porównuje SENSE_TOP z REF_1V25 i steruje bramką Q2.
    "SENSE_TOP": ["Q2.2", "R_SENSE1.1", "U4.2"],
    "SENSE_MID": ["R_SENSE1.2", "R_SENSE2.1"],
    "REF_GATE": ["Q3.3", "Q4.1", "R_PU_Q4.2"],
    "REF_SUP": ["Q4.3", "R_FEED.1"],
    "REF_2V5": ["R_FEED.2", "D6.1", "R_REF1.1"],   # D6.1 = CATHODE (TI SLVS543S, Tab. 5-1)
    "REF_1V25": ["D6.2", "R_REF1.2", "R_REF2.1", "U4.3", "C_REF.1"],   # D6.2 = REF
    "U4_OUT": ["U4.1", "R_G2.1"],
    "GATE2": ["R_G2.2", "Q2.1"],
    "PD_MON": ["X6.3", "R_PD.1", "X1.13"],
    "INTERLOCK_LOOP": ["K1.5", "S1.1", "D5.2"],
    "IL_SEG2": ["S1.2", "S2.1"],
    "DS18B20_DATA": ["X1.20", "X2.3", "R13.2"],
    "LID_SW": ["X1.23", "R_LID.2", "S4.1"],
    "RESET_BTN": ["X1.24", "S3.1"],
}

# Piny celowo niepodłączone (nie generują błędów DRC, pad bez sieci)
NC_PINS = {
    "K1.4",   # styk NC przekaźnika — nieużywany (laser na COM/NO)
    # ESP32 30-pin — pady nieużywane (VN, D12/D13, D32/D33/D34, VP, EN,
    # D15, D2, D16, D17, RX0, TX0) — żaden z nich nie jest GPIO6-11 (flash)
    # UWAGA: pad 1 = VIN (VCC5), pad 13 = VN (nieużywany) — kanon DevKit V1
    "X1.3", "X1.4", "X1.9", "X1.10", "X1.12", "X1.14", "X1.15",
    "X1.18", "X1.19", "X1.21", "X1.22", "X1.27", "X1.28",
    "U4.7",    # wyjście U4B — wzmacniacz nieużywany, wejścia U4.5/U4.6 do GND
}

# ---------------------------------------------------------------------------
# 3. ROZMIESZCZENIE (mm, KiCad: X w prawo, Y w dół; płytka 80 x 60)
# ---------------------------------------------------------------------------
BOARD_X0, BOARD_Y0 = 100.0, 100.0
BOARD_W, BOARD_H = 100.0, 70.0

# ref -> (x, y, rotacja_deg)
PLACEMENT = {
    # ============ LEWA KOLUMNA: analogia TIA (bez zmian geometrii) ==========
    "D1": (104.5, 113.9, 0),
    "D2": (104.5, 109.1, 0),
    "D3": (104.5, 135.9, 0),
    "D4": (104.5, 131.1, 0),
    "U1": (113.0, 111.0, 90),
    "U2": (113.0, 133.0, 90),
    "R1": (111.7, 116.8, 0),
    "C1": (111.7, 118.9, 0),
    "R2": (112.0, 105.6, 0),
    "C2": (112.0, 103.4, 0),
    "R3": (111.7, 138.8, 0),
    "C3": (111.7, 140.9, 0),
    "R4": (112.0, 127.6, 0),
    "C4": (112.0, 125.4, 0),
    "R9": (118.0, 120.0, 90),
    "R10": (118.0, 123.5, 90),
    "C5": (108.6, 105.5, 0),
    "C6": (108.6, 126.5, 0),
    "R5": (120.6, 118.6, 0),
    "R6": (120.6, 120.5, 0),
    "R7": (120.6, 122.4, 0),
    "R8": (120.6, 124.3, 0),
    # ============ X1: moduł ESP32 30-pin (2x15, 2.54 mm) ===================
    # rząd L (piny 1-15) w linii y=108, rząd R (piny 16-30) w y=130,86 i 133,40;
    # napisy przy padach = nazwy z modułu; pin 1 = VN, pad 16 = 3V3
    "X1": (145.0, 108.0, 0),
    "C8": (143.0, 104.0, 0),
    # ============ U3: moduł ADS1115 (1x10) =================================
    # obrót 180 -> korpus modułu w górę (y 134,6..153), piny w linii y=150
    "U3": (166.0, 151.0, 180),   # UNIWERSALNY: +1,0 mm (zewnętrzny rząd X1 sięga 133,4)
    "C7": (143.0, 155.8, 0),     # UNIWERSALNY: +1,0 mm
    "R11": (151.0, 157.0, 0),    # UNIWERSALNY: +1,0 mm
    "R12": (155.0, 157.0, 0),    # UNIWERSALNY: +1,0 mm
    "R14": (159.0, 157.0, 0),    # UNIWERSALNY: +1,0 mm
    # ============ interlock / przekaźnik ===================================
    "K1": (172.0, 158.0, 0),
    "D5": (168.9, 158.0, 90),
    "S1": (146.0, 161.0, 90),
    "S2": (152.5, 161.0, 90),
    "S4": (159.0, 161.0, 90),
    "R_LID": (138.0, 152.5, 0),  # UNIWERSALNY: odsunięte od korpusu U3
    "R13": (147.0, 158.0, 0),
    "S3": (130.0, 140.0, 0),
    "X6": (163.0, 165.8, 90),
    "Q3": (158.6, 166.0, 0),      # klucz EN (dawne Q1) — dren -> bramka Q4
    "R15": (153.9, 166.0, 0),     # 100R w szereg z bramką
    "R16": (158.6, 168.8, 0),     # 100k bramka-GND (1,2 mm od krawędzi)
    # ============ zasilanie / czujnik ======================================
    "X3": (102.3, 147.0, 0),
    "C9": (107.5, 144.5, 0),
    "X2": (165.5, 157.0, 0),
    # ============ emitery IR + sygnalizacja ================================
    "X4": (106.5, 157.0, 90),
    "X5": (113.5, 157.0, 90),
    "X7": (120.5, 157.0, 90),
    "X8": (127.5, 157.0, 90),
    "X9": (133.5, 157.0, 90),
    "R_LED1": (106.5, 150.0, 0),
    "R_LED2": (113.5, 150.0, 0),
    "R_LED4": (120.5, 150.0, 0),
    "R_OK": (127.5, 150.0, 0),
    "R_BLOKADA": (133.5, 150.0, 0),
    # === RUNDA A — pozycje PROWIZORYCZNE (dwa rzędy w wolnym pasie y 159-169) ===
    # UWAGA: to NIE jest rozmieszczenie docelowe. Sterownik lezy 27,0-57,1 mm od X6
    # (najblizej C_REF 27,0 mm, najdalej U4 57,1 mm), bo prawy dolny obszar przy X6/K1 ma tylko 27 wolnych
    # komorek 5x5 mm (ANALIZA_MIEJSCA.md). Przy routingu: przeniesc U4+Q2+R_SENSE1/2
    # blisko X6 i skrocic SENSE_TOP (kelvin). Rozstawy ponizej: 2512 co 8 mm,
    # 0805 co 4 mm, SOIC-8 6 mm od sasiada — obrysy sie nie nachodza.
    "U4": (106.0, 162.0, 0),
    "R_G2": (112.0, 162.0, 0),
    "Q2": (116.0, 162.0, 0),
    "R_PD": (120.0, 162.0, 0),
    "D6": (124.0, 162.0, 0),
    "R_FEED": (128.0, 162.0, 0),
    "R_SENSE1": (106.0, 167.0, 0),
    "R_SENSE2": (114.0, 167.0, 0),
    "Q4": (120.0, 167.0, 0),
    "R_REF1": (124.0, 167.0, 0),
    "R_REF2": (128.0, 167.0, 0),
    "R_PU_Q4": (132.0, 167.0, 0),
    "C_REF": (136.0, 167.0, 0),
}


def component(ref):
    for c in COMPONENTS:
        if c[0] == ref:
            return c
    raise KeyError(ref)


def net_of(pin):
    ref, num = pin.split(".")
    for name, pins in NETS.items():
        if pin in pins:
            return name
    return None


def pins_of(ref):
    """Numery pinów elementu — z listy PIN_COUNT (routing ich nie potrzebuje)."""
    return PIN_COUNT.get(ref, 0)


# Liczba pinów obudów użytych w projekcie (KiCad: numeracja jak w symbolu)
PIN_COUNT = {
    "R": 2, "C": 2, "D": 2, "Q": 3, "U4": 8, "U1": 8, "U2": 8, "U3": 10,
    "K1": 5, "S": 2, "X1": 30, "X2": 3, "X3": 2, "X6": 4, "X4": 2, "X5": 2,
    "X7": 2, "X8": 2, "X9": 2, "D6": 3,
}


def niepodlaczone():
    """Piny, które nie są ani w NETS, ani w NC_PINS — powinno być puste."""
    w_sieci = {p for pins in NETS.values() for p in pins}
    brak = []
    for c in COMPONENTS:
        ref = c[0]
        n = PIN_COUNT.get(ref)
        if n is None:
            n = PIN_COUNT.get(ref[0], 0)
        for i in range(1, n + 1):
            pin = "%s.%d" % (ref, i)
            if pin not in w_sieci and pin not in NC_PINS:
                brak.append(pin)
    return brak


# Oczekiwane przypisania pinów wynikające z NOT, nie z przyzwyczajenia.
# Każdy wpis: pin -> (sieć, źródło). Kontrola ma łapać regresję po cichu.
PINOUT_OCZEKIWANY = {
    # TI SLVS543S Rev. S, Tab. 5-1, kolumna "PIN TL431x DBZ" (SOT-23-3):
    #   CATHODE 1 | REF 2 | ANODE 3   — TL432x DBZ ma ODWROTNIE, nie używać.
    "D6.1": ("REF_2V5", "TI SLVS543S Tab.5-1: CATHODE=1"),
    "D6.2": ("REF_1V25", "TI SLVS543S Tab.5-1: REF=2"),
    "D6.3": ("GND", "TI SLVS543S Tab.5-1: ANODE=3"),
    # 2N7002 / AO3401A w SOT-23: 1=G, 2=S, 3=D (Nexperia 2N7002 Rev.06; AOSMD AO3401A Rev.3.1)
    "Q2.1": ("GATE2", "SOT-23: G=1"),
    "Q2.2": ("SENSE_TOP", "SOT-23: S=2"),
    "Q2.3": ("LASER_SW", "SOT-23: D=3"),
    "Q3.1": ("LASER_G", "SOT-23: G=1"),
    "Q3.2": ("GND", "SOT-23: S=2"),
    "Q3.3": ("REF_GATE", "SOT-23: D=3"),
    "Q4.1": ("REF_GATE", "SOT-23: G=1"),
    "Q4.2": ("VCC5", "SOT-23: S=2"),
    "Q4.3": ("REF_SUP", "SOT-23: D=3"),
    # LMC6482 SOIC-8: 1=OUTA 2=INA- 3=INA+ 4=V- 5=INB+ 6=INB- 7=OUTB 8=V+
    "U4.1": ("U4_OUT", "LMC6482: OUTA=1"),
    "U4.2": ("SENSE_TOP", "LMC6482: INA-=2"),
    "U4.3": ("REF_1V25", "LMC6482: INA+=3"),
    "U4.4": ("GND", "LMC6482: V-=4"),
    "U4.8": ("VCC5", "LMC6482: V+=8"),
}


def validate():
    """Spójność modelu — twarde warunki ze zlecenia."""
    errs = []
    for pin, (net, zrodlo) in PINOUT_OCZEKIWANY.items():
        if net_of(pin) != net:
            errs.append(f"pinout: {pin} ma być w {net} ({zrodlo}), jest {net_of(pin)}")
    for pin in niepodlaczone():
        errs.append(f"pin bez sieci i bez NC_PINS: {pin}")
    refs = {c[0] for c in COMPONENTS}
    seen = {}
    for name, pins in NETS.items():
        for p in pins:
            r, n = p.split(".")
            if r not in refs:
                errs.append(f"nieznany ref {r} w sieci {name}")
            if p in seen:
                errs.append(f"pin {p} w dwóch sieciach: {seen[p]} i {name}")
            seen[p] = name
    # brak rezystora z oboma pinami w tej samej sieci
    for name, pins in NETS.items():
        byref = {}
        for p in pins:
            r, n = p.split(".")
            byref.setdefault(r, []).append(n)
        for r, ns in byref.items():
            if len(ns) > 1 and r.startswith("R"):
                errs.append(f"ZWARCIE: {r} ma oba piny w sieci {name}")
        for r, ns in byref.items():
            # wiele pinów tego samego układu w jednej sieci jest OK (U3: GND,
            # U1/U2: V_BIAS na obu IN+); dwupinowe elementy to zwarcie
            if len(ns) > 1 and (r.startswith("C") or r.startswith("D")
                                or r.startswith("K") or r.startswith("S")):
                errs.append(f"UWAGA: {r} ma wiele pinów w sieci {name}: {ns}")
    # interlock
    cond = [
        ("S1.1", "INTERLOCK_LOOP"), ("S2.2", "GND"),
        ("S1.2", "IL_SEG2"), ("S2.1", "IL_SEG2"), ("S3.1", "RESET_BTN"),
    ]
    for pin, net in cond:
        if net_of(pin) != net:
            errs.append(f"interlock: {pin} powinien być w {net}, jest {net_of(pin)}")
    if net_of("S1.1") == net_of("S2.1"):
        errs.append("interlock: S1.1 i S2.1 w tej samej sieci — zwarcie łańcucha")
    if net_of("R13.1") != "VDD3V3" or net_of("R13.2") != "DS18B20_DATA":
        errs.append("R13 niepoprawnie podłączony")
    if net_of("R_LID.1") != "VDD3V3" or net_of("R_LID.2") != "LID_SW":
        errs.append("R_LID niepoprawnie podłączony")
    if net_of("S4.1") != "LID_SW" or net_of("S4.2") != "GND":
        errs.append("S4 niepoprawnie podłączony")
    return errs


if __name__ == "__main__":
    e = validate()
    print(f"komponentów: {len(COMPONENTS)}")
    print(f"sieci nazwanych: {len(NETS)}")
    print(f"węzłów: {sum(len(v) for v in NETS.values())}")
    if e:
        print("BŁĘDY:")
        for x in e:
            print("  -", x)
    else:
        print("model spójny — 0 błędów")
