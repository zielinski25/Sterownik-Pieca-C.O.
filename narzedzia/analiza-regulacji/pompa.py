#!/usr/bin/env python3
"""Uczciwe porównanie replayu ARX z cechami fazy pompy i bez nich.

Eksperyment offline. Znane są PRZYSZŁE rzeczywiste dane wejściowe z archiwum.
To nie jest zamknięta pętla ani oszacowanie skutku zmiany regulatora.
"""
import sys, contextlib, io, math
from collections import defaultdict
import numpy as np
from analiza import read_rows, read_log, analyze
from dynamika import TRAIN, TEST, build_segments, features, fit

PUMP_LAGS = (1, 2, 4, 8, 15, 30)

def expanded(rows,i,temperatures=None,offset=0):
    x=list(features(rows,i,temperatures,offset))
    pump=rows[i]['pump']
    x.extend(float(rows[i-l]['pump']) for l in PUMP_LAGS)
    # Czas w bieżącej fazie, nie więcej niż 30 minut; zna wyłącznie przeszłość.
    age=0
    while age<30 and rows[i-age-1]['pump']==pump: age+=1
    x += [age/30.0, (1 if pump else -1)*age/30.0]
    return np.array(x,dtype=float)

def rollout(model,fn,data,idx,n):
    mu,sd,coef=model;result=[float(data[idx]['temp'])]
    for step in range(n):
        x=fn(data,idx+step,result,idx)
        delta=float(np.dot(np.r_[1.0,(x-mu)/sd],coef))
        if not math.isfinite(delta):return None
        result.append(result[-1]+delta)
    return result

def main():
    if len(sys.argv)!=3:raise SystemExit('Użycie: pompa.py eksport.json log_ustawien.txt')
    rows=read_rows(sys.argv[1]);baseline,events=read_log(sys.argv[2])
    with contextlib.redirect_stdout(io.StringIO()): enriched=analyze(rows,baseline,events)
    segments=build_segments(enriched); bx=[];px=[];yy=[]
    for seg in segments:
        if str(seg[0]['time'].date()) not in TRAIN:continue
        for i in range(60,len(seg)-1):
            bx.append(features(seg,i)); px.append(expanded(seg,i));yy.append(seg[i+1]['temp']-seg[i]['temp'])
    y=np.array(yy);base=fit(np.array(bx),y);pump=fit(np.array(px),y)
    rows_out=defaultdict(list)
    for seg in segments:
        day=str(seg[0]['time'].date())
        if day not in TEST:continue
        for i in range(60,len(seg)-60,10):
            b=rollout(base,features,seg,i,60);p=rollout(pump,expanded,seg,i,60)
            if b is None or p is None:continue
            for horizon in (10,30,60):
                truth=seg[i+horizon]['temp']; observed=seg[i]['temp']
                rows_out[horizon].append((day,abs(b[horizon]-truth),abs(p[horizon]-truth),abs(observed-truth)))
    print('TRAIN minuty:',len(y))
    for h, values in rows_out.items():
        x=np.array([r[1:] for r in values]);print('REPLAY',h,'n',len(values),'poprzedni',round(x[:,0].mean(),2),'pompa',round(x[:,1].mean(),2),'stala',round(x[:,2].mean(),2),'p95_pompa',round(float(np.quantile(x[:,1],.95)),2))
        for day in sorted(set(v[0] for v in values)):
            a=np.array([v[1:] for v in values if v[0]==day]); print(' DZIEN',day,'n',len(a),'poprzedni',round(a[:,0].mean(),2),'pompa',round(a[:,1].mean(),2),'stala',round(a[:,2].mean(),2))
        # Day means and day-block bootstrap, conditional on only these five test days.
        daymeans={d:np.mean([v[1]-v[2] for v in values if v[0]==d]) for d in sorted(set(v[0] for v in values))}
        rng=np.random.default_rng(2026);deltas=[];ds=list(daymeans)
        for _ in range(2000):
            chosen=rng.choice(ds,len(ds),replace=True); selected=[v for d in chosen for v in values if v[0]==d]
            deltas.append(np.mean([v[1]-v[2] for v in selected]))
        print(' ROZNICA poprzedni-minus-pompa dzien-bootstrap 5-95%',*[round(float(x),3) for x in np.quantile(deltas,[.05,.5,.95])])

if __name__=='__main__':main()
