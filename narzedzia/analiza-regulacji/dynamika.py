#!/usr/bin/env python3
"""Retrospektywny wielokrokowy replay i czułość ARX. NIE steruje piecem.

Zakłada obserwowane przyszłe pozycje i pozostałe zmienne z archiwum (oracle),
więc nie jest symulacją alternatywnego regulatora ani predykcją online.
"""
import sys, math, collections
import numpy as np
from analiza import read_rows, read_log, analyze
import contextlib, io

TRAIN = set(f'2026-12-{i:02d}' for i in range(3,11))
TEST = set(f'2026-12-{i:02d}' for i in range(11,16))
LAGS = (0, 10, 30, 60)

def valid(r):
    return (r['diag']=='PI' and r['mode']=='2' and r['servo']=='1' and
            all(r.get(v) is not None and isinstance(r[v],(float,int)) and math.isfinite(r[v]) for v in ('temp','ret','chips','k','pump')) and 0<=r['k']<=180)

def build_segments(data):
    groups=[]; run=[]
    for r in data:
        if not valid(r):
            if len(run)>=122:groups.append(run)
            run=[]; continue
        if run and (str(r['time'].date())!=str(run[-1]['time'].date()) or abs(r['r']['ts']-run[-1]['r']['ts']-60)>10):
            if len(run)>=122:groups.append(run)
            run=[]
        run.append(r)
    if len(run)>=122:groups.append(run)
    return groups

def features(rows,i,temperatures=None, offset=0):
    def T(j):
        return float(temperatures[j-offset]) if temperatures is not None and j>=offset else float(rows[j]['temp'])
    t=T(i); prev=T(i-10); prev30=T(i-30)
    # Regression predicts delta T per minute; no future observations here.
    return np.array([t-52, (t-prev)/10, (prev-prev30)/20,
        *(float(rows[i-l]['k'])/81 for l in LAGS),
        float(rows[i]['ret'])-t, float(rows[i]['chips'])-t,
        float(rows[i]['pump'])], dtype=float)

def fit(x,y):
    mu=x.mean(axis=0);sd=x.std(axis=0);sd[sd<1e-8]=1
    X=np.column_stack((np.ones(len(x)),(x-mu)/sd)); reg=np.eye(X.shape[1])*20;reg[0,0]=0
    coef=np.linalg.solve(X.T@X+reg,X.T@y)
    return mu,sd,coef

def forecast(model, data, idx, horizon):
    mu,sd,coef=model; out=[float(data[idx]['temp'])]
    for step in range(horizon):
        f=features(data,idx+step,out,idx)
        delta=float(np.dot(np.r_[1.0,(f-mu)/sd],coef))
        if not math.isfinite(delta):return None
        out.append(out[-1]+delta)
    return out

def main():
    if len(sys.argv)!=3:raise SystemExit('Użycie: dynamika.py eksport.json log_ustawien.txt')
    rows=read_rows(sys.argv[1]);baseline,events=read_log(sys.argv[2])
    with contextlib.redirect_stdout(io.StringIO()): enriched=analyze(rows,baseline,events)
    segments=build_segments(enriched);train_rows=[]; train_y=[];days=[]
    for segment in segments:
        day=str(segment[0]['time'].date())
        if day not in TRAIN:continue
        for i in range(60,len(segment)-1):
            train_rows.append(features(segment,i));train_y.append(segment[i+1]['temp']-segment[i]['temp']);days.append(day)
    X=np.array(train_rows); y=np.array(train_y); days=np.array(days)
    model=fit(X,y)
    print('TRAIN',len(X),'days',len(set(days)), 'segments',sum(str(s[0]['time'].date()) in TRAIN for s in segments))
    errors=collections.defaultdict(list); observed_by_day=collections.defaultdict(lambda:collections.defaultdict(list)); ranges=[]
    # One anchor every 10 minutes, retaining one calendar day per evaluation window.
    for segment in segments:
        day=str(segment[0]['time'].date())
        if day not in TEST:continue
        ranges.append((segment[0]['time'],segment[-1]['time']))
        for i in range(60,len(segment)-60,10):
            out=forecast(model,segment,i,60)
            if out is None: continue
            for h in (10,30,60):
                actual=segment[i+h]['temp']; persistent=segment[i]['temp'];
                row=(abs(out[h]-actual),abs(persistent-actual),out[h]-actual)
                errors[h].append(row);observed_by_day[day][h].append(row)
    for h in (10,30,60):
        arr=np.array(errors[h]);
        if len(arr)==0: print('NO_TEST',h);continue
        print('REPLAY',h,'n',len(arr),'MAE_model',round(float(arr[:,0].mean()),2),'MAE_stala',round(float(arr[:,1].mean()),2),'P95',round(float(np.quantile(arr[:,0],.95)),2),'max',round(float(max(arr[:,0])),2))
        for day in sorted(observed_by_day):
            val=np.array(observed_by_day[day][h]);print('DAY',h,day,'n',len(val),'MAE',round(float(val[:,0].mean()),2),'baseline',round(float(val[:,1].mean()),2))
    print('NOTE: replay uses actual future actuator, return, chips and pump data; NOT a causal simulation.')
    print('TRAIN_COEFFICIENTS for 81deg flap change (per-minute, joint collinear lag terms)')
    mu,sd,coef=model
    print('klapa lags 0,10,30,60:', [round(float(coef[j+1]/sd[j]),4) for j in (3,4,5,6)])
    # Day-block bootstrap: empirical variability only, not causal confidence.
    rng=np.random.default_rng(42); unique=sorted(set(days)); values=[]
    for _ in range(100):
        chosen=rng.choice(unique,len(unique),replace=True)
        ind=np.concatenate([np.where(days==day)[0] for day in chosen]); m,s,c=fit(X[ind],y[ind]);values.append([c[j+1]/s[j] for j in (3,4,5,6)])
    v=np.array(values)
    for j,lag in enumerate(LAGS): print('BOOTSTRAP_LAG',lag,'P05',round(float(np.quantile(v[:,j],.05)),4),'P50',round(float(np.quantile(v[:,j],.5)),4),'P95',round(float(np.quantile(v[:,j],.95)),4))

if __name__=='__main__':main()
