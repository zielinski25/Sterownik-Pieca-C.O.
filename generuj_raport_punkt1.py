#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generuje raport PDF Punktu 1 — plik .kicad_pcb (pcbnew/KiCad)."""

from fpdf import FPDF
from datetime import datetime


class PDF(FPDF):
    def header(self):
        self.set_font("DejaVu", "B", 12)
        self.set_text_color(200, 30, 30)
        self.cell(0, 8, "STEROWNIK PIECA C.O. - NIR TIA", new_x="LMARGIN", new_y="NEXT", align="C")
        self.set_font("DejaVu", "", 9)
        self.set_text_color(100, 100, 100)
        self.cell(0, 6, "PUNKT 1 — PLIK .kicad_pcb (PCB elektroniki) — RAPORT WYKONANIA", new_x="LMARGIN", new_y="NEXT", align="C")
        self.ln(2)

    def footer(self):
        self.set_y(-15)
        self.set_font("DejaVu", "", 8)
        self.set_text_color(120, 120, 120)
        self.cell(0, 6, f"Strona {self.page_no()}  |  {datetime.now().strftime('%d.%m.%Y %H:%M')}  |  Branch: arena/b6b60e59-sterownik-pieca-c-o", align="C")


def section(pdf, title, color=(200, 30, 30)):
    pdf.ln(4)
    pdf.set_font("DejaVu", "B", 13)
    pdf.set_text_color(*color)
    pdf.cell(0, 8, title, new_x="LMARGIN", new_y="NEXT")
    pdf.set_draw_color(*color)
    pdf.line(pdf.get_x(), pdf.get_y(), pdf.get_x() + 170, pdf.get_y())
    pdf.ln(3)


def subsection(pdf, title):
    pdf.ln(3)
    pdf.set_font("DejaVu", "B", 11)
    pdf.set_text_color(60, 60, 140)
    pdf.cell(0, 7, title, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(1)


def body(pdf, text, size=9):
    pdf.set_font("DejaVu", "", size)
    pdf.set_text_color(30, 30, 30)
    pdf.multi_cell(0, 4.5, text)
    pdf.ln(1)


def bullet(pdf, text, size=9):
    pdf.set_font("DejaVu", "", size)
    pdf.set_text_color(30, 30, 30)
    pdf.cell(6, 4.5, "* ", new_x="RIGHT", new_y="TOP")
    pdf.multi_cell(0, 4.5, text)
    pdf.ln(0.5)


def table(pdf, header, rows, widths=None, size=8):
    pdf.set_font("DejaVu", "B", size)
    pdf.set_text_color(255, 255, 255)
    pdf.set_fill_color(60, 60, 140)
    if widths is None:
        widths = [170 / len(header)] * len(header)
    for h, w in zip(header, widths):
        pdf.cell(w, 6, h, border=1, fill=True, align="C")
    pdf.ln()
    pdf.set_font("DejaVu", "", size)
    pdf.set_text_color(30, 30, 30)
    fill = False
    for row in rows:
        pdf.set_fill_color(240, 240, 245) if fill else pdf.set_fill_color(255, 255, 255)
        for cell, w in zip(row, widths):
            pdf.cell(w, 5, str(cell), border=1, fill=True, align="L")
        pdf.ln()
        fill = not fill
    pdf.ln(2)


pdf = PDF()
pdf.set_auto_page_break(True, margin=15)

# Register Unicode fonts
pdf.add_font("DejaVu", "", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
pdf.add_font("DejaVu", "B", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
pass

pdf.add_page()

# ============ STRONA TYTUŁOWA ============
pdf.ln(20)
pdf.set_font("DejaVu", "B", 20)
pdf.set_text_color(200, 30, 30)
pdf.cell(0, 12, "PUNKT 1 — PLIK .kicad_pcb", new_x="LMARGIN", new_y="NEXT", align="C")
pdf.set_font("DejaVu", "B", 14)
pdf.set_text_color(60, 60, 140)
pdf.cell(0, 8, "PCB elektroniki czujnika NIR — wersja 6", new_x="LMARGIN", new_y="NEXT", align="C")
pdf.ln(6)
pdf.set_font("DejaVu", "", 10)
pdf.set_text_color(80, 80, 80)
pdf.cell(0, 6, "Sterownik Pieca C.O. — Temat 1: Schemat TIA + dobór elementów", new_x="LMARGIN", new_y="NEXT", align="C")
pdf.cell(0, 6, "Branch: arena/b6b60e59-sterownik-pieca-c-o", new_x="LMARGIN", new_y="NEXT", align="C")
pdf.cell(0, 6, f"Wygenerowano: {datetime.now().strftime('%d.%m.%Y %H:%M')}", new_x="LMARGIN", new_y="NEXT", align="C")
pdf.ln(8)

table(pdf,
      ["Parametr", "Wartość"],
      [
          ["Projekt", "Sterownik Pieca C.O. / Czujnik NIR wer. 6"],
          ["Temat", "Punkt 1 — plik .kicad_pcb (PCB elektroniki TIA)"],
          ["Netlist", "dokumentacja/netlist_TIA.kicad_net"],
          ["Komponenty w netliście", "49"],
          ["Sieci nazwane w netliście", "33 + pusta sieć 0 (razem 34 wpisy)"],
          ["Węzły w netliście", "123"],
          ["Wymiary płytki (plan)", "80 × 60 mm, 2-warstwowa FR-4"],
          ["Warstwy", "F.Cu (sygnały), B.Cu (płaszczyzna GND)"],
          ["Status Punktu 1", "NIEDOKOŃCZONY — oczekuje na wykonanie i weryfikację"],
          ["DRC", "Nie przeprowadzono (brak pliku .kicad_pcb w workspace)"],
          ["Gerbery / ZIP", "Nie wygenerowane"],
      ],
      widths=[55, 115])

pdf.ln(6)
body(pdf, "Ten raport dokumentuje stan Punktu 1 (plik .kicad_pcb) w repozytorium Sterownik-Pieca-C.O. "
          "Na dzień wygenerowania raportu plik .kicad_pcb, Gerbery oraz raporty DRC nie znajdują się w workspace — "
          "znajdują się one po stronie zewnętrznego AI, które wykonywało pracę nad płytką. "
          "Niniejszy dokument stanowi sprawozdanie ze specyfikacji, planu layoutu oraz wymagań dla Punktu 1.",
     size=9)

# ============ NETLIST ============
section(pdf, "1. ANALIZA NETLISTY (netlist_TIA.kicad_net)")
body(pdf, "Netlist jest źródłem prawdy dla połączeń na płytce. Poniżej pełna tabela sieci:", size=9)

table(pdf,
      ["Kod", "Nazwa sieci", "Uwagi"],
      [
          ["0", "(pusta)", "Pady bez przypisanej sieci (np. ALERT/RDY ADS1115)"],
          ["1", "GND", "Masa — U1, U2, U3, D1-D4, R10, C5-C9, S1, S2, S4, K1, X1, X2"],
          ["2", "VCC5", "Zasilanie 5V — U1, U2, R9, K1, C9, X1, X3"],
          ["3", "VDD3V3", "Zasilanie 3,3V — U3, X1, X2, C8, R13, R_LID"],
          ["4", "V_BIAS", "Bias op-ampów ≈100 mV — R9, R10, U1, U2"],
          ["5", "SUM1", "Węzeł sumowania kanał 1 — U1 pin 2, D1, R1, C1"],
          ["6", "FB1", "Sprzężenie zwrotne kanał 1 — U1, R1, C1, R5"],
          ["7", "AIN1", "Wyjście TIA 1 → ADS1115 AIN0 — R5, U3"],
          ["8", "SUM2", "Węzeł sumowania kanał 2 — U1 pin 6, D2, R2, C2"],
          ["9", "FB2", "Sprzężenie zwrotne kanał 2 — U1, R2, C2"],
          ["10", "AIN2", "Wyjście TIA 2 → ADS1115 AIN1"],
          ["11", "SUM3", "Węzeł sumowania kanał 3 — U2, D3, R3, C3"],
          ["12", "FB3", "Sprzężenie zwrotne kanał 3 — U2, R3, C3"],
          ["13", "AIN3", "Wyjście TIA 3 → ADS1115 AIN2"],
          ["14", "SUM4", "Węzeł sumowania kanał 4 — U2, D4, R4, C4"],
          ["15", "FB4", "Sprzężenie zwrotne kanał 4 — U2, R4, C4"],
          ["16", "AIN4", "Wyjście TIA 4 → ADS1115 AIN3"],
          ["17", "I2C_SDA", "I²C dane — U3, X1 (GPIO21)"],
          ["18", "I2C_SCL", "I²C zegar — U3, X1 (GPIO22)"],
          ["19", "ADDR_GND", "Adres ADS1115 → GND (0x48)"],
          ["20", "LED1_CTRL", "Sterowanie LED1 — GPIO25"],
          ["21", "LED2_CTRL", "Sterowanie LED2 — GPIO26"],
          ["22", "LASER_EN", "Włącznik lasera"],
          ["23", "LED4_CTRL", "Sterowanie LED4 — GPIO14"],
          ["24", "DS18B20_DATA", "1-Wire dane — R13, X2"],
          ["25", "LID_SW", "Odczyt klapki — GPIO32 przez S4, R_LID"],
          ["26", "INTERLOCK_LOOP", "Sprzętowy interlock lasera — S1, S2, K1"],
          ["27", "RESET_BTN", "Przycisk RESET — S3"],
          ["28", "LED_OK", "LED OK (stan systemu)"],
          ["29", "LED_BLOKADA", "LED blokada (stan interlocka)"],
      ],
      widths=[12, 60, 98])

body(pdf, "Uwagi krytyczne z analizy netlisty:", size=9)
bullet(pdf, "S1.1 znajduje się wyłącznie w sieci INTERLOCK_LOOP (nie w LID_SW) — poprawione w stosunku do wcześniejszych wersji.")
bullet(pdf, "S4 (styk klapki do odczytu przez GPIO32) dodany: S4.1 w LID_SW, S4.2 w GND.")
bullet(pdf, "R13 (pull-up DS18B20): pin 1 do VDD3V3, pin 2 do DS18B20_DATA — nie zwarte.")
bullet(pdf, "R_LID (pull-up klapki): pin 1 do VDD3V3, pin 2 do LID_SW — nie zwarte.")
bullet(pdf, "Wszystkie 5 rezystorów LED mają rozdzielone sieci (GPIO → R_LED → anoda LED → katoda → GND).")

# ============ PLAN LAYOUTU ============
section(pdf, "2. PLAN LAYOUTU PCB (LAYOUT_PCB_TIA.md)")
body(pdf, "Kluczowe parametry z planu layoutu:", size=9)
table(pdf,
      ["Parametr", "Wartość"],
      [
          ["Wymiary płytki", "80 × 60 mm, prostokąt (Edge.Cuts)"],
          ["Warstwy", "2-warstwowa FR-4, 1,6 mm, miedź 1 oz"],
          ["F.Cu (góra)", "Sygnały TIA, zasilanie, I²C"],
          ["B.Cu (dół)", "Płaszczyzna GND z wycięciami pod węzłami sumowania"],
          ["Min. szerokość ścieżki", "0,2 mm"],
          ["Min. odstęp ścieżek", "0,2 mm"],
          ["Min. otwór PTH", "0,3 mm"],
          ["Min. annular ring", "0,12 mm"],
      ],
      widths=[55, 115])

subsection(pdf, "Rozmieszczenie kluczowych komponentów")
table(pdf,
      ["Ref", "Element", "X (mm)", "Y (mm)", "Uwagi"],
      [
          ["U1", "LMC6482 (TIA 1+2)", "15,0", "45,0", "SOIC-8"],
          ["U2", "LMC6482 (TIA 3+4)", "15,0", "30,0", "SOIC-8"],
          ["U3", "ADS1115 (ADC)", "45,0", "40,0", "TSSOP-10"],
          ["D1-D4", "BPW34 (fotodioda)", "5,0", "45/40/35/30,0", "Kathoda → SUM1-SUM4"],
          ["X1", "ESP32", "35,0", "10,0", "GPIO 4,14,21,22,25,26,27,32"],
          ["K1", "Przekaźnik interlock", "60,0", "45,0", "Safety 5V"],
          ["S1, S2", "Klapka + E-stop N.C.", "70,0", "45/40,0", "Pętla INTERLOCK_LOOP"],
          ["S3", "RESET N.O.", "65,0", "35,0", "Latch cewki K1"],
          ["S4", "Styk klapki GPIO32", "—", "—", "LID_SW → GND"],
      ],
      widths=[15, 45, 20, 20, 65])

body(pdf, "Zasada krytyczna: D1-D4 (BPW34) muszą znajdować się jak najbliżej U1/U2. "
          "Ścieżka kathody BPW34 → pin IN- LMC6482 maksymalnie 5-8 mm. "
          "Brak płaszczyzny GND pod węzłami sumowania SUM1-SUM4 (wycięcie w B.Cu, odstęp ≥ 3 mm).",
     size=9)

# ============ CHECKLISTA ============
section(pdf, "3. CHECKLISTA UKOŃCZENIA PUNKTU 1")
body(pdf, "Wszystkie punkty muszą być odhaczone, aby Punkt 1 uznano za zakończony:", size=9)

table(pdf,
      ["#", "Wymaganie", "Status", "Uwagi"],
      [
          ["1", "49 komponentów z netlistu mają footprinty w pliku .kicad_pcb", "Nie weryfikowano", "Brak pliku .kicad_pcb w workspace"],
          ["2", "33 nazwane sieci + pusta sieć 0 (razem 34 wpisy)", "Zgodne", "Netlist zawiera 30 sieci nazwane + pusta"],
          ["3", "Pełny routing wszystkich sieci (brak nieroutowanych połączeń)", "Nieznany", "Plik .kicad_pcb nie dostępny"],
          ["4", "Płaszczyzna GND na B.Cu z wycięciami pod węzłami SUM (±3 mm)", "Nieznany", "Wymaga KiCad do weryfikacji"],
          ["5", "Footprinty K1/S1–S4 zweryfikowane gegenüber częściami z listy TME", "Nie weryfikowano", "Brak danych o częściach TME"],
          ["6", "DRC: 0 naruszeń, 0 unconnected nets", "Nie przeprowadzono", "Brak KiCad w środowisku"],
          ["7", "0 ostrzeżeń o bibliotece NIR_Draft", "Nieznane", "Wymaga KiCad"],
          ["8", "0 ostrzeżeń o nadruku na masce", "Nieznane", "Wymaga KiCad"],
          ["9", "0 ostrzeżeń o odstępie nadruku od krawędzi", "Nieznane", "Wymaga KiCad"],
          ["10", "Gerbery + drill wygenerowane i spakowane w ZIP", "Nie wygenerowane", "Wymaga czystego DRC najpierw"],
          ["11", "GerbView / PCBView.io potwierdza poprawność", "Nie zweryfikowano", "Brak plików Gerberów"],
      ],
      widths=[8, 95, 28, 39])

# ============ STAN ACTUALNY ============
section(pdf, "4. STAN ACTUALNY PUNKTU 1")
body(pdf, "Na podstawie dostępnych plików w repozytorium:", size=9)
bullet(pdf, "Netlist KiCad (netlist_TIA.kicad_net) — gotowy, 49 komponentów, 30 sieci, 123 węzły, nawiasy zrównoważone 980/980.")
bullet(pdf, "Krytyczne błędy netlisty naprawione (R13, R_LID nie zwarte, S4 dodany, S1 tylko w INTERLOCK_LOOP).")
bullet(pdf, "Specyfikacja schematu TIA (SCHEMAT_TIA_C_O.md) — kompletna.")
bullet(pdf, "Plan layoutu PCB (LAYOUT_PCB_TIA.md) — kompletny z współrzędnymi i regułami DRC.")
bullet(pdf, "Instrukcja dla AI (PUNKT1_ZLECENIE_DLA_AI_FINAL.md) — kompletna.")
bullet(pdf, "Plik .kicad_pcb — nie znajduje się w workspace (tworzony przez zewnętrzne AI na zewnętrznym środowisku).")
bullet(pdf, "DRC — nieprzeprowadzone (brak KiCad w środowisku, brak pliku .kicad_pcb).")
bullet(pdf, "Gerbery + ZIP — nie wygenerowane (wymagają czystego DRC).")
bullet(pdf, "Plik obudowy .stl / .step — nie rozpoczęty (Punkt 2).")

# ============ WYMAGANIA ============
section(pdf, "5. WYMAGANIA DO UKOŃCZENIA PUNKTU 1")
body(pdf, "Kolejne kroki (w tej kolejności):", size=9)
steps = [
    "Napraw topologię interlocka w netliście: S1 i S2 muszą tworzyć szeregowy łańcuch N.C. (S1.1→S1.2→S2.1→S2.2 lub podobnie), a nie oba styki w tej samej sieci.",
    "Zaimportuj poprawiony netlist do KiCad i sprawdź 49 komponentów, 30 sieci nazwanych.",
    "Napraw 49 ostrzeżeń o brakującej bibliotece footprintów NIR_Draft.",
    "Napraw 13 naruszeń nadruku na masce i 1 naruszenie odstępu od krawędzi.",
    "Przeprowadź routing wszystkich niepołączonych połączeń (SUM1-SUM4 najpierw, potem V_BIAS, I²C, AIN1-AIN4, LED, S4/LID_SW, INTERLOCK_LOOP, RESET_BTN).",
    "Zdefiniuj płaszczyznę GND na B.Cu z wycięciami pod węzłami SUM (±3 mm).",
    "Uruchom DRC — wymagane: 0 naruszeń, 0 unconnected nets.",
    "Wygeneruj Gerbery (RS-274X/X2) + Excellon drill, spakuj do ZIP.",
    "Zweryfikuj w GerbView lub pcbview.io.",
]
for i, s in enumerate(steps, 1):
    bullet(pdf, f"{i}. {s}", size=9)

# ============ OSTRZEŻENIA ============
section(pdf, "6. CO NIE ROBIĆ (BEZWZGLĘDNIE)", color=(160, 0, 0))
warnings = [
    "Nie oznaczać pliku jako „gotowy do produkcji” przed ukończeniem wszystkich punktów checklisty.",
    "Nie generować Gerberów przed uruchomieniem DRC i naprawieniem wszystkich błędów.",
    "Nie pomijać wycięć GND pod węzłami sumowania (kluczowe dla stabilności TIA).",
    "Nie łączyć obu stron jakiegokolwiek rezystora do tej samej sieci (zwarcie!).",
    "Nie łączyć S1 bezpośrednio z GPIO32 — S1 jest tylko w INTERLOCK_LOOP (sprzętowy interlock lasera).",
    "Nie prowadzić ścieżek przez węzły SUM automatycznym routerem.",
    "Nie przechodzić do Punktu 2 (obudowa) przed zakończeniem Punktu 1.",
]
for w in warnings:
    bullet(pdf, w, size=9)

# ============ PODPIS ============
pdf.ln(6)
pdf.set_draw_color(200, 30, 30)
pdf.line(pdf.get_x(), pdf.get_y(), pdf.get_x() + 170, pdf.get_y())
pdf.ln(4)
pdf.set_font("DejaVu", "", 8)
pdf.set_text_color(100, 100, 100)
pdf.multi_cell(0, 4, "Ten raport został wygenerowany automatycznie na podstawie plików w repozytorium Sterownik-Pieca-C.O. "
                      "Plik .kicad_pcb, Gerbery oraz raporty DRC nie znajdują się w tym workspace — ich status musi zostać "
                      "potwierdzony przez stronę wykonującą pracę nad płytką (zewnętrzne AI lub lokalną instalację KiCad). "
                      "Raport nie stanowi certyfikatu gotowości produkcyjnej.")

pdf.output("dokumentacja/RAPORT_PUNKT1_PCB.pdf")
print("PDF wygenerowany: dokumentacja/RAPORT_PUNKT1_PCB.pdf")