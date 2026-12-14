# -*- coding: utf-8 -*-
"""
Generator BOM NIR-TIA v6.1 (czysty, jedna tabela) dla płytki @ commit 6d1762e.

v6.1 = poprawki po recenzji użytkownika (2026-12-07):
  * X4: 890 nm (nie 880) - zgodnie z notą Vishay TSHF5410
  * X7: NIE OBSADZANE (rezerwa) + R_LED4 nie montować  -> 220R 4 szt. zamiast 5
  * X9: L-934SRD-J4 (super czerwona, 600-1500 mcd) zamiast L-934ID (8-50 mcd)
  * X8: L-934SGD (super zielona, 40-60 mcd)
  * K1: uwaga montażowa o sprawdzeniu NO/NC multimetrem
  * nagłówek Sekcji A liczony automatycznie (był wpisany na sztywno "16", lista miała 23)
  * "OK" wyłącznie dla symboli sprawdzonych na tme.eu (BOM_v6_zrodla.md)

Zasada: ilości i referencje biorą się WYŁĄCZNIE z tools/design.py (źródło prawdy
płytki), a nie z ręcznego przepisywania.

Wyjście: dokumentacja/LISTA_FINALNA_TME_QUICKBUY_v6_1_6d1762e.txt
"""
import collections
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import design  # noqa: E402

COMMIT = "6d1762e"
MD5 = "99213f324d5b583a9e9bf03764e4409c"
OUT = os.path.join(PROJ, "..", "dokumentacja",
                   f"LISTA_FINALNA_TME_QUICKBUY_v6_1_{COMMIT}.txt")

# elementy na płytce, których NIE montujemy (DNP)
DNP = {
    "X7": "rezerwa — emiter 1050 nm w obudowie 5 mm nie istnieje; 1050 nm = laser na X6",
    "R_LED4": "ogranicznik X7 — nie montować razem z X7",
}

# (wartość, footprint) -> (symbol TME, źródło, pewność, uwaga)
#   pewność: "OK" = symbol sprawdzony na tme.eu (dowód: reports/BOM_v6_zrodla.md)
#            "?"  = konwencja/nazwa do potwierdzenia w podpowiedziach TME
MAP = {
    ("LMC6482AIN", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm"):
        ("LMC6482AIMX/NOPB", "TME", "OK",
         "SO8, rail-to-rail 3..15,5 V, 1,5 MHz; stan TME 2026-12-11: 1 szt."),
    ("BPW34", "OptoDevice:Osram_BPW34S-SMD"):
        ("BPW34S", "TME", "OK",
         "ams OSRAM BPW 34 S, SMD DIL 4,5x4 mm, 850 nm; 5914 szt."),
    ("4k7", "Resistor_SMD:R_0805_2012Metric"):
        ("SMD0805-4K7-1%", "TME", "?", "RoyalOhm 0805 1%; MOQ 100 szt."),
    ("220p", "Capacitor_SMD:C_0603_1608Metric"):
        ("CC0603JRNPO9BN221", "TME", "?", "Yageo 220 pF 50 V C0G 0603; NIE X7R"),
    ("49R9", "Resistor_SMD:R_0603_1608Metric"):
        ("SMD0603-49R9-1%", "TME", "OK", "RoyalOhm 0603 1%; MOQ 100 szt."),
    ("47k", "Resistor_SMD:R_0805_2012Metric"):
        ("SMD0805-47K-1%", "TME", "?", "RoyalOhm 0805 1%; MOQ 100 szt."),
    ("1k", "Resistor_SMD:R_0805_2012Metric"):
        ("SMD0805-1K-1%", "TME", "?", "RoyalOhm 0805 1%; MOQ 100 szt."),
    ("10k", "Resistor_SMD:R_0805_2012Metric"):
        ("SMD0805-10K-1%", "TME", "OK",
         "RoyalOhm 0805 1%; MOQ 100 szt. Odpowiednik Yageo: RC0805FR-0710KL"),
    ("1N4148", "Diode_SMD:D_SOD-123"):
        ("1N4148W-7-F", "TME", "OK",
         "0 szt. w TME (trudno dostępny) -> zamiennik SOD-123: MMSD4148T1G (potwierdzić)"),
    ("100n", "Capacitor_SMD:C_0603_1608Metric"):
        ("CC0603KRX7R9BB104", "TME", "OK",
         "Yageo 100 nF 50 V X7R 0603; 1 szt. w TME -> realnie z grupy MLCC 0603"),
    ("10u", "Capacitor_SMD:C_0805_2012Metric"):
        ("CL21A106KAYNNNE", "TME", "?", "10 uF 25 V X5R 0805 (Samsung); min. 16 V"),
    ("SRD-05VDC-SL-C", "Relay_THT:Relay_SPDT_SANYOU_SRD_Series_Form_C"):
        ("BRAK", "KUP_OSOBNO", "OK",
         "brak w TME (sekcja B1). MONTAZ: sprawdzic multimetrem przejscie 1-3 i 1-4 "
         "PRZED i PO podaniu 5 V na cewke (2-5)"),
    ("Klapka_NC", "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical"):
        ("ZL262-2SG", "TME", "?", "listwa goldpin 1x2 2,54 THT"),
    ("E_stop_NC", "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical"):
        ("ZL262-2SG", "TME", "?", "listwa goldpin 1x2 2,54 THT"),
    ("RESET_NO", "Button_Switch_THT:SW_PUSH_6mm"):
        ("SKHHALA010", "TME", "OK",
         "ALPS tact 6x6x3,5 THT; wyprowadzenia 6,5 x 4,5 mm = footprint SW_PUSH_6mm"),
    ("Klapka_odczyt_NC", "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical"):
        ("ZL262-2SG", "TME", "?", "listwa goldpin 1x2 2,54 THT"),
    ("ADS1115_MODULE", "NIR_TIA:ADS1115_MODULE"):
        ("BRAK", "KUP_OSOBNO", "OK", "modul uzytkownika (sekcja B2)"),
    ("ESP32_DEVKIT_38P", "NIR_TIA:ESP32_DEVKIT_38P"):
        ("BRAK", "KUP_OSOBNO", "OK", "modul uzytkownika (sekcja B3)"),
    ("DS18B20", "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical"):
        ("ZL262-3SG", "TME", "?", "listwa goldpin 1x3 2,54 THT"),
    ("Zasilanie_5V", "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical"):
        ("ZL262-2SG", "TME", "?", "listwa goldpin 1x2 2,54 THT"),
    ("LED_880nm", "LED_THT:LED_D5.0mm"):
        ("TSHF5410", "TME", "OK",
         "Vishay IR 5 mm, 890 nm, 22 st., 50 mW; 17 szt. w TME (nota Vishay: 890 nm, nie 880)"),
    ("LED_940nm", "LED_THT:LED_D5.0mm"):
        ("TSAL6400", "TME", "OK",
         "Vishay IR 5 mm, 940 nm, 25 st., 160 mW; 3306 szt., MOQ 1 (sztukowo)"),
    ("Sterownik_lasera", "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical"):
        ("ZL262-2SG", "TME", "?", "listwa goldpin 1x2 2,54 THT"),
    ("LED_1050nm", "LED_THT:LED_D5.0mm"):
        ("—", "DNP", "OK",
         "REZERWA, nieobsadzone. Emiter 1050 nm w obudowie 5 mm nie istnieje; "
         "BPW34S ma 55% czulosci przy 1050 nm -> kanal 4 obsluguje laser na X6"),
    ("LED_OK", "LED_THT:LED_D3.0mm"):
        ("L-934SGD", "TME", "OK",
         "Kingbright super zielona 3 mm, 40-60 mcd, 60 st.; STAN 0 szt. w TME "
         "(15000 w mag. zewn.) -> zamowic wczesniej"),
    ("LED_BLOKADA", "LED_THT:LED_D3.0mm"):
        ("L-934SRD-J4", "TME", "OK",
         "Kingbright super czerwona 3 mm, 600-1500 mcd, 40 st.; 11079 szt. "
         "(wybrana zamiast L-934ID: 8-50 mcd, ~20x ciemniejsza)"),
    ("220R", "Resistor_SMD:R_0805_2012Metric"):
        ("SMD0805-220R-1%", "TME", "?",
         "RoyalOhm 0805 1%; MOQ 100 szt. ZAMOWIC 4 szt. (R_LED4 nie montowany)"),
}

SRC_TXT = {"TME": "TME", "KUP_OSOBNO": "kup osobno", "DNP": "DNP"}


def groups():
    g = collections.OrderedDict()
    for ref, val, fp, desc in design.COMPONENTS:
        g.setdefault((val, fp), []).append((ref, desc))
    return g


def qty(refs):
    return sum(1 for r, _ in refs if r not in DNP)


def main():
    g = groups()
    total = sum(len(v) for v in g.values())
    total_order = sum(qty(v) for v in g.values())
    lines = []
    A = lines.append

    A("=" * 100)
    A(" LISTA ZAKUPOWA NIR-TIA  -  BOM v6.1  (wersja czysta, jedna tabela)")
    A("=" * 100)
    A(" Plytka:  nir_tia_pcb/NIR_TIA_DRAFT.kicad_pcb")
    A(f" Commit:  {COMMIT}      md5 plytki: {MD5}      DRC: 0 naruszen / 0 niepodlaczonych")
    A(f" Pozycji BOM: {len(g)}   elementow na plytce: {total}   DO ZAMOWIENIA: {total_order}")
    A(" NIE OBSADZANE (DNP): X7 (rezerwa 1050 nm) + R_LED4 (jego ogranicznik)")
    A(" Zasada: ilosci i ref-y generowane z tools/design.py -> gen_bom_v6.py (nie przepisywane recznie)")
    A("")
    A(" LEGENDA kolumny 'TME':  OK = symbol sprawdzony na tme.eu (2026-12-11, BOM_v6_zrodla.md)")
    A("                         ?  = nazwa wg konwencji TME, potwierdz przy podpowiedzi")
    A("                         -  = nie kupujesz w TME (patrz sekcja B / C)")
    A("                         *  = element na plytce, ale NIE MONTOWANY (DNP)")
    A("")
    A("=" * 100)
    A(" TABELA GLOWNA")
    A("=" * 100)
    A(f"{'#':>2}  {'REF':<34} {'WARTOSC / TYP':<20} {'OBUDOWA':<34} {'SZT':>3}  {'TME':<2}  SYMBOL TME")
    A("-" * 100)
    i = 0
    for (val, fp), refs in g.items():
        sym, src, ok, note = MAP.get((val, fp), ("???", "TME", "?", "BRAK MAPOWANIA"))
        i += 1
        reflist = ",".join(r + ("*" if r in DNP else "") for r, _ in refs)
        if len(reflist) > 33:
            reflist = reflist[:30] + "..."
        pkg = fp.split(":")[-1]
        symdisp = sym if src == "TME" else "-"
        A(f"{i:>2}  {reflist:<34} {val:<20} {pkg:<34} {qty(refs):>3}  {ok:<2}  {symdisp}")
        A(f"      ^ {note}")
    A("-" * 100)
    A(f"     RAZEM: {total_order} elementow do zamowienia "
      f"({total} na plytce minus {total - total_order} DNP) w {len(g)} pozycjach BOM")
    A("     + 4 otwory montazowe M3 (nie sa elementem BOM - wiercone w plytce)")
    A("")
    A("=" * 100)
    n_sec_a = sum(1 for (v, f), refs in g.items()
                  if MAP.get((v, f), ("", "TME", "", ""))[1] == "TME" and qty(refs) > 0)
    A(f" SEKCJA A  -  SYMBOLE DO WKLEJENIA W TME ({n_sec_a} pozycji, kolejno)")
    A("=" * 100)
    A(" TME nie ma importu listy tekstowej: wklejaj po jednym w wyszukiwarke")
    A(" albo w pole 'szukaj wielu' (symbole po przecinku).")
    A("")
    n = 0
    for (val, fp), refs in g.items():
        sym, src, ok, note = MAP.get((val, fp), ("???", "TME", "?", ""))
        if src != "TME" or qty(refs) == 0:
            continue
        n += 1
        A(f"{n:>2}. {sym:<24} x{qty(refs):<3} {'OK' if ok == 'OK' else '? '}  "
          f"({val}, {fp.split(':')[-1]})")
    A("")
    A(f"     pozycji do wklejenia: {n}")
    A("")
    A("=" * 100)
    A(" SEKCJA B  -  KUP OSOBNO (poza TME)")
    A("=" * 100)
    A(" B1  K1   przekaznik SRD-05VDC-SL-C (SANYOU, 5 V, SPDT Form C, THT)      x1")
    A("          BRAK w ofercie TME (jest tylko plytka MIKROE-3357 z tym przekaznikiem).")
    A("          Pinout plytki: 1=COM  2=cewka  3=styk  4=styk  5=cewka (pady 2 i 5 cienkie")
    A("          2,5 mm = cewka, pady 1/3/4 grube 3,0 mm = styki).")
    A("          MONTAZ (wymagane): sprawdzic multimetrem przejscie 1-3 i 1-4 PRZED i PO")
    A("          podaniu 5 V na cewke (2-5). W plytce K1.3 = GND jest traktowany jako NO;")
    A("          jesli w sztuce 3 = NC, to po zadzialaniu cewki styk 1-3 sie rozewrze i laser")
    A("          ZGASNIE zamiast zaswiecic - logika odwrocona, nadal bezpieczna (bez")
    A("          interlocku laser nie swieci w zadnym wariancie), ale funkcjonalnie zla.")
    A("          D5 (1N4148W-7-F) jest w tabeli glownej i obowiazkowo wlutowac.")
    A("")
    A(" B2  U3   modul ADS1115 (16 bit, I2C, 1x10 goldpin 2,54)                x1")
    A("          Modul uzytkownika (zdjecie w dokumentacji). Modul ma wlasny LDO i dzielnik -")
    A("          dlatego na plytce NIE ma LD1117.")
    A("")
    A(" B3  X1   modul ESP32 DevKit 38-pin (2x19, 2,54)                         x1")
    A("          Modul uzytkownika (jedyny posiadany element). Raster rzedow: patrz P1.")
    A("")
    A(" B4  X6   modul lasera 980/1050 nm (zlacze 2-pin jest na plytce)         x1")
    A("          Kup sam modul. Kanal 4 mierzy przez BPW34S (55% czulosci przy 1050 nm).")
    A("")
    A("=" * 100)
    A(" SEKCJA C  -  POZYCJE DO DECYZJI / RYZYKA DOSTAWY")
    A("=" * 100)
    A(" C1  X7 'LED 1050 nm' - DECYZJA PRZYJETA: nieobsadzone (rezerwa).")
    A("     Emiter 1050 nm w obudowie 5 mm nie istnieje w ofercie. R_LED4 NIE montowac,")
    A("     dlatego 220R: 5 szt. na plytce -> 4 szt. do zamowienia.")
    A("     Uzasadnienie z noty BPW34S: 55% czulosci wzglednej przy 1050 nm, wiec kanal 4")
    A("     z laserem na X6 ma sens bez diody 1050 nm na plytce.")
    A("")
    A(" C2  D5 1N4148W-7-F (DIODES) - symbol istnieje, ale 0 szt. w magazynie TME.")
    A("     Zamiennik SOD-123: MMSD4148T1G (onsemi) - do potwierdzenia.")
    A("     NIE brac SOD-323 / SOD-123FL - inny footprint.")
    A("")
    A(" C3  U1/U2 LMC6482AIMX/NOPB - w TME 1 szt. Zamowic 2 szt. z zapasem.")
    A("     NIE brac LMC6482AIN (PDIP) - na plytce jest SO8.")
    A("")
    A(" C4  Pasywki - symbole standaryzowane TME (SMD0805-..., CC0603...) z MOQ 100 szt.")
    A("     Ekwiwalenty producenckie (np. Yageo RC0805FR-0710KL) nie sa osobnymi pozycjami.")
    A("")
    A(" C5  X8 L-934SGD (zielona) - 0 szt. w magazynie TME, 15000 w mag. zewnetrznym.")
    A("     Zamowic wczesniej; alternatywa na juz: L-934GD (zwykla zielona, ciemniejsza).")
    A("")
    A(" C6  X9 - WYBRANA L-934SRD-J4 (super czerwona, 600-1500 mcd, 40 st., 11079 szt.),")
    A("     a NIE L-934ID (8-50 mcd, 60 st.). Powod: ~20x wyzsza jasnosc przy tym samym")
    A("     pradzie (220R od 3,3 V daje ok. 6 mA), sygnal BLOKADA musi byc widoczny.")
    A("     L-934ID zostaje jako zamiennik awaryjny (40061 szt. w TME).")
    A("")
    A("=" * 100)
    A(" SEKCJA D  -  ZMIANY W v6.1 WOBEC v6 (recenzja z 2026-12-07)")
    A("=" * 100)
    A(" D1  X4: opis 880 nm -> 890 nm (nota Vishay TSHF5410: lambda_d = 890 nm).")
    A(" D2  X9: L-934ID -> L-934SRD-J4 (super czerwona).")
    A(" D3  X8: L-934GD -> L-934SGD (super zielona, para z X9).")
    A(" D4  TSAL6400: potwierdzone MOQ 1 / 3306 szt. - MOQ 4000 dotyczylo innej paczki.")
    A(" D5  X7: nieobsadzone (rezerwa); R_LED4 nie montowany; 220R 4 szt.")
    A(" D6  K1: dopisana uwaga montazowa o sprawdzeniu NO/NC multimetrem (sekcja B1).")
    A(" D7  Naglowek Sekcji A liczony automatycznie (byl '16', realnie 23 -> teraz poprawnie).")
    A(" D8  Oznaczenie OK wylacznie dla symboli sprawdzonych na tme.eu (11 z 27 grup).")
    A("")
    A(" P1  BLOKADA (nie BOM): rozstaw rzedow X1 = 22,86 mm w plytce 6d1762e.")
    A("     Czeka na pomiar suwmiarka. 22,86 -> zostaje 6d1762e; 25,40 -> galaz")
    A("     arena/variant-25.4mm; inny wynik -> stop i poprawa footprintu.")
    A("")

    txt = "\n".join(lines) + "\n"
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(txt)
    print(f"zapisano: {os.path.normpath(OUT)}  ({len(txt)} B, {txt.count(chr(10))} linii)")
    print(f"pozycji BOM: {len(g)}, elementow: {total}, do zamowienia: {total_order}, "
          f"DNP: {sorted(DNP)}")

    refs_board = [c[0] for c in design.COMPONENTS]
    refs_bom = [r for refs in g.values() for r, _ in refs]
    assert sorted(refs_board) == sorted(refs_bom), "BOM nie pokrywa ref-ow plytki!"
    assert len(refs_bom) == len(set(refs_bom)), "duplikat ref w BOM!"
    missing = [(v, f) for (v, f) in g if (v, f) not in MAP]
    print(f"KONTROLA pokrycia: ref-ow plytki {len(refs_board)} / w BOM {len(refs_bom)} -> OK")
    print(f"KONTROLA mapowania: pozycji bez mapy TME: {len(missing)} {missing if missing else ''}")
    ok_syms = sorted({v[0] for v in MAP.values() if v[2] == "OK" and v[0] not in ("BRAK", "—")})
    print(f"KONTROLA 'OK': {len(ok_syms)} symboli sprawdzonych: {', '.join(ok_syms)}")
    print(f"KONTROLA DNP: {[r for r in refs_bom if r in DNP]} -> "
          f"qty: {[(val, qty(refs)) for (val, _), refs in g.items() if val in ('220R', 'LED_1050nm')]}")


if __name__ == "__main__":
    main()
