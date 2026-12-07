"""[05.12] Estymator „temperatura bez pompy”: w bieżącym cyklu pompy dopasowuje T(p) = B + v·p + A·KSZT[p]
(KSZT = zmierzony kształt artefaktu pompy, znormalizowany) metodą najmniejszych kwadratów z priorytetem
(prior) na A z zależności od (T − powrót). Zwraca B + v·p (odczyt oczyszczony z pompy) i v (trend °C/min).
Nadaje się na ESP32: 3 niewiadome, macierz 3×3, raz na minutę."""
import numpy as np
KSZT = np.array([0.86,1.11,1.09,1.01,0.90,0.76,0.59,0.39,0.18,-0.03,-0.22,-0.36,-0.48,-0.53,-0.55,-0.52,-0.43,-0.31,-0.13,0.07,0.31])
KSZT = KSZT / 1.0   # amplituda 1 = średni cykl z danych (górka +1,1, dołek −0,55)
class Estymator:
    def __init__(self, prior_w=2.0, a_prior=lambda dT: 1.0, maks_faza=21, lam=0.0):
        self.prior_w = prior_w; self.a_prior = a_prior; self.maks = maks_faza; self.lam = lam
        self.p = None; self.ys = []; self.pre = []; self.A = 1.0; self.v = 0.0; self.B = None
    def krok(self, T, pompa_start, dT=15.0):
        """T – odczyt, pompa_start – True w minucie startu pompy; dT – (T − powrót) do prioru. Zwraca (T_bez_pompy, v, A)."""
        if pompa_start:
            self.p = 0; self.ys = []; self.A0 = self.a_prior(dT)
            # baza i trend z ostatnich minut przed pompą (poza artefaktem)
            if len(self.pre) >= 3:
                x = np.arange(-len(self.pre), 0); c = np.polyfit(x, self.pre, 1); self.v0 = c[0]; self.B0 = c[1]
            else: self.v0 = 0.0; self.B0 = T - self.A0 * KSZT[0]
        if self.p is None or self.p >= self.maks:
            self.pre.append(T); self.pre = self.pre[-8:]
            self.p = None if self.p is None else self.p + 1
            self.v = np.polyfit(np.arange(len(self.pre)), self.pre, 1)[0] if len(self.pre) >= 3 else 0.0
            return T, self.v, self.A
        self.ys.append(T); n = len(self.ys); t = np.arange(n)
        # NK z priorem: minimalizuj Σ(y − B − v t − A k)^2 + w·(A − A0)^2 + w·(B − B0)^2 + 4w·(v − v0)^2
        X = np.c_[np.ones(n), t, KSZT[:n]]; W = np.diag([self.prior_w, 4 * self.prior_w, self.prior_w]) * (1 + self.lam * n)
        prior = np.array([self.B0, self.v0, self.A0])
        th = np.linalg.solve(X.T @ X + W, X.T @ np.array(self.ys) + W @ prior)
        self.B, self.v, self.A = th
        self.p += 1
        return self.B + self.v * (n - 1), self.v, self.A
