#!/usr/bin/env python3
"""Naturalne zmiany klapy. Wyłącznie opis korelacji, nie test przyczynowy."""
import sys, contextlib, io, collections
import numpy as np
from analiza import read_rows, read_log, analyze
from dynamika import build_segments

def main():
    if len(sys.argv)!=3:raise SystemExit('Użycie: zdarzenia.py eksport.json log_ustawien.txt')
    base,events=read_log(sys.argv[2]);rows=read_rows(sys.argv[1])
    with contextlib.redirect_stdout(io.StringIO()): data=analyze(rows,base,events)
    segments=build_segments(data); bins=collections.defaultdict(list)
    for seg in segments:
        for i in range(15,len(seg)-31):
            prev=seg[i-1]['k'];new=seg[i]['k']; delta=new-prev
            if abs(delta)<10:continue
            # Explicit isolation: before and after the change, both actuators remain unchanged.
            # This may be a selected atypical subset and is not a randomized intervention.
            if any(s['k']!=prev or s['r'].get('s')!=seg[i-1]['r'].get('s') for s in seg[i-15:i]):continue
            if any(s['k']!=new or s['r'].get('s')!=seg[i]['r'].get('s') for s in seg[i:i+31]):continue
            if seg[i]['r'].get('s')!=seg[i-1]['r'].get('s'):continue
            if any(s['target']!=seg[i]['target'] for s in seg[i-15:i+31]):continue
            t0=seg[i]['temp']; rate=(seg[i-1]['temp']-seg[i-15]['temp'])/14
            after=seg[i+30]['temp']-t0
            bins['otwarcie' if delta>0 else 'zamkniecie'].append((delta,after,after-rate*30,str(seg[i]['time'].date()),seg[i]['time'],rate))
    for name,items in bins.items():
        d=np.array([[r[0],r[1],r[2]] for r in items]); print(name,'n',len(items),'dni',len({r[3] for r in items}), 'delta_k_med',round(float(np.median(d[:,0])),1),'delta_T_30_med',round(float(np.median(d[:,1])),2),'korekta_trendu_med',round(float(np.median(d[:,2])),2))
        for row in items[:5]:print(' przyklad',row[4], 'kat',row[0], 'delta T30',round(row[1],2),'po odjeciu trendu',round(row[2],2))
    if not bins:print('Brak izolowanych zmian przy zadanych kryteriach.')
    print('OSTRZEZENIE: Selekcja i sprzezenie zwrotne; nie ustala wplywu przyczynowego.')

if __name__=='__main__':main()
