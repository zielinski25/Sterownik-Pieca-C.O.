# Pogoda (wiatr, ciśnienie, temperatura zewnętrzna) a wahania pieca — dane 01–04.12 + symulacja (04.12)

## 1. Co jest w danych, a czego nie ma
W telemetrii są: `zewn` (−6,9…+6,1 °C), `rh` (82–97 %, czujnik DHT22 na zewnątrz, część czasu 0 = brak odczytu),
`cisn` (1026–1033 hPa). **Wiatru nie ma** — centrala pobiera z Open-Meteo co 15 min `wind_gusts_10m` (porywy) do
funkcji DESZCZ, ale nie zapisuje go do historii. Lokalizacja: Trzemcha Górna 51,0664 N 21,5092 E.

## 2. Zależności godzinowe (33 h pracy PI, 02.12 20:22 – 04.12 07:22)
| czynnik | vs rozrzut 1 h | vs powietrze u | vs T kotła | vs dym |
|---|---|---|---|---|
| zewn | −0,13 | +0,36 | +0,09 | +0,48 |
| ciśnienie | −0,31 | +0,21 | +0,15 | +0,66 |
| rh | −0,13 | +0,34 | +0,12 | +0,51 |

Przy n = 33 h żadna z korelacji z rozrzutem nie jest istotna; 4 dni to jeden stabilny wyż (1026–1033 hPa),
mgła/wysoka wilgotność — pogoda była **jednostajna**, więc z tych dni nie da się wyłuskać jej wpływu.
Rozrzut 1 h wg zewn: −8…−3 °C → 5,0; +3…+7 °C → 4,5 (brak różnicy). Dym rośnie z ciśnieniem i zewn (0,5–0,66) —
czujnik MQ reaguje na wilgotność/temperaturę powietrza w kotłowni, nie traktować jako „spalanie”.

## 3. Fizyka: co może ruszyć piecem przez komin
* Ciąg kominowy Δp = g·h·(ρ_zewn − ρ_spalin), h ≈ 7 m, spaliny 150 °C: zewn −7 °C → 33,8 Pa, 0 °C → 31,5 Pa,
  +6 °C → 29,6 Pa. **Temperatura zewnętrzna zmienia ciąg o ±7 %** — pomijalne wobec paliwa.
* Wiatr: ciśnienie dynamiczne 0,5·ρ·v²: 3 m/s → 6 Pa, 6 m/s → 23 Pa, 10 m/s → 64 Pa, 15 m/s → 145 Pa. Na
  komin/kotłownię działa część (Cp ≈ 0,3), przepływ ∝ √Δp ⇒ mnożnik powietrza: 5 m/s ×1,08, 8 m/s ×1,18,
  10 m/s ×1,27, 15 m/s ×1,55. **Wiatr działa jak ktoś, kto kręci syberkiem o kilkadziesiąt procent** — ale
  mnoży ilość powietrza, więc skutek zależy od tego, ile powietrza piec w ogóle dostaje.

## 4. Symulacja (`sym_wiatr.py`, wyniki `WYNIKI-wiatr.txt`; modele A wolny / B szybki z sym3, PI jak firmware)
Wiatr = średnia + dryf (τ 3 h) + porywy (τ 10 min); scenariusze 2/5/8/12 m/s i „front” 2→10 m/s w 2 h.

**Punkt pracy jak teraz (dużo paliwa, powietrze ~7 %, syberek):** wiatr nawet 12 m/s daje pasmo 0,07–0,11 (paliwo
samo: 0,9). Front 2→10 m/s: odchyłka max +1,3 °C (A) / +0,9 °C (B), regulator nadąża. **Wiatr jest tu bez znaczenia.**

**Punkt pracy „głodny” (mało/wilgotne paliwo, powietrze ~65 %, klapa — jak 01–02.12):**
| scenariusz (model A) | Kp 0,08 / Ti 50 | Kp 0,05 / Ti 50 |
|---|---|---|
| bez zakłóceń | pasmo 1,52, min −6,3 °C, 7 ruchów/h | pasmo 0,52, min −1,3 °C, 0,8 ruchu/h |
| wiatr 5 m/s | 1,78, min −7,9 | 0,67, min −2,0 |
| wiatr 8 m/s | 2,08, min −10,5 | 0,94, min −2,7 |
| wiatr 12 m/s | 2,76, min −15,2 | 1,35, min −4,6 |
| front 2→10 m/s | 2,25, min −10,9 | 0,66, min −1,7 |
| paliwo (sym3) | 1,90, 1 h 5,1 | 1,32, 1 h 3,3 |
Model B: bez zakłóceń 0,11/0,12; wiatr 12 m/s 1,24 (Kp 0,08) vs 0,59 (Kp 0,05).

Dwa wnioski:
1. **Wiatr ma znaczenie tylko przy otwartym powietrzu** (słabe paliwo). Przy 8 m/s podwaja pasmo nawet z dobrymi
   nastawami; przy 12 m/s (wichura) daje dołki −3…−5 °C (Kp 0,05) — tyle co paliwo. Przy powietrzu 7 % nic nie robi.
2. **Znalezisko uboczne:** na modelu A przy otwartym powietrzu pętla z **Kp 0,08 sama oscyluje bez żadnego
   zakłócenia** (pasmo 1,5, dołki −6 °C), z Kp 0,05 jest stabilna. Mechanizm w modelu: przewidywanie 10 min
   (`wyprz`) przy Kp 0,08 jest na granicy stabilności; przy małym powietrzu maskuje to dolne ograniczenie (regulator
   siedzi na 4 %, całka stoi) i krótszy horyzont (`wyprz_u`: 10 min·u/0,5 → 1,4 min przy u 7 %); przy `wyprz 0`
   oscylacja znika także z Kp 0,08. Zgadza się z obrazem 01–02.12 (powietrze 0,6–1,0, T 44–51 bujające ±3 °C — choć to
   był jeszcze stary regulator). **Kolejny argument za piKp 50** — i za sprawdzeniem w danych, co robi PI, gdy
   paliwo zsiądzie i klapa pójdzie w górę (jeszcze nie było takiej nocy na PI).

## 5. Co zrobić
* **Dane wiatru (teraz, bez firmware):** użytkownik pobiera historię godzinową z Open-Meteo dla Trzemchy (PowerShell,
  plik na pulpicie) i załącza — zestawię z nocami, zwłaszcza 01–02.12 (otwarta klapa) i każdą kolejną wietrzną.
* **Firmware (następna wersja, mała zmiana):** dopisać porywy (`fPorywy`, już pobierane) do telemetrii historii
  (`a[11]`, km/h). Wtedy zależność wiatr ↔ wahania policzy się sama po tygodniu.
* **Nastawy:** bez zmian wobec rana (piKp 50, Ti 50, zadana 58). Jeżeli wiatr potwierdzi się w danych przy otwartej
  klapie, to nie Kp, tylko ograniczenie szybkości otwierania klapy/przewidywania przy u > 50 % — do decyzji potem.

## 6. Rzeczywisty wiatr 30.11–04.12 (Open-Meteo, pobrane 04.12 ~12:30 → `pogoda-trzemcha-2026-11-30_12-04.json`)
Godzinowe: prędkość 5–18 km/h (1,5–5 m/s), porywy 8–27 km/h (2–7,5 m/s) — **cały okres słaby wiatr**, w strefie,
w której symulacja (p. 4) i tak nic nie przewiduje. Kontrola czujnika: `zewn` z centrali vs Open-Meteo r = 0,97,
czujnik pokazuje średnio **+4,3 °C więcej** (przy ścianie/domu) — do zapamiętania przy krzywej pogodowej.

| noc | wiatr śr | porywy śr (max) | kierunek | rozrzut 1 h (mediana) |
|---|---|---|---|---|
| 01/02 stary regulator | 9 km/h | 13 (14) | S 172° | 5,7 |
| 02/03 PI 0,08/20 | 8 km/h | 11 (12) | S 186° | 4,7 |
| 03/04 PI 0,08/50 | 11 km/h | 18 (24) | W–NW 284° | **3,4** |

Korelacje godzinowe (71 h, 33 h PI): porywy vs rozrzut 1 h r = −0,16 (PI −0,22), vs u 0,00, vs T +0,15 — **brak
wpływu**; jeśli cokolwiek, to wietrzniejsza noc 03/04 była najspokojniejsza, czyli ocena Ti 20 → 50 nie jest
„zawyżona” przez pogodę — raczej odwrotnie. Rozrzut 1 h wg porywów (PI): 0–12 km/h 5,3; 12–18 4,8; 18–23 3,4;
23–30 4,7. 37 skoków ≥ 3 °C/20 min: porywy w godzinie skoku śr 15,4 km/h vs 15,0 ogółem; 0,47 skoku/h przy
porywach < 15 km/h vs 0,58 przy ≥ 15 — w granicach szumu. Epizod pustego kosza 02.12 11–15: porywy 12–16 km/h, nic
szczególnego.

**Wniosek:** w tym okresie wiatr nie tłumaczy ani skoków, ani różnic między nocami. Prawdziwy test będzie przy
porywach > 40 km/h (11 m/s) **i** otwartej klapie — wtedy ściągnąć pogodę ponownie (Open-Meteo działa z tej sesji)
i porównać. Dopisanie porywów do telemetrii nadal warto (rozdzielczość 15 min zamiast 1 h).
