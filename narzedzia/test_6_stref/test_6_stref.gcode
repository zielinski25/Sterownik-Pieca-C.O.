; ============================================================
; TEST PIERWSZEJ WARSTWY - 6 STREF
; Ender-3 V2 | dysza 0,6 mm | stol PEI 220x220 | BOWDEN
; Z-offset -1,65 mm ustawiony NA DRUKARCE (w G-code nie ruszamy)
; Kazda strefa ma inna wysokosc warstwy = inny squash przy stalym Z-offset
; ============================================================
; STREFA A: warstwa 0.20 mm, predkosc 12 mm/s, flow 0.98
;          x 7.5-72.5, y 112.5-157.5, Z druku = 0.200 mm
; STREFA B: warstwa 0.24 mm, predkosc 15 mm/s, flow 1.00
;          x 77.5-142.5, y 112.5-157.5, Z druku = 0.240 mm
; STREFA C: warstwa 0.28 mm, predkosc 18 mm/s, flow 1.02
;          x 147.5-212.5, y 112.5-157.5, Z druku = 0.280 mm
; STREFA D: warstwa 0.20 mm, predkosc 18 mm/s, flow 1.02
;          x 7.5-72.5, y 62.5-107.5, Z druku = 0.200 mm
; STREFA E: warstwa 0.24 mm, predkosc 12 mm/s, flow 1.02
;          x 77.5-142.5, y 62.5-107.5, Z druku = 0.240 mm
; STREFA F: warstwa 0.28 mm, predkosc 15 mm/s, flow 0.98
;          x 147.5-212.5, y 62.5-107.5, Z druku = 0.280 mm
; Czas druku ~2-4 min (+ nagrzewanie i leveling) | filament ~0,3 g
; ============================================================
M140 S60
M104 S210
M190 S60
M109 S210
M82
G21
G90
M106 S0
M204 P500 T500 ; akceleracja druku / travel
; --- auto-leveling (mesh w EEPROM; jesli pusty: zakomentuj G29 S1 i uzyj G29)
G28
G29 S1
M420 S1
; Z drukowania = wierzch plytki danej strefy (0,20 / 0,24 / 0,28 mm).
; Z-offset -1,65 mm zostaje na drukarce - nie zmieniamy go w G-code.
G92 E0
M107
; linia czyszczaca / priming (x 4, y 20-60) - nie lapie sie w kadr stref
G1 X4.000 Y20.000 F9000
G1 Z0.240 F600
G1 X4.000 Y60.000 E2.87368 F900
G1 E-2.12632 F2400
G1 Z2.000 F600

; ===================== STREFA A =====================
; warstwa 0.20 mm | 12 mm/s | flow 0.98 | Z = 0.200
G1 X7.500 Y112.500 F9000
G1 Z0.600 F600
G1 Z0.200 F600
G92 E0
M117 A: 0.20mm 12mm/s f0.98
M204 P300 ; akceleracja druku w strefie
G1 X72.500 Y112.500 E3.81361 F720
G1 X72.500 Y157.500 E6.45380 F720
G1 X7.500 Y157.500 E10.26740 F720
G1 X7.500 Y112.500 E12.90759 F720
M204 P500 T500 ; akceleracja druku / travel
G1 E7.90759 F2400
G1 Z2.000 F600 ; przejazd nad stolem

; ===================== STREFA B =====================
; warstwa 0.24 mm | 15 mm/s | flow 1.00 | Z = 0.240
G1 X77.500 Y112.500 F9000
G1 Z0.640 F600
G1 Z0.240 F600
G92 E0
M117 B: 0.24mm 15mm/s f1.00
M204 P300 ; akceleracja druku w strefie
G1 X142.500 Y112.500 E4.66972 F900
G1 X142.500 Y157.500 E7.90261 F900
G1 X77.500 Y157.500 E12.57233 F900
G1 X77.500 Y112.500 E15.80522 F900
M204 P500 T500 ; akceleracja druku / travel
G1 E10.80522 F2400
G1 Z2.000 F600 ; przejazd nad stolem

; ===================== STREFA C =====================
; warstwa 0.28 mm | 18 mm/s | flow 1.02 | Z = 0.280
G1 X147.500 Y112.500 F9000
G1 Z0.680 F600
G1 Z0.280 F600
G92 E0
M117 C: 0.28mm 18mm/s f1.02
M204 P300 ; akceleracja druku w strefie
G1 X212.500 Y112.500 E5.55697 F1080
G1 X212.500 Y157.500 E9.40410 F1080
G1 X147.500 Y157.500 E14.96107 F1080
G1 X147.500 Y112.500 E18.80821 F1080
M204 P500 T500 ; akceleracja druku / travel
G1 E13.80821 F2400
G1 Z2.000 F600 ; przejazd nad stolem

; ===================== STREFA D =====================
; warstwa 0.20 mm | 18 mm/s | flow 1.02 | Z = 0.200
G1 X7.500 Y62.500 F9000
G1 Z0.600 F600
G1 Z0.200 F600
G92 E0
M117 D: 0.20mm 18mm/s f1.02
M204 P300 ; akceleracja druku w strefie
G1 X72.500 Y62.500 E3.96926 F1080
G1 X72.500 Y107.500 E6.71722 F1080
G1 X7.500 Y107.500 E10.68648 F1080
G1 X7.500 Y62.500 E13.43443 F1080
M204 P500 T500 ; akceleracja druku / travel
G1 E8.43443 F2400
G1 Z2.000 F600 ; przejazd nad stolem

; ===================== STREFA E =====================
; warstwa 0.24 mm | 12 mm/s | flow 1.02 | Z = 0.240
G1 X77.500 Y62.500 F9000
G1 Z0.640 F600
G1 Z0.240 F600
G92 E0
M117 E: 0.24mm 12mm/s f1.02
M204 P300 ; akceleracja druku w strefie
G1 X142.500 Y62.500 E4.76312 F720
G1 X142.500 Y107.500 E8.06066 F720
G1 X77.500 Y107.500 E12.82378 F720
G1 X77.500 Y62.500 E16.12132 F720
M204 P500 T500 ; akceleracja druku / travel
G1 E11.12132 F2400
G1 Z2.000 F600 ; przejazd nad stolem

; ===================== STREFA F =====================
; warstwa 0.28 mm | 15 mm/s | flow 0.98 | Z = 0.280
G1 X147.500 Y62.500 F9000
G1 Z0.680 F600
G1 Z0.280 F600
G92 E0
M117 F: 0.28mm 15mm/s f0.98
M204 P300 ; akceleracja druku w strefie
G1 X212.500 Y62.500 E5.33905 F900
G1 X212.500 Y107.500 E9.03532 F900
G1 X147.500 Y107.500 E14.37437 F900
G1 X147.500 Y62.500 E18.07063 F900
M204 P500 T500 ; akceleracja druku / travel
G1 E13.07063 F2400
G1 Z2.000 F600 ; przejazd nad stolem

; ===================== KONIEC =====================
G1 E8.07063 F2400
G1 Z15 F600
G28 X0 Y0
M104 S0
M140 S0
M107
M84
; ============================================================
; LEGENDA (zdjecie z gory, orientacja: przod maszyny = dol zdjecia)
;   +---------------+  gora  +---------------+  gora  +---------------+
;   |      A        |        |      B        |        |      C        |
;   +---------------+        +---------------+        +---------------+
;   |      D        |        |      E        |        |      F        |
;   +---------------+        +---------------+        +---------------+
; ============================================================
