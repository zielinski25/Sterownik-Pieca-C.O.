#!/usr/bin/env python3
"""Offline: wstępna ocena regulatorów i walidacja prognozy na niezależnych dniach.

Dane wejściowe pozostają lokalne. Wymaga numpy; nie wysyła danych i nie steruje piecem.
Uruchom: python analiza.py eksport.json log_ustawien.txt
"""
import sys, json, re, math, datetime as dt
from pathlib import Path
from collections import Counter, defaultdict
from zoneinfo import ZoneInfo
import numpy as np

TZ = ZoneInfo('Europe/Warsaw')
HORIZONS = (10, 30, 60)

def local(ts): return dt.datetime.fromtimestamp(ts, TZ)
def read_rows(path):
    root = json.loads(Path(path).read_text(encoding='utf-8-sig'))
    def walk(node):
        if isinstance(node, dict):
            if isinstance(node.get('ts'), (int,float)) and isinstance(node.get('a'), list):
                yield node
            else:
                for val in node.values(): yield from walk(val)
        elif isinstance(node, list):
            for val in node: yield from walk(val)
    return sorted(walk(root), key=lambda x:x['ts'])

def read_log(path):
    lines = Path(path).read_text(encoding='utf-8-sig').splitlines()
    baseline = dict(re.findall(r'(\w+)=([^\s]+)', lines[0])) if lines else {}
    events=[]
    for line in lines:
        m=re.match(r'(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d) ZMIANA pole=(\w+) wartosc=(\S+)',line)
        if m:
            t=dt.datetime.strptime(m[1],'%Y-%m-%d %H:%M:%S').replace(tzinfo=TZ).timestamp()
            events.append((t,m[2],m[3]))
    return baseline, sorted(events, key=lambda a:a[0])

def channel(r, i):
    a=r['a']; q=r.get('q',0); sim=r.get('sim',0)
    if i>=len(a) or not isinstance(a[i],(int,float)) or not isinstance(q,int) or not isinstance(sim,int): return None
    if (q >> (2*i)) & 3 >= 2 or sim & (1 << i): return None
    val=a[i]
    if not math.isfinite(val) or val<=-1200 or val>=15000: return None
    return val/10

def analyze(rows, baseline, events):
    idx=0; settings=baseline.copy(); buckets=defaultdict(list); mismatch=Counter(); counts=Counter(); dated=defaultdict(int)
    modes={'0':'dawny','1':'zdarzeniowy','2':'PI'}
    enriched=[]
    for r in rows:
        while idx<len(events) and events[idx][0]<=r['ts']:
            _,key,value=events[idx];settings[key]=value;idx+=1
        t=local(r['ts']); dated[str(t.date())]+=1
        temp=channel(r,2);ret=channel(r,4);chips=channel(r,7)
        k=r.get('k');pump=(r.get('state',0)&1) if isinstance(r.get('state'),int) else None
        diagnostic='PI' if isinstance(r.get('zd_u'),(int,float)) else 'zdarzeniowy-lub-PI-bez-u' if 'zd_tf' in r else 'brak'
        counts[diagnostic]+=1
        mode=settings.get('trybRegSerw'); servo=settings.get('trybSerwa')
        if diagnostic=='PI' and mode!='2': mismatch[('PI',mode or '?')]+=1
        if diagnostic=='zdarzeniowy-lub-PI-bez-u' and mode=='0': mismatch[('zd_tf','0')]+=1
        try: target=float(settings['tempZadServo'])
        except (KeyError, ValueError):target=None
        if temp is not None and target is not None and servo=='1':
            # Brak diagnostyki nigdy sam w sobie nie dowodzi trybu 0.
            key='PI (pole zd_u)' if diagnostic=='PI' and mode=='2' else 'zdarzeniowy (zd_tf bez zd_u + log 1)' if diagnostic=='zdarzeniowy-lub-PI-bez-u' and mode=='1' else None
            if key: buckets[key].append((temp,target,t,chips))
        enriched.append({'r':r,'temp':temp,'ret':ret,'chips':chips,'k':k,'pump':pump,'target':target,'mode':mode,'servo':servo,'diag':diagnostic,'time':t})
    print('LICZBA',len(rows),'OD',local(rows[0]['ts']),'DO',local(rows[-1]['ts']))
    print('DNIOWO',dict(sorted(dated.items())))
    print('DIAGNOSTYKA',dict(counts),'SPRZECZNOSCI',dict(mismatch))
    print('LUKI >90s',sum(1 for a,b in zip(rows,rows[1:]) if b['ts']-a['ts']>90),'najdluzsza (s)',max((b['ts']-a['ts'] for a,b in zip(rows,rows[1:])),default=0))
    for key, arr in buckets.items():
        e=np.array([v[0]-v[1] for v in arr]); vals=np.array([v[0] for v in arr]);
        print('OBS',key,'n',len(arr),'zakres',arr[0][2],arr[-1][2], 'zadane',dict(Counter(x[1] for x in arr)), 'MAE',round(float(np.mean(abs(e))),2),'pasmo±2%',round(float(np.mean(abs(e)<=2)*100),1),'nad zadana+8%',round(float(np.mean(e>8)*100),1),'maxT',round(float(max(vals)),1))
        hot=[v for v in arr if v[3] is not None and v[3]>=65]
        if hot: print(' OBS_TROCINY_GE_65',key,'n',len(hot),'MAE',round(float(np.mean([abs(v[0]-v[1]) for v in hot])),2))
    return enriched

def modeling(rows):
    # Regularne okna: odczyt co minutę, tolerancja zegara ±10 s; brak/symulacja wyklucza okno.
    # Wyłącznie PI w AUTO z diagnostyką, gdy ostatnia odnotowana nastawa regulatora to 2.
    X={h:[] for h in HORIZONS}; Y={h:[] for h in HORIZONS}; D={h:[] for h in HORIZONS}; B={h:[] for h in HORIZONS}
    for i in range(30,len(rows)-max(HORIZONS)):
        base=rows[i]; t=base['time']; day=str(t.date())
        if not ('2026-12-03'<=day<='2026-12-15'): continue
        for h in HORIZONS:
            start=rows[i-30]; end=rows[i+h]; sample=rows[i-30:i+h+1]
            # Trening i test nie mogą dzielić obserwacji wokół północy.
            if str(start['time'].date()) != day or str(end['time'].date()) != day: continue
            if abs((base['r']['ts']-start['r']['ts'])-1800)>10 or abs((end['r']['ts']-base['r']['ts'])-h*60)>10:continue
            if any(abs(b['r']['ts']-a['r']['ts']-60)>10 for a,b in zip(sample,sample[1:])):continue
            if any(v['diag']!='PI' or v['mode']!='2' or v['servo']!='1' or v['temp'] is None for v in sample): continue
            if any(rows[j]['k'] is None or not isinstance(rows[j]['k'], (int,float)) or not 0<=rows[j]['k']<=180 for j in (i,i-5,i-15,i-30)): continue
            if base['ret'] is None or base['chips'] is None or any(v['pump'] is None for v in rows[i-30:i+1]):continue
            temp=base['temp']; t15=rows[i-15]['temp'];t30=start['temp'];
            k0=base['k']; k15=rows[i-15]['k']; k30=start['k']; pump=sum(v['pump'] for v in rows[i-30:i+1])/31
            features=[temp-52,(temp-t15),(t15-t30),k0/81,k15/81,k30/81,base['ret']-temp,base['chips']-temp,pump]
            if not all(math.isfinite(v) for v in features):continue
            X[h].append(features);Y[h].append(end['temp']-temp);D[h].append(day);B[h].append((temp,end['temp']))
    for h in HORIZONS:
        x=np.asarray(X[h],float);y=np.asarray(Y[h],float);days=np.asarray(D[h]); b=np.asarray(B[h],float)
        train=(days>='2026-12-03')&(days<='2026-12-10');test=(days>='2026-12-11')&(days<='2026-12-15')
        if not train.any() or not test.any():print('MODEL',h,'brak wystarczajacych danych');continue
        mu=x[train].mean(axis=0);sd=x[train].std(axis=0);sd[sd<1e-8]=1
        a=np.column_stack((np.ones(len(x)),(x-mu)/sd)); reg=np.eye(a.shape[1])*10;reg[0,0]=0
        coef=np.linalg.solve(a[train].T@a[train]+reg,a[train].T@y[train]); pred=a@coef
        print('MODEL',h,'train',int(train.sum()),'test',int(test.sum()),'dni_test',len(set(days[test])),'persistence_MAE',round(float(np.mean(abs(y[test]))),2),'model_MAE',round(float(np.mean(abs(y[test]-pred[test]))),2),'persistence_RMSE',round(float(np.sqrt(np.mean(y[test]**2))),2),'model_RMSE',round(float(np.sqrt(np.mean((y[test]-pred[test])**2))),2))
        for day in sorted(set(days[test])):
            sel=days==day
            print(' MODEL_DZIEN',h,day,int(sel.sum()),'MAE',round(float(np.mean(abs(y[sel]-pred[sel]))),2),'baseline',round(float(np.mean(abs(y[sel]))),2))
        error=y[test]-pred[test]; print(' MODEL_BŁĄD_P90',h,round(float(np.quantile(abs(error),.90)),2),'P95',round(float(np.quantile(abs(error),.95)),2),'max',round(float(max(abs(error))),2))

if __name__=='__main__':
    if len(sys.argv)!=3:raise SystemExit('Użycie: analiza.py eksport.json log_ustawien.txt')
    rows=read_rows(sys.argv[1]);base,events=read_log(sys.argv[2]);enriched=analyze(rows,base,events);modeling(enriched)
