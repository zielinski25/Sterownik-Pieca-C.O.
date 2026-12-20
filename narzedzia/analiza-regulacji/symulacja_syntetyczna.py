#!/usr/bin/env python3
"""Porównanie kontrolerów na WYMYŚLONYCH modelach, nie identyfikacja kotła użytkownika.
Prosta nieliniowość położenia, ograniczenie szybkości serw i opóźnienie; symulator
nie jest wierną implementacją centrali ani próbą bezpieczeństwa. Python stdlib.
"""
import math
from collections import deque
from itertools import product
from statistics import mean,median

def slope(h):
 n=len(h)
 if n<2:return 0
 avg=(n-1)/2; sy=sum(h)/n
 return sum((i-avg)*(y-sy) for i,y in enumerate(h))/sum((i-avg)**2 for i in range(n))*60

def clamp(v,lo,hi):return max(lo,min(hi,v))
def umax(k):return .30+.70*min(1,math.sin(math.radians(k*100/180))*161/112)
def to_k(u):
 if u<=.30:return 0
 a=clamp((u-.30)/.70*112/161,0,1)
 return round(math.degrees(math.asin(a))*180/100)
def to_s(u):
 if u>=.30:return 90
 d=(max(0,u)/.30)**(1/3);return round(clamp(math.degrees(math.acos(clamp(2*(1-d),-1,1))),0,90))
def servo_u(k,s):
 d=1-.5*math.cos(math.radians(s))
 return umax(k)*d**3

def run(kind,delay,tau,gain,artifact,phase):
 # 10h obserwacji po godzinnym rozgrzaniu: NASTAWY PRZYKLADOWE, bez odczytu historii.
 temp=52.; fire=.6; k=to_k(.6);s=90;u=.6;prev_e=None;tf=None;hist=deque(maxlen=31);q=deque([servo_u(k,s)]*(delay+1),maxlen=delay+1)
 last_move=-99; temps=[]; ks=[]; moves=0
 for minute in range(660):
  # umowny odbiór o zmiennej amplitudzie, powtarzalny, nie estymowany z danych
  load=1.7*math.sin(2*math.pi*(minute+phase)/210)+(.8 if 260<=minute<340 else 0)
  pump=artifact*math.exp(-((minute+phase)%40)/5)
  raw=temp+pump
  tf=raw if tf is None else .4*raw+.6*tf; hist.append(tf)
  h=list(hist); v=slope(h[-11:]) if kind=='short' else slope(h)
  if len(h)<10:v=0
  horizon=5*min(1,u/.5); correction=v*horizon/60
  if kind=='short':correction=clamp(correction,-2,2)
  pred=tf+correction; e=52-pred
  if prev_e is None:prev_e=e
  du=.08*(e-prev_e)+.08/30*e
  hi=umax(81)
  if (u>=hi-1e-4 and e>0) or (u<=.0375+1e-4 and e<0):du=.08*(e-prev_e)
  u=clamp(u+du,.0375,hi);prev_e=e
  target_k=min(81,to_k(u));target_s=to_s(u)
  kd=abs(target_k-k)>=10 or (target_k in (0,81) and target_k!=k)
  sd=abs(target_s-s)>=10 or (target_s in (0,90) and target_s!=s)
  if minute-last_move>=5 and (kd or sd):
   if kd and target_k<k:k=target_k
   elif sd and target_s>s:s=target_s
   elif kd:k=target_k
   else:s=target_s
   last_move=minute;moves+=1
  q.append(servo_u(k,s));delayed=q[0]
  fire+=(delayed-fire)/tau
  temp+=(52+gain*(fire-.6)+load-temp)/30
  if minute>=60:temps.append(temp);ks.append(k)
 return {'mae':mean(abs(t-52) for t in temps),'max':max(temps),'min':min(temps),'moves':moves,'under50':mean(t<50 for t in temps),'over54':mean(t>54 for t in temps)}

def main():
 comparisons=[]
 for delay,tau,gain,artifact,phase in product((3,10,18),(15,35,60),(8,16,24),(0,1.5),(0,13)):
  old=run('old',delay,tau,gain,artifact,phase);new=run('short',delay,tau,gain,artifact,phase)
  comparisons.append((old,new))
 print('WYMYSLONE MODELE n=',len(comparisons),'na model 10h, warunki identyczne dla obu wariantow')
 for kind,idx in [('30min',0),('10min_limit2',1)]:
  print(kind,'mediana_MAE',round(median(x[idx]['mae'] for x in comparisons),3),'najgorszy_max',round(max(x[idx]['max'] for x in comparisons),3),'najgorszy_min',round(min(x[idx]['min'] for x in comparisons),3),'mediana_ruchow',median(x[idx]['moves'] for x in comparisons))
 print('krotki lepszy MAE',sum(b['mae']<a['mae'] for a,b in comparisons),'gorszy',sum(b['mae']>a['mae'] for a,b in comparisons),'max_wyzszy',sum(b['max']>a['max'] for a,b in comparisons),'wiecej_ruchow',sum(b['moves']>a['moves'] for a,b in comparisons))
if __name__=='__main__':main()
