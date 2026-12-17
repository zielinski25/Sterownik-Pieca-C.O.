#!/usr/bin/env python3
"""Offline, bez dostępu do centrali: JEDEN hipotetyczny krok PI ze wspólnego
rzeczywistego stanu. Wynik nie przewiduje przyszłej temperatury ani ruchu serwa.
Pola u i Tpred w telemetrii są zaokrąglone i nie muszą być zsynchronizowane.
"""
import sys
from collections import Counter,defaultdict
import numpy as np
from analiza import read_rows,read_log,local
from projekt_trendu import collect,proposals
from symulacja_syntetyczna import umax

def pi_step(u,previous_pred,pred,target=52,kp=.080,ti=30,hi=None,lo=.0375):
    if hi is None:hi=umax(81)
    e=target-pred; prev=target-previous_pred
    du=kp*(e-prev)+(kp/ti)*e
    if (u>=hi-1e-4 and e>0) or (u<=lo+1e-4 and e<0):du=kp*(e-prev)
    return max(lo,min(hi,u+du))

def calculate(data):
    out=[]
    for i in range(11,len(data)):
        span=data[i-11:i+1]
        if not all(ok for _,_,ok in span):continue
        rows=[x[0] for x in span]
        if any(not 50<=b['ts']-a['ts']<=70 for a,b in zip(rows,rows[1:])):continue
        if any(isinstance(a.get('mono'),int) and isinstance(b.get('mono'),int) and b['mono']<=a['mono'] for a,b in zip(rows,rows[1:])):continue
        # Wersja pomiarowa: poprzednia i bieżąca wartość tylko z przeszłości,
        # oba warianty startują od tego samego u; nie da się znać dokładnego stanu PI.
        a,b=rows[-2:]
        if any(not isinstance(z.get('k'),(int,float)) or not isinstance(z.get('s'),(int,float)) for z in (a,b)):continue
        previous=proposals([z['zd_tf'] for z in rows[:-1]],a)['trend_10_W5_limit2']
        current=proposals([z['zd_tf'] for z in rows[1:]],b)['trend_10_W5_limit2']
        u=a['zd_u']/100
        base=pi_step(u,a['zd_pred'],b['zd_pred']);candidate=pi_step(u,previous,current)
        out.append({'time':local(b['ts']),'temp':span[-1][1], 'k':b['k'],'s':b['s'],'u_prev':u,'u_observed':b['zd_u']/100,'base':base,'candidate':candidate,'pred':b['zd_pred'],'shadow_pred':current,'previous_pred':previous})
    return out

def main():
    if len(sys.argv)!=3:raise SystemExit('Użycie: python cien_offline.py eksport.json log_ustawien.txt')
    base,events=read_log(sys.argv[2]); data=collect(read_rows(sys.argv[1]),base,events); result=calculate(data)
    for title,start,end in [('15_12_12_19','2026-12-15T12:17','2026-12-15T19:44'),('16_17','2026-12-16T16:03','2026-12-17T09:09')]:
        a=[r for r in result if start<=r['time'].strftime('%Y-%m-%dT%H:%M')<end]
        if not a:continue
        residual=np.array([abs(r['base']-r['u_observed'])*100 for r in a]);delta=np.array([(r['candidate']-r['base'])*100 for r in a]);
        print(title,'n',len(a),'baseline_vs_observed_pp median/p90/p95',*[round(float(v),2) for v in np.quantile(residual,[.5,.9,.95])], 'candidate_minus_baseline_pp median/p10/p90',*[round(float(v),2) for v in np.quantile(delta,[.5,.1,.9])], 'more_5pp',sum(delta>5),'less_5pp',sum(delta< -5),'predicted_u_not_measured')
        for r in a:
            if r['time'].strftime('%Y-%m-%d %H:%M') in ('2026-12-17 05:40','2026-12-17 05:45','2026-12-17 05:50'):
                print('PRZYKLAD',r)
if __name__=='__main__':main()
