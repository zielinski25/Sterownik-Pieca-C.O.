#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
analiza_plamki.py - PLIK HISTORYCZNY. NIE UZYWAC JEGO LICZB (oznaczony w wer. 8).

!!! OSTRZEZENIE !!!
Zaden generator ani dokument nie korzysta z tego pliku (sprawdzone grep-em).
Zostaje jako zapis historii rozdzialu 8 dokumentu 03.

CZYM JEST NIE AKTUALNY:
  (1) H_WORK = 12,0 mm - poprawna droga to 12,25 mm (PTFE 0,25 + szklo
      2 x 1 + 10 mm powietrza). Roznica 2 %.
  (2) "plamka fi 30 mm dla wszystkich kanalow" - ta geometria NIE ISTNIEJE
      w projekcie. Kazdy kanal ma inna plamke, a liczy je optyka_mc.py
      z pierscieniem diod R = 10 mm.
  (3) D_LED = 30 mm jako "zalozenie symulacji" - nieaktualne.

GDZIE SA AKTUALNE LICZBY: stale_projektu.py (pole "ziaren" per kanal)
i optyka_mc.py (r50 / r90 / pokrycie).

--- ponizej oryginalny opis ---
analiza_plamki.py - ile ziaren widzi kazdy kanal i co z tego wynika.

PROBLEM: symulacja zakladala plamke fi 30 mm dla WSZYSTKICH kanalow.
Ale laser LCU982561A ma wiazke 13 x 35 stopni - na ziarnie 12 mm nizej
daje to plamke 2,7 x 7,6 mm, czyli wielkosci JEDNEGO ziarna.

Ziarna roznia sie wilgotnoscia (literatura: SD 2,0-2,7 % miedzy ziarnami).
Jesli mierzysz 3 ziarna, to blad losowania wynosi 1,2 %. Jesli 118 - 0,18 %.

Wynik: dokumentacja/03_BILANS_DOKLADNOSCI.pdf, rozdzial 8.
"""
import math

# ---------------------------------------------------------------- dane
H_WORK = 12.0            # mm, okno nad ziarnem (z projektu obudowy)
TH_LASER = (13.0, 35.0)  # stopnie, nota LCU982561A (prostopadle / rownolegle)
D_LED = 30.0             # mm, plamka LED (zalozenie symulacji)

# ziarno pszenicy: 6-8 x 3-4 x 2-3 mm -> pole rzutu ~6 mm2
A_KERNEL = 6.0           # mm2

# literatura (Maghirang 2006 / USDA ARS):
SD_KERNEL_MC = 2.0       # % - odchylenie wilgotnosci MIEDZY ziarnami
SECV_SINGLE = 0.25       # % - blad modelu dla POJEDYNCZEGO ziarna

# sprawnosc zbioru zmierzona MC (mc_optyka.py, 400 000 promieni)
MC_SPOT = {6.0: 0.01326, 12.0: 0.01117, 20.0: 0.00850, 30.0: 0.00553}


def spot_laser():
    """Plamka lasera: elipsa z katow wiazki."""
    a = H_WORK * math.tan(math.radians(TH_LASER[0] / 2))
    b = H_WORK * math.tan(math.radians(TH_LASER[1] / 2))
    return a, b


def eta_for_spot(d_mm):
    """Interpolacja sprawnosci zbioru z wynikow Monte Carlo."""
    xs = sorted(MC_SPOT)
    if d_mm <= xs[0]:
        return MC_SPOT[xs[0]]
    if d_mm >= xs[-1]:
        return MC_SPOT[xs[-1]]
    for i in range(len(xs) - 1):
        if xs[i] <= d_mm <= xs[i + 1]:
            t = (d_mm - xs[i]) / (xs[i + 1] - xs[i])
            return MC_SPOT[xs[i]] * (1 - t) + MC_SPOT[xs[i + 1]] * t
    return MC_SPOT[xs[-1]]


def err_total(n_kernels, eta_rel=1.0):
    """Blad calkowity: model pojedynczego ziarna + losowanie N ziaren.

    eta_rel < 1 oznacza, ze sygnal jest slabszy -> blad elektroniki rosnie,
    ale przy zapasie 5486x jest to wciaz pomijalne, wiec go nie liczymy.
    """
    samp = SD_KERNEL_MC / math.sqrt(max(n_kernels, 1))
    return math.sqrt(SECV_SINGLE ** 2 + samp ** 2), samp


def main():
    a, b = spot_laser()
    area_laser = math.pi * a * b
    n_laser = area_laser / A_KERNEL
    area_led = math.pi * (D_LED / 2) ** 2
    n_led = area_led / A_KERNEL

    print("=" * 74)
    print(" 1. ILE ZIAREN WIDZI KAZDY KANAL")
    print("=" * 74)
    print("Laser: wiazka %.0f x %.0f st., wysokosc %.0f mm" % (TH_LASER[0], TH_LASER[1], H_WORK))
    print("  polowa szerokosci: %.2f x %.2f mm -> plamka %.1f x %.1f mm"
          % (a, b, 2 * a, 2 * b))
    print("  pole %.1f mm2 -> ok. %.1f ziarna" % (area_laser, n_laser))
    print("LED fi %.0f mm:" % D_LED)
    print("  pole %.0f mm2 -> ok. %.0f ziaren" % (area_led, n_led))
    print("  => LED widzi %.0fx wiecej ziaren niz laser" % (n_led / n_laser))
    print()

    print("=" * 74)
    print(" 2. CO Z TEGO WYNIKA - BLAD LOSOWANIA")
    print("=" * 74)
    print("Literatura (Maghirang 2006, USDA ARS, 4 spektrometry):")
    print("  wilgotnosc MIEDZY ziarnami: SD = %.1f %% (CV 18-24 %%)" % SD_KERNEL_MC)
    print("  blad modelu dla POJEDYNCZEGO ziarna: SECV = %.2f %%" % SECV_SINGLE)
    print()
    print(" %-22s %10s %12s %12s" % ("konfiguracja", "ziaren", "blad losow.", "blad totalny"))
    for name, n in (("laser (dzis)", n_laser),
                    ("laser + dyfuzor fi 20", math.pi * 100 / A_KERNEL),
                    ("laser + dyfuzor fi 25", math.pi * 156.25 / A_KERNEL),
                    ("LED fi 30 (dzis)", n_led)):
        tot, samp = err_total(n)
        print(" %-22s %10.0f %11.2f %% %11.2f %%" % (name, n, samp, tot))
    print()

    print("=" * 74)
    print(" 3. CENA ROZWIĄZANIA - czy stracimy sygnal")
    print("=" * 74)
    print("Rozproszenie wiazki zwieksza plamke, ale zmniejsza sprawnosc zbioru")
    print("(dalsze punkty sa dalej od detektora). Zysk i strata:")
    print()
    print(" %-10s %12s %14s %12s" % ("plamka", "zbior", "sygnal", "blad losow."))
    base_eta = eta_for_spot(2 * b)
    base_n = n_laser
    for d in (7.6, 12.0, 16.0, 20.0, 25.0, 30.0):
        eta = eta_for_spot(d)
        n = math.pi * (d / 2) ** 2 / A_KERNEL
        tot, samp = err_total(n)
        sig = eta / base_eta
        print(" %-10s %11.3f %% %13.2fx %11.2f %%"
              % ("fi %.1f mm" % d, eta * 100, sig, samp))
    print()
    print("WNIOSEK: rozproszenie wiazki z fi 7,6 do fi 20 mm kosztuje")
    print("%.1fx sygnalu, ale poprawia blad losowania z %.2f %% do %.2f %%."
          % (eta_for_spot(7.6) / eta_for_spot(20.0),
             err_total(n_laser)[1], err_total(math.pi * 100 / A_KERNEL)[1]))
    print("Zapas elektroniki to 5486x, wiec te %.1fx straty nie ma znaczenia."
          % (eta_for_spot(7.6) / eta_for_spot(20.0)))
    print()

    print("=" * 74)
    print(" 4. JAK ROZPROSZYĆ - dyfuzor z PTFE (juz jest w BOM!)")
    print("=" * 74)
    print("PTFE 1 mm jest doskonalym dyfuzorem (to ten sam material, z ktorego")
    print("robi sie Spectralon) - i juz mamy go na wzorzec bialy. Krazek fi 10 mm")
    print("przed laserem rozprasza wiazke do stozka ~+/-40 st., co przy 12 mm")
    print("daje plamke ok. fi 20 mm. Koszt: 0 zl, bo material jest w BOM.")
    print()
    print("UWAGA: dyfuzor oslabia wiazke o ok. 50 %% (odbicie wstecz + strata).")
    print("To dodatkowe 2x mniej sygnalu - razem 5x. Nadal w granicach zapasu.")
    print()

    print("=" * 74)
    print(" 5. REKOMENDACJA")
    print("=" * 74)
    tot_l, _ = err_total(n_laser)
    tot_d, _ = err_total(math.pi * 100 / A_KERNEL)
    print("Kanal laserowy (Ch3) DZIS: blad losowania %.2f %% - to wiecej niz" % tot_l)
    print("caly pozostaly budzet (+-1,7 %). Laser mierzy praktycznie 3 ziarna.")
    print()
    print("Decyzja: dodac krazek PTFE fi 10 mm jako dyfuzor przed laserem.")
    print("Efekt: blad losowania %.2f %% zamiast %.2f %%, czyli blad totalny" % (err_total(math.pi*100/A_KERNEL)[1], err_total(n_laser)[1]))
    print("%.2f %% zamiast %.2f %%. Koszt 0 zl (material w BOM)." % (tot_d, tot_l))
    print("Bez tego Ch3 nie ma sensu jako kanal pomiarowy -")
    print("moze byc co najwyzej kanalem odniesienia.")
    print()
    print("ALTERNATYWA bez ingerencji w optyke: uśrednic 6 pomiarow obracajac")
    print("kubek o 60 stopni. To tez dziala (6 x ~3 ziarna = 18 ziaren), ale")
    print("wymaga obrotu i wydluza pomiar 6x. Dyfuzor jest lepszy.")


if __name__ == "__main__":
    main()
