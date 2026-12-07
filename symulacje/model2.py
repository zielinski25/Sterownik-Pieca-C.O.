#!/usr/bin/env python3
"""[03.12] Model pieca nr 2 — zgodny z profilem cyklu pompy z danych (bez 'artefaktu stygnacego czujnika').
Krok 1 min:
  F   <- F + ((leak0 + (1-leak0)*u) * G - F) / tauF        moc ognia idzie za powietrzem z opoznieniem
  Tb  <- Tb + F - b*(Tb-20) - Cp/tauMix                      woda w kotle; Cp = 'zimna porcja' z powrotu, miesza sie przez tauMix
  Cp  <- Cp*(1-1/tauMix) + (c*(Tb-R) gdy pompa)              1 min pompy wpycha porcje zimnej wody na dol kotla
  Tm  =  Tb + delta*bump(t_od_startu_pompy)                  czujnik na wyjsciu: krotki podskok (~+0,8 K) tuz po starcie pompy
bump: 0 przed, 0,6 w min 0, 1,0 w min 1-2, potem exp(-(t-2)/3).
"""
import math, numpy as np

def bump(tp):
    if tp < 0: return 0.0
    if tp < 1: return 0.6
    if tp <= 2: return 1.0
    return math.exp(-(tp - 2) / 3.0)

def symuluj(theta, U, P, R, T0, seg, nseg):
    b, c, tauF, tauMix, leak0, delta = theta[:6]; G = theta[6:6 + nseg]
    n = len(U); Tb = T0; F = (leak0 + (1 - leak0) * U[0]) * G[seg[0]]; Cp = 0.0; tp = 99.0
    out = np.empty(n)
    for i in range(n):
        F += ((leak0 + (1 - leak0) * U[i]) * G[seg[i]] - F) / max(tauF, 1.0)
        if i > 0:
            Tb += F - b * (Tb - 20) - Cp / tauMix
            Cp *= (1 - 1 / tauMix)
            if P[i - 1]: Cp += c * (Tb - R[i - 1])
        if P[i]: tp = 0.0 if (i == 0 or not P[i - 1]) else tp + 1
        else: tp += 1
        out[i] = Tb + delta * bump(tp)
    return out
