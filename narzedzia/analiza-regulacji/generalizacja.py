#!/usr/bin/env python3
"""Test poza obszarem treningu: brak diagnostyki PI, bez wnioskowania o typie sterowania."""
import sys, contextlib, io
import numpy as np
from analiza import read_rows, read_log, analyze
from dynamika import TRAIN, build_segments, features, fit
from pompa import expanded, rollout

def valid(r):
    return (r['diag']=='brak' and r['servo']=='1' and
            all(isinstance(r.get(v),(int,float)) and np.isfinite(r[v]) for v in ('temp','ret','chips','k','pump')) and 0<=r['k']<=180)

def main():
    if len(sys.argv)!=3:raise SystemExit('Użycie: generalizacja.py eksport.json log_ustawien.txt')
    rows=read_rows(sys.argv[1]);baseline,events=read_log(sys.argv[2])
    with contextlib.redirect_stdout(io.StringIO()):data=analyze(rows,baseline,events)
    x=[];y=[]
    for seg in build_segments(data):
        if str(seg[0]['time'].date()) not in TRAIN:continue
        for i in range(60,len(seg)-1):x.append(expanded(seg,i));y.append(seg[i+1]['temp']-seg[i]['temp'])
    model=fit(np.array(x),np.array(y)); groups=[];run=[]
    for r in data:
        if not valid(r) or str(r['time'].date()) not in ('2026-12-15','2026-12-16'):
            if len(run)>=122:groups.append(run)
            run=[];continue
        if run and (str(r['time'].date())!=str(run[-1]['time'].date()) or abs(r['r']['ts']-run[-1]['r']['ts']-60)>10):
            if len(run)>=122:groups.append(run)
            run=[]
        run.append(r)
    if len(run)>=122:groups.append(run)
    allerr={h:[] for h in (10,30,60)}
    for seg in groups:
        print('CIAGLY OKRES',seg[0]['time'],seg[-1]['time'],'n',len(seg))
        for i in range(60,len(seg)-60,10):
            pred=rollout(model,expanded,seg,i,60)
            if pred is None:continue
            for h in (10,30,60):
                t=seg[i+h]['temp'];allerr[h].append((abs(pred[h]-t),abs(seg[i]['temp']-t)))
    for h,vals in allerr.items():
        if not vals:print('BRAK OKIEN',h);continue
        a=np.array(vals);print('H',h,'n',len(vals),'MAE',round(float(a[:,0].mean()),2),'stala',round(float(a[:,1].mean()),2),'P95',round(float(np.quantile(a[:,0],.95)),2))

if __name__=='__main__':main()
