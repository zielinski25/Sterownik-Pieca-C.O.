# 04.12 dzień (eksport 14:36) — po zmianach piKp 50 i zadana 58

**Kiedy co zmieniono (odtworzone z `zd_u`/`zd_pred` przez dopasowanie PI, rms 0,3–0,6 %):** piKp 80 → 50 ok. **07:15**,
zadana 55 → 58 ok. **09:20**. Ti 50 bez zmian.

| odcinek | nastawy | T śr | min–max | pasmo | 1 h | u śr | u = 4 % | trociny (płaszcz) |
|---|---|---|---|---|---|---|---|---|
| noc 03/04 22–06 | 0,08/50/55 | 56,1 | 52,8–61,8 | 0,86 | 2,1 | 25 % | 15 % | 74,9 |
| 07:15–09:20 | 0,05/50/55 | 58,3 | 54,8–61,3 | 0,87 | 2,5 | 20 % | 12 % | 76,7 |
| 09:30–14:36 | 0,05/50/58 | **61,8** | 55,0–**67,8** | **1,75** | **5,1** | 20 % | 20 % | **80,0** |

* Kp 80 → 50 (2 h, 55 °C): pasmo bez zmiany (0,87 vs 0,86) — nie zaszkodziło, w 2 h nic nie widać.
* Od 09:30 jest wyraźnie gorzej, ale przyczyna to nie zadana: płaszcz przystawki 80 °C (najwyżej w 4 dniach, noc 75),
  piec grzeje do 62–68 °C przy powietrzu 4 % — **ogień mocniejszy niż cokolwiek, co regulator może zamknąć**.
  Czy rano był dosypany kosz?
* Mechanizm huśtawki ±5 °C w rytmie pompy (okres 20–22 min): przy tej mocy między pompami T rośnie o 2,4 °C
  (noc 1,5), po pompie spada o 2,5 °C w 15 min (noc 1,4). Regulator widzi spadek po pompie, przewidywanie
  (`zd_pred`, nachylenie −8 °C/h × horyzont) pokazuje 53 °C przy T 57 → **otwiera do 40–57 %** (10:00, 10:58, 11:00…),
  ogień dostaje powietrze i następna górka jest wyższa (67,8). Poprawka pompy (`zd_tkor − T`) nauczyła się tylko
  +0,25 °C (max 1,1), a dołek ma 2,5 °C.
* Pompa 1 min / 20 min przy tej mocy nie nadąża odbierać ciepła — T między pompami idzie w górę 0,12 °C/min.

**Wnioski:** (1) nastaw dziś nie ruszać — ocena po nocy 04/05 (0,05/50/58); (2) do następnej wersji: po starcie
pompy przez ~15 min nie używać przewidywania z nachylenia (horyzont 0) albo nie pozwalać na wzrost u, dopóki T nie
spadnie poniżej zadanej — to usuwa „dolewanie powietrza” po każdym dołku pompowym; (3) rozważyć częstszą pompę
powyżej zadana + 3 °C (np. 1 min / 10 min) — ciepło i tak ma iść do domu (pokój 14–15 °C).
