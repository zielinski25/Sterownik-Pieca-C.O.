#!/usr/bin/env python3
"""Kilka wariantów cienia na już zebranym eksporcie. NIE steruje piecem.
Przewidywana jest przyszła surowa temperatura, nie skutki zmiany nastaw.
"""
import sys
import projekt_trendu as pt
from analiza import read_rows,read_log

def variants(hist, current):
    tf=current['zd_tf'];u=current['zd_u'];scale=min(1,max(0,u/50))
    result={'PI_zapisany':current['zd_pred'],'brak_wyprzedzenia':tf}
    for n in (6,11):
        v=pt.slope_ols(hist[-n:])
        for horizon in (3,5,8):
            delta=max(-2,min(2,v*horizon/60*scale))
            result[f'okno_{n-1}min_wyprz_{horizon}min_limit_2C']=tf+delta
    return result

def main():
    if len(sys.argv)!=3:raise SystemExit('Użycie: wiele_cieni.py eksport.json log_ustawien.txt')
    base,events=read_log(sys.argv[2]);data=pt.collect(read_rows(sys.argv[1]),base,events)
    pt.proposals=variants
    result,_=pt.evaluate(data);pt.show(result)
if __name__=='__main__':main()
