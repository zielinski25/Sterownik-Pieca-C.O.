# Zależności w 4 dniach danych (01–04.12) — co pomaga, co nie (04.12)

Dane: 4659 próbek minutowych; kanały `a[]` = [zewn, bojler, **kocioł**, kocioł-śr, **powrót**, panel, pokój,
**trociny** (woda z płaszcza przystawki, 50–82 °C), RH, ciśnienie, **dym** (MQ, 0–683)], `k`/`s` kąty serw, `state` bit0 pompa,
bit2 (?) 81 %, bit3 mieszadło. Skrypty jednorazowe — wyniki poniżej, kod w historii czatu / `sym3.py`.

## 1. Opóźnienie pieca widać też w zamkniętej pętli
Korelacja Δu (powietrze) → ΔT kotła: ujemna przy lag −6 min (to regulator reaguje na T), **dodatnia przy
+12…+24 min (r +0,16/+0,17)** — piec odpowiada na powietrze po 12–24 min. Zgodne z testem skokowym (θ 11–17).

## 2. Czujniki, które NIE przewidują skoków
* **trociny** = woda z płaszcza wodnego przystawki (pion nad przystawką, patrz `MAPA_CZUJNIKOW.md`), `ogrz` = pion nad
  piecem C.O.; ten sam obieg. Po wygładzeniu 5 min oba ruszają **jednocześnie** (r 0,96 przy lag 0; przy ±15 min ≈ 0 —
  wcześniejsze „trociny za kotłem o 15 min” było artefaktem cyklu pompy). Przy 11 skokach kolejność losowa (−8…+14 min).
  Różnica (trociny − ogrz) ≈ 18 ± 3 °C stale, nie zapowiada ΔT (r ≤ 0,18). **Użyteczne inaczej:** 02.12 11–15 przy
  wszystkim otwartym i piecu 38–42 °C różnica spadła do 8–10 °C i wróciła do 19–20 °C po ~15:00 — płaszcz stygnie, gdy na
  palenisku nie ma trocin ⇒ kandydat na alarm „kończą się trociny” (< 12 °C przy otwartym powietrzu), do potwierdzenia.
* **dym** (MQ) — r 0,18 z ΔT przy lag 0, nic wcześniej; przy skokach paliwa bez wyraźnego wzorca (raz rośnie, raz spada).
* **powrót** — podąża za kotłem/pompą (r 0,52 przy −6), nic nowego.
* **mieszadło** (w koszu na trociny, co 15,0 min, strąca zawieszone trociny na palenisko): ΔT po 5/10/20/30 min od
  startu = −0,01/+0,06/−0,08/+0,03 °C — **identyczne jak losowo**; faza mieszadła w chwili skoku równomierna (mediana
  7,0 min z 15) ⇒ trociny obrywają się na palenisko **samoistnie, między obrotami**, nie po mieszadle.
* **pompa**: dokładnie 20 OFF / 1 ON (222 biegi, mediana odstępu 21,0 min, bez biegów > 2 próbek). Profil
  czujnika po starcie pompy: +1,0 °C (min 1–2) → −0,8 °C (min 13–15) — sinusoida 21 min, ±0,9 °C; to połowa
  „szumu”, który widzi regulator. Pozorny wzrost udziału pompy przy T 58–64 (13–24 %) to artefakt fazy
  (odczyt jest najwyższy tuż po starcie pompy), nie zmiana trybu.

## 3. Skoki: 27 zdarzeń ≥ 3 °C / 20 min w 4 dni (~7/dobę), 16 w górę, 11 w dół
Żaden z dostępnych czujników nie daje zapowiedzi (patrz 2). **Nie da się ich „wykrywać” wcześniej z tych
danych** — można tylko szybciej reagować po fakcie, a tu ogranicza nas θ 12–20 min, nie regulator.
Większy problem: w nocach PI regulator stoi na dolnym ograniczeniu (u = 4 %, wszystko zamknięte)
**32 % / 15 % / 18 % czasu**, T wtedy średnio 58–59, max 63. Z próbek powyżej 57 °C 38–60 % przypada na
„zamknięte” — czyli **połowy przegrzań regulator w ogóle nie może skorygować**, bo nie ma czym.
To właściwość pieca (ciąg przez nieszczelności ≈ 4 % powietrza wystarcza do 58–63 °C przy dobrym paliwie),
nie nastaw. Opcje: (a) wyższa zadana (regulator pracuje wyżej w zakresie, ma dokąd zamykać) — patrz 4;
(b) fizyczne domknięcie nieszczelności / dolne ograniczenie syberka poniżej 0 nie istnieje;
(c) pogodzić się z górnymi szczytami, a strojenie oceniać tylko po dołkach i paśmie.

## 4. Symulacja: inne temperatury zadane (sym3, oba modele, punkt pracy u = 0,12 przy 55 °C jak w danych)
| zad | nastawy | A wolny: pasmo / % czasu zamknięte | B szybki: pasmo / % zamknięte |
|---|---|---|---|
| 50 | 0,08/50 | 0,99 / 20 % | 1,06 / 28 % (u0 < 0: piec sam grzeje powyżej 50 → stale zamknięte) |
| 55 | 0,08/50 | 1,14 / 16 % | 0,82 / 7 % |
| 55 | 0,05/50 | 0,97 / 9 % | 0,95 / 6 % |
| 60 | 0,08/50 | 1,20 / 13 % | **0,74 / 0 %** |
| 60 | 0,05/50 | 1,02 / 5 % | 0,88 / 0 % |
| 65 | 0,08/50 | 1,23 / 9 % | 0,72 / 0 % |

Odczyt: **niższa zadana = więcej czasu na ograniczeniu i więcej przegrzań**; przy 60 °C regulator prawie nie
dotyka dolnego ograniczenia (zwłaszcza jeśli piec jest „szybki”). Koszt: wyższa średnia T kotła (straty,
powrót), a przy modelu A pasmo nieco rośnie. Użytkownik 04.12: ustawia **58 °C**. Przy 50 °C (B) piec grzeje sam powyżej zadanej i regulator
jest bezradny — to dokładnie reżim z nocy 03/04 04:00–07:00.

## 5. Dwa reżimy paliwa w tych samych 4 dniach
01–02.12: u 0,6–1,0 (prawie wszystko otwarte) i T 44–51 — piec **nie dociągał** do 55 nawet na pełnym powietrzu.
03–04.12: u 0,05–0,2 i T 55–57 — **nadmiar**. Ta sama zadana, ten sam sterownik. Różnica = paliwo
(wilgotność trocin, zasyp, kanałowanie). Bez znacznika czasu zasypu nie da się tego rozdzielić w danych.
Paliwo = kosz na 4–5 worków trocin z mieszadłem, trociny same zsuwają się na palenisko (wyjaśnienie użytkownika 04.12) —
„przycisk zasypu” nie ma sensu. Hipoteza: pełny kosz = większe parcie = więcej paliwa (03–04.12), prawie pusty = głód
(02.12 11–15, wszystko otwarte, 38–42 °C); do sprawdzenia po godzinach zasypów.

## 6. Wnioski do strojenia
1. Nastawy: bez zmian wobec rana — **piKp 50, piTi 50**; ocena po paśmie 20 min–3 h i po dołkach, nie po
   szczytach przy zamkniętym powietrzu (tych nastawy nie zmienią).
2. Jedyne „wykrywanie” skoków, które ma sens: w raporcie/porannym podsumowaniu liczyć osobno
   (a) szczyty przy u = 4 % — paliwo/ciąg, (b) resztę — regulator. Do wprowadzenia w analizie, nie w firmware.
3. Rozważyć zadaną 58–60 °C (decyzja użytkownika).
4. Alarm „kończą się trociny” z różnicy trociny − ogrz (kolejna wersja, po potwierdzeniu 02.12 ~15:00).
