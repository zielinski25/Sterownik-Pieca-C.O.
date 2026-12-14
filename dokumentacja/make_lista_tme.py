#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
make_lista_tme.py - generuje LISTA_TME_do_wklejenia.txt.

PO CO: uzytkownik sklada zamowienie w TME po usunieciu koszyka i chce liste
do wklejenia, a nie tabele do przepisywania. Reczne przepisywanie listy
zakupowej to dokladnie ten blad, ktory przezyl w dokumencie 01 (10 Ohm
zamiast PR01-36R) - dlatego lista jest GENEROWANA z jednego zdefiniowanego
tutaj zbioru, a nie pisana drugi raz obok ZMIANY_W_ZAKUPACH.md.

Uruchomienie:  python3 dokumentacja/make_lista_tme.py
"""

import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "LISTA_TME_do_wklejenia.txt")

# (symbol TME, nazwa, ilosc, cena_brutto_zl, uwaga)
# Kolejnosc = kolejnosc wklejania w wyszukiwarke TME.
POZYCJE = [
    # --- polprzewodniki ---
    ("BPW34", "fotodioda PIN 430-1100 nm", 1, 4.43,
     "JEDEN detektor wspolny. Nie kupowac drugiego - miejsce na padzie jest darmowe"),
    ("LMC6482IN/NOPB", "wzmacniacz 2x CMOS DIP-8", 1, 23.42,
     "jeden TIA, nie cztery"),
    ("TSHF5410", "LED IR 890 nm", 1, 2.20, "Ch1"),
    ("TSAL6400", "LED IR 940 nm", 2, 2.12, "Ch2 + zapas"),
    ("LCU982561A", "laser 975 nm 25 mW TO-18", 1, 33.46,
     "KLASA 3B - okulary przy uruchomieniu!"),
    ("LM317BT", "stabilizator pradowy TO-220", 1, 1.50, "zrodlo pradowe lasera"),
    ("DS18B20", "termometr 1-Wire, wersja hermetyczna", 1, 10.00,
     "temperatura ziarna - wymog USDA Handbook 44"),
    # --- rezystory mocy ---
    ("PR01-36R", "36 Ohm / 1 W", 1, 0.60,
     "naped Ch1/Ch2 -> 94 mA. NIE 10 Ohm (1,16 W w rezystorze 1 W = spalenie)"),
    ("PR02-15R", "15 Ohm / 2 W", 2, 0.97, "szeregowo = 30 Ohm, nastawa lasera"),
    ("PR02-22R", "22 Ohm / 2 W", 2, 0.97, "rownolegle = 11 Ohm, naped Ch4"),
    # --- rezystory male ---
    ("4,7k 1%", "rezystor 4,7 kOhm 1% 0,25 W", 2, 0.10,
     "Rf TIA + podciagajacy 1-Wire"),
    ("1k 1%", "rezystor 1 kOhm 1% 0,25 W", 2, 0.10, "dzielniki"),
    ("100R 1%", "rezystor 100 Ohm 1% 0,25 W", 2, 0.10, "zworki Rf"),
    ("10k 1%", "rezystor 10 kOhm 1% 0,25 W", 2, 0.10, "dzielniki"),
    ("270R 1%", "rezystor 270 Ohm 1% 0,25 W", 2, 0.10, "bazy kluczy"),
    ("36R 1%", "rezystor 36 Ohm 1% 0,25 W", 2, 0.10, "bazy kluczy"),
    # --- kondensatory ---
    ("220p C0G", "kondensator 220 pF C0G/NP0", 2, 0.40,
     "kompensacja TIA. C0G OBOWIAZKOWO, nie X7R"),
    ("100n", "kondensator 100 nF ceramiczny", 8, 0.10, "odsprzeganie"),
    ("10u", "kondensator 10 uF elektrolit", 4, 0.30, "filtrowanie"),
    ("100u 25V", "kondensator 100 uF / 25 V", 2, 0.60, "filtrowanie"),
    # --- klucze i zabezpieczenia ---
    ("BC337-40", "tranzystor NPN klucz", 4, 0.30, "Ch1/Ch2"),
    ("IRLZ44N", "MOSFET logic-level", 1, 2.50, "klucz Ch4"),
    ("BC547B", "tranzystor NPN", 2, 0.20, "pomocniczy"),
    ("BAT85S", "dioda Schottky 30 V", 2, 0.50, "klamra na wyjsciu TIA"),
    ("BAT42", "dioda Schottky 30 V", 2, 0.40, "zabezpieczenie lasera"),
    ("AO3401A", "P-MOSFET", 1, 0.60, "ochrona polaryzacji"),
    ("1N4007", "dioda 1000 V / 1 A", 2, 0.20, ""),
    ("L7805ACV", "stabilizator 5 V / 1 A", 1, 1.20, ""),
    # --- mechanika i drobnica ---
    ("SS-5GL", "mikroprzelacznik dzwigniowy", 1, 4.00, "interlock klapki"),
    ("RLB0912", "koralik ferrytowy", 2, 0.80, "tlumienie dzwonienia"),
    ("ICM-308-1-GT", "podstawka DIP-8", 2, 0.50, ""),
    # --- ADC (czesto poza TME, ale bywa) ---
    ("ADS1115", "modul ADC 16 bit I2C", 1, 20.00,
     "jesli brak w TME - msalamon 19,99 zl albo Allegro"),
]

# Czego NIE zamawiac - zeby nie wrocic z tym samym pytaniem
NIE_KUPOWAC = [
    ("Rezystory 10 MOhm / 20 MOhm", "Rf to 4,7 kOhm. 10 MOhm zatyka TIA"),
    ("Soczewka + oprawka", "ray tracing 400 000 promieni: 0,86x, pogarsza"),
    ("Drugi laser 980 nm", "25 mW zyje >10 000 h, pomiar trwa sekunde"),
    ("Miernik mocy optycznej", "fotodioda monitorujaca w laserze daje 1 V przy 25 mW"),
    ("Peltier / wentylator", "przyrost w obudowie 3,6 K, straty 1,65 W"),
    ("Lepszy wzmacniacz / ADC 24-bit", "zapas 24-283x, nie jest waskim gardlem"),
    ("PR02-27R", "MOQ 1000 szt. Zamiennik: 2 x PR02-15R"),
    ("Drugi BPW34", "przewidziec pad, kupic gdy kalibracja nie wyjdzie"),
    ("Zworka Rf 3,9 kOhm", "decyzja: jeden wspolny Rf + auto-gain PGA"),
]


def main():
    linie = []
    A = linie.append
    A("=" * 70)
    A(" LISTA ZAKUPOWA TME - DO WKLEJENIA")
    A(" Wygenerowane przez make_lista_tme.py - NIE edytowac recznie")
    A("=" * 70)
    A("")
    A("Koszyk w TME usuniety 8.12.2026, oferta NIE zlozona.")
    A("Wklejaj symbole po jednym do wyszukiwarki TME (TME nie ma importu")
    A("listy w formacie tekstowym) - albo wpisz po przecinku w pole")
    A("'szukaj wielu'.")
    A("")
    A("-" * 70)
    A(" SYMBOLE DO WYSZUKANIA (%d pozycji)" % len(POZYCJE))
    A("-" * 70)
    A("")
    A("  UWAGA: pierwsze 10 i ostatnie 2 pozycje to PRAWDZIWE symbole TME.")
    A("  Reszta (rezystory, kondensatory, diody male) to OPIS WARTOSCI,")
    A("  nie symbol katalogowy - TME ma ich wiele wariantow i trzeba")
    A("  wybrac konkretny (obudowa, tolerancja, moc).")
    A("")
    for i, (sym, _n, ile, _c, _u) in enumerate(POZYCJE, 1):
        A("%2d. %-18s x%d" % (i, sym, ile))
    A("")
    A("JEDNA LINIA (do wklejenia w pole wyszukiwania wielu pozycji):")
    A("")
    symbole = [p[0] for p in POZYCJE]
    # zawijanie, zeby linia byla czytelna takze w terminalu
    for i in range(0, len(symbole), 5):
        A("  " + ", ".join(symbole[i:i + 5]))
    A("")
    A("-" * 70)
    A(" SZCZEGOLY: ILE I PO CO")
    A("-" * 70)
    A("")
    for sym, naz, ile, cena, uwaga in POZYCJE:
        A("  %-18s x%-2d  %-34s %6.2f zl" % (sym, ile, naz, cena * ile))
        if uwaga:
            A("  %-18s      %s" % ("", uwaga))
    A("")
    suma = sum(c * i for _s, _n, i, c, _u in POZYCJE)
    A("  %-18s      %-34s %6.2f zl" % ("", "SUMA MOICH SZACUNKOW", suma))
    A("")
    A("  UCZCIWE OSTRZEZENIE O TEJ SUMIE:")
    A("  Ceny drobnicy (rezystory, kondensatory) to MOJE PRZYBLIZENIA,")
    A("  nie odczyt z TME. Strony TME sa z tej piaskownicy niedostepne")
    A("  (HTTP 000), wiec nie mialem jak ich sprawdzic.")
    A("  Wczesniejszy szacunek w ZMIANY_W_ZAKUPACH.md mowil ~180 zl,")
    A("  ten wychodzi %.2f zl. Roznica ~%.0f zl siedzi w drobnicy." % (suma, 180 - suma))
    A("  PRAWDA JEST W KOSZYKU TME, nie w tym pliku. Suma sluzy tylko")
    A("  do wychwycenia pomylki rzedu wielkosci (np. 1800 zl = zly Rf).")
    A("")
    A("  Laser LCU982561A jest w TME podany NETTO (33,46) - po VAT")
    A("  wychodzi wiecej niz w tym szacunku.")
    A("")
    A("-" * 70)
    A(" CZEGO NIE ZAMAWIAC (i dlaczego)")
    A("-" * 70)
    A("")
    for co, czemu in NIE_KUPOWAC:
        A("  NIE: %s" % co)
        A("       %s" % czemu)
        A("")
    A("-" * 70)
    A(" POZA TME")
    A("-" * 70)
    A("")
    A("  Waga 0,1 g (jubilerska, >=200 g)    ~60 zl   Allegro   ETAP 2")
    A("  Folia PTFE 0,1-0,25 mm             5-10 zl   sklep techniczny")
    A("  Miarka / suwmiarka, docisk, sloiki   ~40 zl   masz / market")
    A("  Waga 0,01 g                        ~120 zl   Allegro   ETAP 3")
    A("")
    A("  UWAGA: PTFE 1 mm i 4 mm z BOM sa ZA GRUBE na dyfuzor")
    A("  (1 mm przepuszcza 9 %). Potrzebna osobna cienka folia 0,1-0,25 mm.")
    A("")
    A("=" * 70)

    tekst = "\n".join(linie) + "\n"
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(tekst)
    print("OK -> %s  (%d pozycji, suma %.2f zl)" % (OUT, len(POZYCJE), suma))


if __name__ == "__main__":
    main()
