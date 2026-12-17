#!/usr/bin/env python3
"""Retrospektywny test sygnałów trendu — nie symulacja regulatora.

Przy każdej minucie obserwujemy tylko wcześniejsze wartości, a kolejne 20 minut
służy wyłącznie jako znana po fakcie etykieta wyniku. Żadnych poleceń dla kotła.
"""
import sys, io, contextlib
from collections import Counter, defaultdict
import numpy as np
from analiza import read_rows, read_log, analyze
from dynamika import TRAIN, TEST, build_segments


def signals(seg, i, target):
    now=seg[i];raw=now['temp'];tf=now['r'].get('zd_tf');old=seg[i-5]['r'].get('zd_tf');trend=now['r'].get('zd_v');
    if any(not isinstance(x,(int,float)) or not np.isfinite(x) for x in (tf,old,trend)):return None
    # Z góry ustalony przykład progu — nie są to zatwierdzone nastawy.
    # Każdy wariant tę samą strefę przy zadanej; trend w K/h.
    near=raw>=target-2
    return {
        'proximity_only':near,
        'raw_5min':near and (raw-seg[i-5]['temp'])*12>=6,
        'ema_5min':near and (tf-old)*12>=6,
        'central_30min':near and trend>=6,
    }

def evaluate(data):
    groups=defaultdict(Counter);checks=defaultdict(list)
    for seg in build_segments(data):
        day=str(seg[0]['time'].date());group='train' if day in TRAIN else 'test' if day in TEST else None
        if not group:continue
        for i in range(60,len(seg)-20):
            x=seg[i];target=x['target'];raw=x['temp']
            if target is None or not target-5<=raw<=target+1:continue
            if any(s['target']!=target for s in seg[i-5:i+21]):continue
            s=signals(seg,i,target)
            if s is None:continue
            outcome=max(r['temp'] for r in seg[i+1:i+21])>=target+5
            for name,on in s.items():
                key=(group,name);cnt=groups[key];cnt['n']+=1;cnt['positive']+=int(outcome)
                cnt['tp']+=int(on and outcome);cnt['fp']+=int(on and not outcome);cnt['fn']+=int(not on and outcome);cnt['tn']+=int(not on and not outcome)
                checks[(day,name)].append((bool(on),bool(outcome)))
    return groups,checks

def fmt(c):
    tp,fp,fn,tn=c['tp'],c['fp'],c['fn'],c['tn'];return {'n':c['n'],'rzeczywisty_wzrost':tp+fn,'sygnaly':tp+fp,'trafienia':tp,'precision_%':round(tp/(tp+fp)*100,1) if tp+fp else None,'recall_%':round(tp/(tp+fn)*100,1) if tp+fn else None,'fpr_%':round(fp/(fp+tn)*100,1) if fp+tn else None}

def episode_results(data):
    # Jedno przekroczenie na 90 minut; tylko stabilna zadana i pełny okres.
    # Liczymy epizody, lecz nie są one losową, niezależną próbą kotła.
    result=defaultdict(list)
    for seg in build_segments(data):
        day=str(seg[0]['time'].date())
        group='train' if day in TRAIN else 'test' if day in TEST else None
        if not group: continue
        last=-10000
        for i in range(80,len(seg)):
            target=seg[i]['target']
            if target is None or seg[i-1]['temp']>=target+5 or seg[i]['temp']<target+5 or i-last<90: continue
            if any(x['target']!=target for x in seg[i-25:i+1]): continue
            candidates=[]
            for k in range(i-20,i):
                if not target-5<=seg[k]['temp']<=target+1: continue
                sig=signals(seg,k,target)
                if sig is not None: candidates.append((k,sig))
            if not candidates:continue
            last=i
            leads={key:next((i-k for k,sig in candidates if sig[key]),None) for key in candidates[0][1]}
            result[group].append((seg[i]['time'],leads))
    return result

def main():
    if len(sys.argv)!=3:raise SystemExit('Użycie: trendy.py eksport.json log_ustawien.txt')
    rows=read_rows(sys.argv[1]);base,events=read_log(sys.argv[2]);
    with contextlib.redirect_stdout(io.StringIO()): data=analyze(rows,base,events)
    g,d=evaluate(data)
    for k,c in sorted(g.items()):print(*k,fmt(c))
    print('test-epizody przekroczenia zadana+5C:')
    for group,episodes in sorted(episode_results(data).items()):
        print(group, 'n', len(episodes))
        for name in ('proximity_only','raw_5min','ema_5min','central_30min'):
            leads=[e[1][name] for e in episodes if e[1][name] is not None]
            print(' ',name,'ostrzegl',len(leads),'mediana_wyprzedzenia_min',float(np.median(leads)) if leads else None)
    print('test-dni:')
    for (day,name),values in sorted(d.items()):
        if day not in TEST:continue
        c=Counter(n=len(values))
        for flag,actual in values:
            c['tp']+=flag and actual;c['fp']+=flag and not actual;c['fn']+=not flag and actual;c['tn']+=not flag and not actual
        print(day,name,fmt(c))

if __name__=='__main__':main()
