#!/usr/bin/env python3
"""Ocena historycznej prognozy PI; NIE symulacja reakcji regulatora ani temperatury kotła.
Użycie: python projekt_trendu.py eksport.json log_ustawien.txt
Pomiary przyszłe służą tylko do weryfikacji, nie są wejściem projektowanych sygnałów.
"""
import sys
from collections import defaultdict
from datetime import date
import numpy as np
from analiza import read_rows, read_log, local, channel


def slope_ols(values):
    n=len(values); x=np.arange(n,dtype=float); y=np.asarray(values,dtype=float)
    return float(np.dot(x-x.mean(),y-y.mean())/np.dot(x-x.mean(),x-x.mean())*60)


def proposals(hist, current):
    """Wyłącznie wartości do chwili t; Tf to historyczna korekta centrali.
    W=5 min, ograniczenie korekty ±2°C, krótki trend 11 próbek/10 min.
    """
    tf=current['zd_tf']; u=current['zd_u']; scale=min(1,max(0,u/50)); fast=slope_ols(hist[-11:]); slow=current['zd_v']
    def predict(v,limit=None):
        correction=v*5/60*scale
        if limit is not None: correction=max(-limit,min(limit,correction))
        return tf+correction
    return {'PI_zapisany':current['zd_pred'],'bez_wyprzedzenia':tf,
            'trend_30_W5':predict(slow),'trend_10_W5':predict(fast),
            'trend_10_W5_limit2':predict(fast,2),
            'hybryda_10_30_W5_limit2':predict(.5*fast+.5*slow,2)}


def collect(rows,base,events):
    idx=0; settings=base.copy(); out=[]
    for r in rows:
        while idx<len(events) and events[idx][0]<=r['ts']:
            _,key,value=events[idx];settings[key]=value;idx+=1
        t=channel(r,2); tf=r.get('zd_tf'); v=r.get('zd_v');u=r.get('zd_u');pred=r.get('zd_pred')
        eligible=(settings.get('trybSerwa')=='1' and settings.get('trybRegSerw')=='2' and settings.get('tempZadServo')=='52' and t is not None and all(isinstance(a,(int,float)) and np.isfinite(a) for a in (tf,v,u,pred)))
        out.append((r,t,eligible))
    return out


def evaluate(data):
    results=defaultdict(list); examples=[]
    for i in range(30,len(data)-10):
        row,t,ok=data[i]
        if not ok: continue
        day=local(row['ts']).date().isoformat(); group='stare_08_10' if '2026-12-08'<=day<='2026-12-10' else 'walidacja_11_15' if '2026-12-11'<=day<='2026-12-15' else 'nowe_16_17' if '2026-12-16'<=day<='2026-12-17' else None
        if group is None:continue
        window=data[i-30:i+11]
        if not all(q[2] for q in window):continue
        if any(not 50<=b[0]['ts']-a[0]['ts']<=70 for a,b in zip(window,window[1:])):continue
        if local(data[i-30][0]['ts']).date()!=local(data[i+10][0]['ts']).date():continue
        hist=[a[0]['zd_tf'] for a in data[i-10:i+1]]
        pred=proposals(hist,row); future5=data[i+5][1];future10=data[i+10][1]
        past5=data[i-5][1]; fall=t-past5<=-.5; rise=t-past5>=.5
        for name,p in pred.items():results[(group,name)].append((p-future5,p-future10,fall,rise,row['state']&1,p,row['zd_pred'],t,row['zd_u']))
        if day=='2026-12-17' and local(row['ts']).hour==5 and local(row['ts']).minute==40: examples.append((local(row['ts']),row,pred,future5,future10))
    return results,examples


def show(results):
    for (group,name),rows in sorted(results.items()):
        a=np.array(rows,float); e5=a[:,0];e10=a[:,1];fall=a[:,2]>0;rise=a[:,3]>0
        print(group,name,'n',len(a),'mae5',round(float(np.mean(abs(e5))),3),'p90_5',round(float(np.quantile(abs(e5),.9)),3),
              'bias5',round(float(np.mean(e5)),3),'mae10',round(float(np.mean(abs(e10))),3),
              'MAE5_spadek',round(float(np.mean(abs(e5[fall]))),3) if fall.any() else None,
              'MAE5_wzrost',round(float(np.mean(abs(e5[rise]))),3) if rise.any() else None,
              'delta_pred_vs_zapis_p90',round(float(np.quantile(abs(a[:,5]-a[:,6]),.9)),3))

if __name__=='__main__':
    if len(sys.argv)!=3: raise SystemExit('Użycie: python projekt_trendu.py eksport.json log_ustawien.txt')
    base,events=read_log(sys.argv[2]);data=collect(read_rows(sys.argv[1]),base,events);results,examples=evaluate(data);show(results)
    for e in examples: print('PRZYKLAD',e)
