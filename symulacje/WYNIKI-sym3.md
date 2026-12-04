# sym3 (04.12) — co mówią 4 dni danych (01–04.12), symulacje i literatura o nastawach Kp/Ti

Pliki: `sym3.py` (kod), `WYNIKI-sym3.txt` (pełny wydruk), dane: 3 eksporty w `google_drive/` (poza gitem),
4659 próbek 01.12 01:00 → 04.12 07:22.

## 1. Co jest w danych (bez modelu)

Metryka „pasmo” = std średniej 21-min wokół średniej 3-godz. — wahania w skali 20 min…3 h, czyli to,
co robi regulator (bez ząbków pompy i bez wolnego dryfu paliwa). „1 h” = mediana rozrzutu MA21 w oknach 1 h.

| okres | tryb | T śr | pasmo | 1 h | u śr | ruchy/h |
|---|---|---|---|---|---|---|
| 03.12 11:07–12:08 | **ręczny, stałe u 0,05 (otwarta pętla)** | 54,8 | (0,52 — za krótko) | **1,8** | 0,054 | — |
| 03.12 12:08–13:25 | ręczny, stałe u 0,20 | 54,9 | (0,68) | **2,8** | 0,204 | — |
| 01.12 01–11 | podstawowy (histereza) | 54,9 | 1,59 | 3,0 | 0,33 | 1,4 |
| 01.12 14–24 | trend | 48,6 | 1,90 | 3,4 | 0,63 | 1,3 |
| 02.12 00–05 | trend | 50,8 | 2,06 | 5,2 | 0,82 | 1,7 |
| 02.12 05–15 | podstawowy | 44,5 | 2,35 | 4,4 | 0,98 | 0,4 |
| 02/03.12 20–06 | **PI 0,08 / Ti 20** | 56,4 | **1,48** | 3,3 | 0,14 | 8,8 |
| 03/04.12 16–07 | **PI 0,08 / Ti 50** | 56,9 | **0,75** | 2,1 | 0,21 | 8,5 |

Wnioski twarde:
* **Sam piec przy stałym powietrzu wędruje ±1 K w godzinę** (1,8–2,8 K rozrzutu). Tego żaden regulator nie
  usunie w całości — to paliwo (trociny: kanał, zapadanie, zasyp). Dolna granica dla „1 h” to ~1,5–2 K.
* Noc z Ti 20 miała pasmo 1,48 — ~2× więcej niż otwarta pętla → regulator **dokładał** wahań (rezonans
  pętli, okres 40–60 min). Noc z Ti 50: pasmo 0,75, „1 h” 2,1 — na poziomie otwartej pętli. Czyli zmiana
  Ti 20→50 zadziałała w paśmie regulatora (jedna noc vs jedna noc — dowód słaby, ale kierunek dobry).
  Raport z rana („std 2,41, gorzej”) mierzył całość razem z dryfem paliwa (słabe paliwo 01:40–04:00,
  szczyty przy zamkniętym powietrzu) — to nie jest wina nastaw.
* Dawne tryby (podstawowy/trend, 01–02.12) pracowały przy 44–51 °C i u 0,6–1,0 (piec nie dociągał do
  zadanej) — inny reżim, nieporównywalny.

## 2. Identyfikacja z zamkniętej pętli — nie działa (po raz drugi)

ARX na różnicach minutowych (01–04.12): R² 0,07, „najlepsze” opóźnienie 0 — regresja widzi szum kwantyzacji
0,25 °C i sprzężenie regulatora. Jedyna użyteczna liczba: k' ≈ 0,6–0,7 K/min na jednostkę u, zgodna z testem
skokowym (0,8). **Opóźnienia i stałej czasowej z takich danych nie da się wyznaczyć** — tylko test w otwartej
pętli (jest w `docs/TEST-SKOKOWY-checklista.md`, do powtórki 2–3 h po zasypie).

Test skokowy 03.12 sam w sobie jest dwuznaczny: pierwsze 30 min (+2,7 K w 20 min, potem plateau) wygląda
jak **szybki, samoregulujący obiekt** (K ≈ 18 K/u, τ ≈ 15, θ ≈ 5); dopasowanie 12:08–13:25 daje **wolny,
prawie całkujący** (K 157, τ 195, θ 13). Dlatego symulacje liczone na OBU modelach, a nastawy wybrane tak,
żeby były dobre na obu.

## 3. Symulacja (sym3.py)

Obiekt A (wolny) i B (szybki); pompa 20/1 jako zmierzony profil fazowy (+1,0 K po starcie, −0,8 K w 13–15 min,
średnia z 90 cykli); paliwo = addytywna moc zakłócająca (błądzenie losowe + 2–3 zdarzenia/noc), **skalowana
tak, żeby otwarta pętla dawała 2,0 K rozrzutu w 1 h jak w pomiarze**. Regulator = port firmware (EMA 0,4,
przewidywanie 10 min·u/0,5, próg 10°, odstęp 5 min, nauka D). 6 nocy × 10 h na wariant, 9 obiektów
(k' ×0,75…1,25, θ ×0,7…1,3) w teście odporności.

Sprawdzian: bez zakłóceń paliwa pętla przy 0,08/20 **nie huśta się sama** (pasmo 0,02) na żadnym z modeli —
wahania w danych to zakłócenia paliwa wzmacniane przez pętlę, nie niestabilność. Z zakłóceniami model daje
pasmo 1,16 (A) / 0,92 (B) przy 0,08/20 vs zmierzone 1,48 — prawdziwa pętla wzmacnia mocniej niż model
(mniejszy zapas niż zakładamy) — kolejny argument za obniżeniem Kp.

Odporność (średnia po 9 obiektach, pasmo; niżej = lepiej):

| nastawy | A wolny | B szybki | ruchy/h A / B |
|---|---|---|---|
| **0,08 / 20 (do 3.12)** | 1,34 | 0,96 | 8,7 / 8,5 |
| **0,08 / 50 (teraz)** | 1,08 | **0,87** | 8,8 / 8,0 |
| 0,06 / 50 | 1,03 | 0,92 | 8,3 / 6,3 |
| **0,05 / 50 (propozycja)** | 1,02 | 0,98 | 7,6 / 5,5 |
| 0,05 / 80 | 0,99 | 0,99 | 7,6 / 5,3 |
| 0,04 / 80–100 | **0,98–1,00** | 1,04–1,05 | 6,8 / 4,6 |
| 0,03 / 100 | 1,01 | 1,14 | 5,6 / 3,3 |

Odczyt: jeśli piec jest „wolny” (A) — Kp 0,04–0,05 i Ti 80–100 dają −25 % wahań vs 0,08/20; jeśli „szybki” (B) —
Kp 0,08 jest w sam raz, a obniżanie do 0,05 kosztuje tylko +10 %. **Kp 0,05–0,06 z Ti 50–80 jest dobre na
obu** i o 2–3 ruchy/h mniej. Różnice są małe, bo większość wahań to paliwo — nie ma „cudownych” nastaw.

## 4. Literatura (sprawdzone 04.12)

* **SIMC (Skogestad):** Kc = τ/(K(τc+θ)), τI = min(τ, 4(τc+θ)), τc = θ dla „ciasnego” strojenia; dla procesów
  z τ ≫ θ liczy się tylko k' = K/τ, a τI = τ daje za wolny powrót po zakłóceniu, stąd 4(τc+θ).
  Dla A: Kc 0,048 (piKp 48), τI 104 min; τc=2θ: 0,032 / 156. Dla B: Kc 0,083 / τI 15 (τc=θ) … 0,042 / 15 (τc=3θ).
* **Diagnostyka po okresie wahań (ISA / McMillan, Control Global):** okres ≈ 4× opóźnienie → za duże wzmocnienie;
  5–10× → za szybka całka; >10× → problem elementu wykonawczego (luz, krok, ograniczenie prędkości);
  >20× ze stałą amplitudą → cykl graniczny z martwej strefy/rozdzielczości. Nasz okres 40–60 min przy θ 11–17
  to 3–5× θ → **wzmocnienie**; test „ręczny”: jeśli w ręcznym wahania zostają — strojenie niewiele da
  (u nas w ręcznym zostaje ~połowa).
* **Przepustnice powietrza są nieliniowe** (CrossCo, Pyroscope): ta sama zmiana kąta daje inną zmianę przepływu
  przy małym i dużym otwarciu; zalecenie: tabela charakterystyki albo wzmocnienie zależne od wyjścia
  (np. 1+4·u). U nas firmware ma geometrię (Dd³) — czy odpowiada rzeczywistemu przepływowi syberka, nikt nie
  sprawdził; to kandydat na kolejny test (skoki syberka 0→30→60→90 przy stałej klapie).
* Kotły na drewno z PID na O₂ (control.com, hearth.com): praktycy używają **dwóch zestawów nastaw** (rozpalanie
  vs utrzymanie) i ograniczają wyjście 10–85 % — u nas analogia: inne nastawy przy u blisko 0 (zamknięte,
  piec sam grzeje) niż przy u > 0,3.

## 5. Decyzja

Na noc 4/5.12 zostaje propozycja z rana: **piKp 80 → 50, piTi 50**. Jeśli po 2 nocach pasmo ≤ 0,8 i brak
dołków < 52 °C → następny krok **Ti 50 → 80** (nie Kp). Mierzyć „pasmem” i „1 h”, nie samym std.
