#!/usr/bin/env python3
"""Scala wszystkie eksporty RTDB (google_drive/akwarium-*export*.json) w jedna serie minutowa.
Rekordy deduplikowane po (sesja, ts). Zwraca tablice numpy posortowane po czasie."""
import json, glob, datetime
import numpy as np
from model_pieca import ueff

def L(ts): return datetime.datetime.utcfromtimestamp(ts) + datetime.timedelta(hours=1)   # czas lokalny (CET)

def wczytaj_wszystko(wzorzec="../google_drive/akwarium-367be-default-rtdb-*export*.json"):
    recs = {}
    for f in sorted(glob.glob(wzorzec)):
        d = json.load(open(f))
        def zbierz(obj):
            for k, v in obj.items():
                if isinstance(v, dict) and 'ts' in v and 'a' in v:
                    recs[(k.split('-')[0], v['ts'])] = v
                elif isinstance(v, dict):
                    zbierz(v)   # eksport calego /piec/telemetry/1m: {"01": {sesja-seq: {...}}, "02": ...}
        zbierz(d)
    rows = sorted(recs.values(), key=lambda r: r['ts'])
    ts = np.array([r['ts'] for r in rows])
    T = np.array([r['a'][2] / 10 for r in rows]); R = np.array([r['a'][4] / 10 for r in rows])
    P = np.array([r['state'] & 1 for r in rows]); K = np.array([r['k'] for r in rows]); S = np.array([r['s'] for r in rows])
    U = np.array([ueff(k, s) for k, s in zip(K, S)])
    pi = np.array(['zd_u' in r for r in rows])
    # [3.58.41] zd_v (trend K/h co minute), zd_d / zd_skok (tylko w probce po nauce poprawki czujnika) — NaN gdy brak
    V = np.array([r.get('zd_v', np.nan) for r in rows], dtype=float)
    D = np.array([r.get('zd_d', np.nan) for r in rows], dtype=float)
    SK = np.array([r.get('zd_skok', np.nan) for r in rows], dtype=float)
    MIX = np.array([(r['state'] >> 3) & 1 for r in rows])   # mieszadlo (bit 3 state)
    return dict(ts=ts, T=T, R=R, P=P, K=K, S=S, U=U, pi=pi, V=V, D=D, SK=SK, MIX=MIX, rows=rows)

def odcinki_ciagle(ts, max_dziura_s=150, min_dl=60):
    """Indeksy [start, stop) odcinkow bez dziur > max_dziura_s i dluzszych niz min_dl probek."""
    out = []; s = 0
    for i in range(1, len(ts) + 1):
        if i == len(ts) or ts[i] - ts[i - 1] > max_dziura_s:
            if i - s >= min_dl: out.append((s, i))
            s = i
    return out

if __name__ == '__main__':
    d = wczytaj_wszystko()
    print(len(d['ts']), "probek", L(d['ts'][0]), "..", L(d['ts'][-1]))
    for a, b in odcinki_ciagle(d['ts']):
        print(f"  {L(d['ts'][a]):%m-%d %H:%M} .. {L(d['ts'][b-1]):%m-%d %H:%M}  n={b-a:5d}  PI={d['pi'][a:b].mean()*100:3.0f}%  T sr={d['T'][a:b].mean():.1f}")
