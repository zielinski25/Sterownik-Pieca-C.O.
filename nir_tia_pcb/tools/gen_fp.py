# -*- coding: utf-8 -*-
"""Generuje footprinty projektowe pod MODUŁY (nie gołe układy):
  ESP32_DEVKIT_38P   — 38 pinów w dwóch rzędach po 19, raster 2,54, UNIWERSALNY:
                       rząd J3 wystawiony DWUKROTNIE — w 22,86 mm (0,9") i w 25,40 mm (1,0")
                       (te same numery padów = ta sama sieć, jak w S3)
  ADS1115_MODULE     — 10 pinów w jednym rzędzie, raster 2,54
Geometria pinów wg oficjalnych bibliotek KiCad 9.0.2 (PinSocket_1x19 / PinSocket_1x10).
"""
import os
LIB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "NIR_TIA.pretty")
PAD = 1.7

def fp_head(name, descr):
    return f'''(footprint "{name}"
  (version 20240108)
  (generator "nir_tia_gen")
  (layer "F.Cu")
  (descr "{descr}")
  (attr through_hole)
'''

def rect_silk(x0, y0, x1, y1, w=0.12):
    return (f'  (fp_line (start {x0} {y0}) (end {x1} {y0}) (stroke (width {w}) (type solid)) (layer "F.SilkS"))\n'
            f'  (fp_line (start {x1} {y0}) (end {x1} {y1}) (stroke (width {w}) (type solid)) (layer "F.SilkS"))\n'
            f'  (fp_line (start {x1} {y1}) (end {x0} {y1}) (stroke (width {w}) (type solid)) (layer "F.SilkS"))\n'
            f'  (fp_line (start {x0} {y1}) (end {x0} {y0}) (stroke (width {w}) (type solid)) (layer "F.SilkS"))\n')

def rect_crt(x0, y0, x1, y1):
    return (f'  (fp_rect (start {x0} {y0}) (end {x1} {y1}) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))\n'
            f'  (fp_rect (start {x0} {y0}) (end {x1} {y1}) (stroke (width 0.1) (type solid)) (fill none) (layer "F.Fab"))\n')

def pad(num, x, y):
    return (f'  (pad "{num}" thru_hole circle (at {x} {y}) (size {PAD} {PAD}) '
            f'(drill 1.0) (layers "*.Cu" "*.Mask"))\n')

# --- WARIANT UNIWERSALNY (galaz arena/variant-universal-X1) -----------------
# Rząd J2 (piny 1..19) siedzi na stałe w y=0. Rząd J3 (piny 20..38) wystawiamy
# DWUKROTNIE: w 22,86 mm (0,9" - NodeMCU-32S i wąskie klony) oraz w 25,40 mm
# (1,0" - ESP32-DevKitC V4). Pady o tym samym numerze to ten sam pin, więc
# netlista się nie zmienia (dokładnie tak działa S3: 1/1/2/2).
ROW_A = 22.86
ROW_B = 25.4


def esp32():
    s = fp_head("ESP32_DEVKIT_38P",
                f"Modul ESP32 DevKit 38-pin (2x19, 2.54 mm, rzedy {ROW_A} i {ROW_B} mm - uniwersalny)")
    s += '  (property "Reference" "X" (at 0 -8 0) (layer "F.SilkS") (effects (font (size 0.9 0.9) (thickness 0.15))))\n'
    s += f'  (property "Value" "ESP32_DEVKIT_38P" (at 0 {ROW_B + 3.14:.2f} 0) (layer "F.Fab") hide (effects (font (size 0.9 0.9) (thickness 0.15))))\n'
    # rząd J2: piny 1..19 (y=0)
    for i in range(19):
        s += pad(i + 1, round(i * 2.54, 2), 0)
    # rząd J3: piny 20..38 w OBU standardach rozstawu
    for y in (ROW_A, ROW_B):
        for i in range(19):
            s += pad(20 + i, round(i * 2.54, 2), y)
    # obrys modułu wokół najdalszego rzędu
    s += rect_silk(-1.14, -1.27, 46.86, ROW_B + 1.27)
    s += rect_crt(-1.5, -1.6, 47.2, ROW_B + 1.64)
    # kreski na silku rozdzielajace oba rzedy J3 (22,86 = wewnetrzny, 25,4 = zewnetrzny)
    for x0 in (16.0, 30.0):
        s += (f'  (fp_line (start {x0} {ROW_A + 1.0}) (end {x0 + 3.0} {ROW_A + 1.0}) '
              f'(stroke (width 0.15) (type dash)) (layer "F.SilkS"))\n')
    # znacznik pinu 1 i końca USB
    s += '  (fp_circle (center -2.0 -2.0) (end -1.55 -2.0) (stroke (width 0.3) (type solid)) (fill solid) (layer "F.SilkS"))\n'
    s += ')\n'
    return s


# --- WARIANT 30-PIN (galaz arena/variant-30pin) ------------------------------
# Twoj modul to 30 pinow (2 x 15), a nie 38. Rozstaw rzedow znowu DWUKROTNIE:
# 22,86 mm i 25,40 mm - ten sam numer padu w obu rzedach = ten sam pin.
# Kolejnosc wg kanonu DevKit V1, liczona OD STRONY USB (potwierdzone przez
# uzytkownika odczytem sitodruku wprost z modulu):
#   rzad L (od USB): VIN GND D13 D12 D14 D27 D26 D25 D33 D32 D35 D34 VN VP EN
#   rzad R (od USB): 3V3 GND D15 D2 D4 D16 D17 D5 D18 D19 D21 RX0 TX0 D22 D23
# OBA rzedy biegra w te sama strone: pad 1 i pad 16 sa na koncu USB.
ROW30_L = ["VIN","GND","D13","D12","D14","D27","D26","D25","D33","D32","D35",
           "D34","VN","VP","EN"]   # kanon DevKit V1: pozycja 1 = VIN od USB
ROW30_R = ["3V3","GND","D15","D2","D4","D16","D17","D5","D18","D19","D21",
           "RX0","TX0","D22","D23"]
BODY30_L = 52.0     # dlugosc korpusu modulu
BODY30_W = 28.0     # szerokosc korpusu (do drugiego rzedu)


def esp32_30():
    n = 15
    span = (n - 1) * 2.54                       # 35,56 mm
    m = (BODY30_L - span) / 2                    # margines korpusu 8,22 mm
    s = fp_head("ESP32_DEVKIT_30P",
                f"Modul ESP32 30-pin (2x15, 2.54 mm, rzedy {ROW_A} i {ROW_B} mm - uniwersalny)")
    s += '  (property "Reference" "X" (at 0 -8 0) (layer "F.SilkS") (effects (font (size 0.9 0.9) (thickness 0.15))))\n'
    s += f'  (property "Value" "ESP32_DEVKIT_30P" (at 0 {ROW_B + 3.14:.2f} 0) (layer "F.Fab") hide (effects (font (size 0.9 0.9) (thickness 0.15))))\n'
    # rzad L: piny 1..15 (y=0, od lewej)
    for i in range(n):
        s += pad(i + 1, round(i * 2.54, 2), 0)
    # rzad R: piny 16..30, ten sam kierunek co rzad L (pad 16 przy USB), w OBU rozstawach
    for y in (ROW_A, ROW_B):
        for i in range(n):
            s += pad(16 + i, round(i * 2.54, 2), y)
    # obrys korpusu modulu 52 x 28 mm
    s += rect_silk(round(-m, 2), -1.27, round(span + m, 2), ROW_B + 1.27)
    s += rect_crt(round(-m - 0.4, 2), -1.6, round(span + m + 0.4, 2), ROW_B + 1.64)
    # napisy przy padach - zeby wsuwanie modulu bylo jednoznaczne
    for i, lab in enumerate(ROW30_L):
        s += (f'  (fp_text user "{lab}" (at {round(i * 2.54, 2)} 2.30) (layer "F.SilkS") '
              f'(effects (font (size 0.80 0.80) (thickness 0.12))))\n')
    for i, lab in enumerate(ROW30_R):
        s += (f'  (fp_text user "{lab}" (at {round(i * 2.54, 2)} {ROW_A - 2.30:.2f}) '
              f'(layer "F.SilkS") (effects (font (size 0.80 0.80) (thickness 0.12))))\n')
    # kreski rozdzielajace oba rzedy R (22,86 = wewnetrzny, 25,40 = zewnetrzny)
    for x0 in (10.0, 24.0):
        s += (f'  (fp_line (start {x0} {ROW_A + 1.0}) (end {x0 + 3.0} {ROW_A + 1.0}) '
              f'(stroke (width 0.15) (type dash)) (layer "F.SilkS"))\n')
    # znacznik pinu 1 + strona USB (koniec z padem 1 i padem 16)
    s += '  (fp_circle (center -2.0 -2.0) (end -1.55 -2.0) (stroke (width 0.3) (type solid)) (fill solid) (layer "F.SilkS"))\n'
    s += (f'  (fp_text user "USB" (at {-5.2:.2f} {ROW_A / 2:.2f}) (layer "F.SilkS") '
          f'(effects (font (size 1.2 1.2) (thickness 0.2))))\n')
    s += ')\n'
    return s

def ads():
    s = fp_head("ADS1115_MODULE", "Modul ADS1115 16-bit I2C (1x10, 2.54 mm)")
    s += '  (property "Reference" "U" (at 0 -4.5 0) (layer "F.SilkS") (effects (font (size 0.9 0.9) (thickness 0.15))))\n'
    s += '  (property "Value" "ADS1115" (at 0 16 0) (layer "F.Fab") hide (effects (font (size 0.9 0.9) (thickness 0.15))))\n'
    for i in range(10):
        s += pad(i + 1, round(i * 2.54, 2), 0)
    s += rect_silk(-2.6, -2.6, 25.4, 15.0)
    s += rect_crt(-3.0, -3.0, 25.8, 15.4)
    s += '  (fp_circle (center -3.4 -3.4) (end -2.95 -3.4) (stroke (width 0.3) (type solid)) (fill solid) (layer "F.SilkS"))\n'
    s += ')\n'
    return s

os.makedirs(LIB, exist_ok=True)
for name, txt in (("ESP32_DEVKIT_38P", esp32()), ("ESP32_DEVKIT_30P", esp32_30()),
                  ("ADS1115_MODULE", ads())):
    p = os.path.join(LIB, name + ".kicad_mod")
    open(p, "w", encoding="utf-8").write(txt)
    print("zapisano", p, len(txt), "B")
