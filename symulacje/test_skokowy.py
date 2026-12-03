#!/usr/bin/env python3
"""[03.12] Analiza TESTU SKOKOWEGO (otwarta petla) -> model K, tau, theta -> nastawy PI wg SIMC (Skogestad 2003).
Uzycie:  python3 test_skokowy.py "2026-12-04 11:00" "2026-12-04 13:30"
  (czas lokalny: start skoku serw i koniec obserwacji; dane z google_drive/*export*.json + grudzien)
Procedura testu (w dzien, przy paleniu ustabilizowanym, tryb serw RECZNY):
  1. ustaw klapa/syberek tak, by T trzymala sie ~50 C przez >= 60 min bez ruchu serw;
  2. jednym ruchem otworz klape o ~30 stopni serwa (du ~ +0,15) i NIE ruszaj serw przez 90-120 min;
  3. (opcjonalnie) wroc do poprzedniej pozycji i obserwuj kolejne 90 min.
Skrypt: usrednia T po cyklu pompy (21 min), dopasowuje odpowiedz 1. rzedu z opoznieniem i liczy
  Kc = tau / (K (tauc+theta)),  tauI = min(tau, 4 (tauc+theta)),  tauc = theta  (SIMC, 'tight')
  oraz wersje lagodna tauc = 2 theta; przelicza na ZD_PI_KP (= Kc) i ZD_PI_KI (= Kc/tauI)."""
import sys, datetime, numpy as np
from scipy.optimize import least_squares
import dane
def main():
    t_start = datetime.datetime.fromisoformat(sys.argv[1]) - datetime.timedelta(hours=1)
    t_end = datetime.datetime.fromisoformat(sys.argv[2]) - datetime.timedelta(hours=1)
    d = dane.wczytaj_wszystko()
    ts = d['ts']; m = (ts >= t_start.replace(tzinfo=datetime.timezone.utc).timestamp() - 1800) & (ts <= t_end.replace(tzinfo=datetime.timezone.utc).timestamp())
    # [03.12 po tescie] srednia 21-min liczona na CALYM szeregu przed maska - 'same' z zerami na brzegach
    # zanizalo m21 w oknie 'przed skokiem' (T0 wychodzilo 47 zamiast 54)
    m21 = np.convolve(d['T'], np.ones(21) / 21, mode='same')[m]
    T = d['T'][m]; U = d['U'][m]; t = (ts[m] - t_start.replace(tzinfo=datetime.timezone.utc).timestamp()) / 60
    u0 = np.median(U[t < 0]); u1 = np.median(U[t > 5]); du = u1 - u0
    T0 = np.mean(m21[(t > -30) & (t < -10)])
    print(f"u: {u0:.3f} -> {u1:.3f} (du {du:+.3f}); T przed skokiem {T0:.2f} C; probek po skoku {int((t>0).sum())}")
    sel = t > 10   # srednia 21-min jest centrowana: pierwsze 10 min po skoku zawieraja 'przed'
    def model(p):
        K, tau, th, drift = p
        tt = t[sel]; y = np.where(tt > th, K * du * (1 - np.exp(-(tt - th) / tau)), 0.0) + drift * tt
        return y - (m21[sel] - T0)
    r = least_squares(model, [30, 60, 10, 0.0], bounds=([0, 5, 0, -0.1], [300, 600, 60, 0.1]))
    K, tau, th, drift = r.x
    print(f"model: K = {K:.1f} K na 1,0 u  ({K*0.1:.2f} K na 0,1 u),  tau = {tau:.0f} min,  theta = {th:.0f} min, dryf {drift*60:+.2f} K/h, RMS {np.sqrt(np.mean(model(r.x)**2)):.2f} K")
    for nazwa, tauc in (("SIMC 'tight' (tauc = theta)", th), ("SIMC lagodny (tauc = 2 theta)", 2 * th), ("SIMC bardzo lagodny (tauc = 3 theta)", 3 * th)):
        Kc = tau / (K * (tauc + th)); tauI = min(tau, 4 * (tauc + th))
        print(f"  {nazwa:38s}: Kc = {Kc:.3f} 1/K  tauI = {tauI:.0f} min  ->  ZD_PI_KP = {Kc:.3f}, ZD_PI_KI = {Kc/tauI:.4f}")
    print("  (dzis w firmware: ZD_PI_KP 0,08, ZD_PI_KI 0,004 -> tauI = 20 min)")
if __name__ == '__main__': main()
