import sys, numpy as np
from datetime import datetime
sys.path.insert(0,'narzedzia/analiza-regulacji'); from analiza import *
r=read_rows(sys.argv[1]);base,events=read_log(sys.argv[2]); idx=0; s=base.copy(); rows=[]
for z in r:
 while idx<len(events) and events[idx][0]<=z['ts']:
  _,k,v=events[idx];s[k]=v;idx+=1
 if channel(z,2) is not None: rows.append((z,s.copy()))
print('SETTINGS')
for date in ['2026-12-14T21:23','2026-12-15T12:17','2026-12-15T19:45','2026-12-16T06:32','2026-12-16T12:04','2026-12-17T09:08']:
 ts=datetime.fromisoformat(date).replace(tzinfo=TZ).timestamp(); z,s=min(rows,key=lambda p:abs(p[0]['ts']-ts));print(date, {k:s.get(k) for k in ['trybSerwa','trybRegSerw','tempZadServo','piKp','piTi','wyprzedzenieServo','katMaxKlapy']},'diag',z.get('zd_u'),z.get('zd_tf'),z.get('zd_pred'),z.get('zd_v'))
windows=[('0 14.12 21:23-15.12 07:19','2026-12-14T21:23','2026-12-15T07:19'),('0 15.12 12:17-19:44','2026-12-15T12:17','2026-12-15T19:44'),('0 zbior 14.12 21:23–15.12 07:19 plus 15.12 12:17–19:44','2026-12-14T21:23','2026-12-15T19:44'),('reg0 15.12 19:45–16.12 06:28','2026-12-15T19:45','2026-12-16T06:28'),('5 16.12 06:32–12:03','2026-12-16T06:32','2026-12-16T12:03'),('log 7: rzeczywiste wyprzedzenie moze sie roznic 16.12 12:04–17.12 09:08','2026-12-16T12:04','2026-12-17T09:09'),('log 7: rzeczywiste wyprzedzenie moze sie roznic noc 16.12 21–17.12 07','2026-12-16T21:00','2026-12-17T07:00')]
for title,b,e in windows:
 b=datetime.fromisoformat(b).replace(tzinfo=TZ).timestamp();e=datetime.fromisoformat(e).replace(tzinfo=TZ).timestamp(); a=[(z,s) for z,s in rows if b<=z['ts']<e and (not title.startswith('0 zbior') or s.get('katMaxKlapy')=='81')];t=np.array([channel(z,2) for z,s in a]); chips=np.array([channel(z,7) for z,s in a if channel(z,7) is not None]);good=[z for z,s in a if isinstance(z.get('zd_u'),(int,float))]; print('\n',title,'n',len(a),'mean min max q5 q95',*[round(float(i),2) for i in [np.mean(t),min(t),max(t),np.quantile(t,.05),np.quantile(t,.95)]],'MAE',round(np.mean(abs(t-52)),2),'pct<48 <50 >54 >57',*[round(np.mean(t<v)*100,1) for v in [48,50]],*[round(np.mean(t>v)*100,1) for v in [54,57]],'troc mean',round(float(np.mean(chips)),1),'diag',len(good),'u>=99',round(100*np.mean([z['zd_u']>=99 for z in good]),1) if good else 'na','kmean',round(float(np.mean([z['k'] for z,s in a])),1),'pump',round(100*np.mean([z['state']&1 for z,s in a]),1))
 # pred residual test vs horizon candidates (rounding and u quantization)
 for h in [0,5,7]:
  g=[z for z in good if all(k in z for k in ('zd_tf','zd_pred','zd_v'))];
  if g:print('pred_mae',h,round(float(np.mean([abs(z['zd_pred']-(z['zd_tf']+z['zd_v']*h/60*min(1,z['zd_u']/50))) for z in g])),3),end='; ')
 print()
