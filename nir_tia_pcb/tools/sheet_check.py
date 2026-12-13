# -*- coding: utf-8 -*-
"""
Detektor kółek na wygenerowanym arkuszu 1:1 (PNG). Dwie niezależne miary:

  A) metoda "pierścieniowa" — korelacja z wzorcem pierścienia (annulus).
     NIE zakłada, gdzie jest kółko: szuka maksimów w całym pasie. Odporna na to,
     że w środku kółka stoi cyfra (cyfra zasłania tylko wycinek pierścienia).
  B) metoda "plam" (connected components) — dokładnie ta, która złapała błąd:
     liczy spójne plamy tuszu i uznaje za kółko tylko taką, która jest pierścieniem
     (bbox ~ średnica, jasny środek). Jeśli cyfra zleje się z kółkiem, plama
     przestaje być pierścieniem i kółko WYPADA z liczby.

Arkusz jest poprawny tylko wtedy, gdy OBIE metody dają dokładnie n w każdym pasie
oraz gdy pasek skali ma 50,00 mm (±0,15 mm).
"""
import numpy as np
from scipy import ndimage

DPI = 300.0
MM = DPI / 25.4
D_PAD = 1.70            # mm, średnica kółka = otwór w płytce


def maska_koloru(arr, kolor, tol=60):
    r, g, b = (arr[:, :, i].astype(int) for i in range(3))
    return (abs(r - kolor[0]) + abs(g - kolor[1]) + abs(b - kolor[2]) < tol)


def maska_ciemna(arr, prog=160):
    """wszystko ciemniejsze niż prog (czarne napisy, kreski) — do pomiaru paska skali"""
    return arr.astype(int).mean(axis=2) < prog


def najdluzszy_ciag(mask, y0, y1, x0, x1):
    """najdłuższy ciągły poziomy przebieg tuszu w wierszach y0..y1, w mm"""
    best = 0.0
    for y in range(int(y0), int(y1)):
        xs = np.where(mask[y, int(x0):int(x1)])[0]
        if len(xs) < 2:
            continue
        naj = cur = 1
        for a, b in zip(xs, xs[1:]):
            cur = cur + 1 if b - a == 1 else 1
            naj = max(naj, cur)
        best = max(best, naj / MM)
    return best


def pomiar_paska(mask, y_probe_px, x0_mm, x1_mm):
    """mierzy pasek skali po ŚRODKACH skrajnych kresek (a nie po szerokości tuszu).
    Zwraca (odległość w mm, liczba kresek)."""
    xs = np.where(mask[int(y_probe_px), int(x0_mm * MM):int(x1_mm * MM)])[0]
    if len(xs) == 0:
        return 0.0, 0
    grupy, cur = [], [xs[0]]
    for a, b in zip(xs, xs[1:]):
        if b - a <= 2:
            cur.append(b)
        else:
            grupy.append(cur)
            cur = [b]
    grupy.append(cur)
    centra = [x0_mm * MM + sum(g) / len(g) for g in grupy]
    return (centra[-1] - centra[0]) / MM, len(grupy)


def _kernel(r_in, r_out):
    n = int(np.ceil(r_out)) + 1
    yy, xx = np.mgrid[-n:n + 1, -n:n + 1]
    rr = np.hypot(xx, yy)
    return ((rr >= r_in) & (rr <= r_out)).astype(float)


def metoda_pierscieni(mask, band, prog=0.60):
    y0, y1, x0, x1 = band
    sub = mask[y0:y1, x0:x1].astype(float)
    r = D_PAD / 2 * MM
    k = _kernel(r - 1.6, r + 1.6)
    score = ndimage.correlate(sub, k, mode="constant") / k.sum()
    mx = ndimage.maximum_filter(score, size=max(3, int(r * 1.2)))
    peaks = (score == mx) & (score > prog)
    lab, n = ndimage.label(peaks)
    cent = ndimage.center_of_mass(peaks, lab, range(1, n + 1))
    return sorted((x0 + c[1], y0 + c[0]) for c in cent)


def metoda_plam(mask, band):
    y0, y1, x0, x1 = band
    sub = mask[y0:y1, x0:x1]
    lab, n = ndimage.label(sub)
    dobre, zle = 0, []
    d = D_PAD * MM
    for i in range(1, n + 1):
        ys, xs = np.where(lab == i)
        if len(ys) < 30:
            continue                                    # drobiazgi: cyfry, kreski
        h, w = ys.max() - ys.min() + 1, xs.max() - xs.min() + 1
        cy, cx = int(round(ys.mean())), int(round(xs.mean()))
        jasny_srodek = not sub[max(0, cy - 2):cy + 3, max(0, cx - 2):cx + 3].any()
        if abs(w - d) < 0.25 * d and abs(h - d) < 0.25 * d and jasny_srodek:
            dobre += 1
        else:
            zle.append((w, h, int(len(ys))))
    return dobre, zle


def pasy(punkty, promien_mm=1.15):
    """punkty: lista (x_mm, y_mm) środków kółek -> jeden pas obejmujący je wszystkie"""
    xs = [p[0] for p in punkty]
    ys = [p[1] for p in punkty]
    m = promien_mm * MM
    return (int(min(ys) * MM - m), int(max(ys) * MM + m) + 2,
            int(min(xs) * MM - m), int(max(xs) * MM + m) + 2)


def sprawdz(arr, grupy):
    """grupy: lista dictów {nazwa, n, kolor, punkty[(x,y)_mm]}
    zwraca (ok, raport_tekstowy)"""
    ok = True
    linie = []
    for g in grupy:
        mask = maska_koloru(arr, g["kolor"])
        band = pasy(g["punkty"])
        a = metoda_pierscieni(mask, band)
        b, zle = metoda_plam(mask, band)
        n = g["n"]
        zgodne = "OK" if (len(a) == n and b == n) else "BŁĄD"
        if zgodne != "OK":
            ok = False
        linie.append("%-26s oczekiwane %2d | pierścienie %2d | plamy %2d  %s%s"
                     % (g["nazwa"], n, len(a), b, zgodne,
                        ("   odrzucone plamy: %s" % zle[:4]) if zle else ""))
        # kontrola pozycji: równy raster 2,54 mm
        if len(a) >= 2:
            xs = sorted(p[0] for p in a)
            kroki = [(b2 - a2) / MM for a2, b2 in zip(xs, xs[1:])]
            if kroki and abs(np.mean(kroki) - 2.54) > 0.03:
                ok = False
                linie.append("     rastr średnio %.3f mm — BŁĄD (ma być 2,54)" % np.mean(kroki))
    return ok, "\n".join(linie)
