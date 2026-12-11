# Przegląd grudnia (01–03.12) — które „wyliczone” stałe regulatora są z danych, a które z założeń

Dane: pełny eksport `/piec/telemetry/1m` za 01–03.12 (3425 próbek, do 03.12 10:42) + wcześniejsze eksporty od 26.11.
Skrypty: `przeglad_grudzien.py` (analizy bez modelu), `identyfikacja2.py` + `model2.py` (nowy model pieca),
`sym2.py` → `WYNIKI-sym2.txt` (symulacje zamkniętej pętli), `test_skokowy.py` (do zrobienia na piecu).

## 1. Co się potwierdziło, co nie — stała po stałej

| Stała (firmware 3.58.41) | Skąd się wzięła | Co mówią dane grudnia | Werdykt |
|---|---|---|---|
| `ZD_D_START` 1,0 °C (do 3.58.39: **3,0**) | noc 30.11→1.12 „odczyt opada 2–5 K przy stojącej pompie” | skok przy starcie pompy: mediana **+0,8** (P25 +0,5 / P75 +1,2), niezależny od poziomu T (korelacja −0,01) i od trendu przed pompą (+0,03) | 3,0 było **błędem** (2 K dorysowane); 1,0→nauka do 0,8 jest nieszkodliwa |
| `ZD_TAU_ART` 8 min, model „czujnik stygnie w postoju” | założenie | profil cyklu pompy (104 cykle): po starcie +0,8 (2–3 min), **minimum ~13 min po starcie**, potem **wzrost** aż do następnego startu. Pompa stoi → T rośnie, pompa chodzi → T spada z opóźnieniem. Model wykładniczy jest fizycznie odwrotny | model **błędny**; przy D≈0,8 skutek mały (+0,8 K biasu pod koniec postoju). Do usunięcia, ale nie jest przyczyną problemów |
| `ZD_UCZ` 0,25, `ZD_TAU_MIN_DO_NAUKI` 10 | dobór ręczny | postój zawsze 20 min → nauka działa, D zbiega do ~0,8 w 4 impulsach | OK (choć sama poprawka zbędna) |
| `ZD_OKNO_MIN` 30, `ZD_MIN_PROBEK` 10 | 30 = „trochę więcej niż cykl pompy” | błąd estymaty trendu wobec trendu 42-min centrowanego: okno 21 → 7,3 K/h, **30 → 6,1**, 42 → 5,7, 63 → 5,6; prawdziwy trend ma medianę **2,9 K/h** | okno 30 rozsądne; **ale estymata jest głośniejsza niż sygnał** (6 vs 3 K/h) — żadne okno tego nie naprawia |
| `ZD_ALPHA` 0,4 (3.58.39: z 0,2) | symulacja siatka.py | RMS trendu: 0,2 → 5,97, 0,4 → 6,13 K/h; różnica w szumie | obojętne; zmiana 0,2→0,4 **nic nie dała ani nie zepsuła** |
| `wyprzedzenieServo` 30 min (× min(1, u/0,5) od 3.58.39) | założenie „regulator musi wyprzedzać bezwładność” | **korelacja estymaty trendu z rzeczywistą zmianą T w następnych 10–30 min: +0,03 (tryb Trend), −0,46 (noc PI), −0,07 (cały grudzień)**. Przewidywanie `Tf + v·H` jest gorsze niż samo `Tf` dla każdego H (H=20: RMS 3,30 vs 2,46 K) | w danych trend **nie ma wartości prognostycznej**; w nocy PI horyzont to tylko ~8 min (u≈0,14), więc szkoda ograniczona. Symulacja mówi odwrotnie (p. 3) — **nierozstrzygnięte**, do testu |
| `ZD_PI_KP` 0,08, `ZD_PI_KI` 0,004 (τI = 20 min) | „eksploracja 6” na starym modelu (tauF **3 min**, natychmiastowe chłodzenie pompą, artefakt 3–4,5 K) | w nocy PI **dominujący okres T i u = 60 min** (42 % mocy widma u) = pętla oscyluje. Identyfikacja (p. 2) daje wzmocnienie 24–55 K na 1,0 u i stałą czasową 60–280 min; SIMC przy zwłoce 15–40 min: **Kc 0,05–0,08, τI 80–160 min → KI 0,0005–0,001**, czyli 4–8× mniej niż dziś | KI prawdopodobnie **za duże**; stary model (bez zwłoki) musiał dać za duże KI. Symulacja na skalibrowanym modelu: KI 0,001–0,002 = ten sam błąd, 10–20 % mniej ruchów |
| `ZD_PI_PROG` 10°, `ZD_PI_ODSTEP_MIN` 5 | dobór ręczny | ruchy 8–8,5/h przy odstępie 5 min = regulator chce ruszać prawie co próg; przy mniejszym KI 5–6,5/h | wtórne wobec KI |
| `ZD_PI_LEAK` 0,30, `ZD_PI_Q` 3 (geometria u) | pomiar użytkownika + założenie | identyfikacja: `leak0` 0,06–0,44 zależnie od tauF (nieoznaczone) | nie do sprawdzenia z tych danych |

## 2. Identyfikacja pieca — czego dane NIE rozstrzygają

Nowy model (`model2.py`: moc ognia za powietrzem z opóźnieniem tauF, straty b, porcja zimnej wody przy pompie mieszana
przez tauMix, podskok czujnika po starcie pompy) dopasowany do 30.11–03.12, G osobno na okna 2 h:

| tauF narzucone | RMSE | b | leak0 | G mediana | K = wzmocnienie [K na 1,0 u] | stała czasowa |
|---|---|---|---|---|---|---|
| 3 min | 1,90 | 0,0036 | 0,06 | 0,20 | 52 | 279 min |
| 8 | 1,87 | 0,0039 | 0,06 | 0,23 | 55 | 253 |
| 15 | 1,86 | 0,0053 | 0,13 | 0,31 | 50 | 187 |
| 25 | 1,87 | 0,0108 | 0,35 | 0,49 | 30 | 93 |
| 40 | 1,88 | 0,0180 | 0,44 | 0,78 | 24 | 56 |

**Zwłoka ognia 3 czy 40 min — ten sam błąd dopasowania.** Dane z zamkniętej pętli (regulator rusza co 5–15 min) nie
pozwalają rozdzielić „wolny ogień” od „duże straty”. Poprzednia identyfikacja (`okna.json`: tauF=20 na granicy, D=5,9 K)
i wcześniejsza (tauF=3) były więc **artefaktami źle uwarunkowanego dopasowania**, a stałe PI dobrane na tych modelach
dziedziczą ten błąd. To jest główna „pomyłka” tego tygodnia: strojenie na modelu, którego dane nie potwierdzały.

Co jest pewne niezależnie od tauF: **0,1 u = 2,4–5,5 K w stanie ustalonym** (silna, nieliniowa pętla — nocą przy u≈0,14
ruch syberka o 10° to ~0,04 u ≈ 1–2 K), a zmiana paliwa zmienia wzmocnienie kilkukrotnie w ciągu doby (G 0,2–1,5).

## 3. Symulacje zamkniętej pętli (`sym2.py`, 3 obiekty × scenariusze noc/zasyp, 8 h, pompa 1/20 min)

Zakłócenie paliwa skalibrowane tak, by **dzisiejszy regulator** odtwarzał noc 02/03.12 (std ~1,9 K, ~74 % w ±2, ~8,5 ruchu/h).
Uwaga: to faworyzuje wariant A (kalibracja pod niego) i świat symulacji jest **bardziej przewidywalny niż rzeczywisty**
(korelacja trendu z przyszłą zmianą: sym +0,10…+0,31, dane −0,46…+0,03).

| wariant | \|e\| | std | ±2 % | ruchy/h |
|---|---|---|---|---|
| **A dziś (3.58.41)** | **1,91** | 2,19 | 69 | 8,1 |
| B A + wyprzedzenie 0 | 3,05 | 3,32 | 41 | 8,1 |
| K A + KI 0,001 | 2,03 | 2,22 | 64 | **6,4** |
| L A + KI 0,002 | 2,00 | 2,25 | 65 | 7,2 |
| M K + D 0 | 2,06 | 2,23 | 64 | 6,3 |
| N M + KP 0,12 | 2,20 | **1,99** | 62 | 7,8 |
| G wyprz 0, D 0, KI 0,001, KP 0,12 | 2,21 | 2,26 | 60 | 5,9 |
| R A + KP 0,04 | 2,51 | 2,84 | 52 | 8,2 |

Wnioski z symulacji: (1) w tym modelu wyprzedzenie **pomaga** (bo zakłócenie jest gładkie) — sprzeczne z danymi, więc
pytania o `wyprzedzenieServo` symulacja nie rozstrzyga; (2) KI 0,001–0,002 daje praktycznie ten sam błąd przy mniejszej
liczbie ruchów; (3) samo obniżenie KP pogarsza; (4) D=0 nic nie zmienia (potwierdza, że poprawka jest zbędna, nie szkodliwa).

## 4. Co z tego wynika — zamiast kolejnego zgadywania stałych

Literatura (Skogestad, reguły SIMC; praktyka strojenia kotłów): nastawy PI wyznacza się z **odpowiedzi skokowej w otwartej
pętli**, a nie z dopasowania do danych zamkniętej pętli — dokładnie na tym polegliśmy. „Lekko za dużo P i I naraz daje ciągłą,
wolną oscylację” — to nasza 60-minutowa fala w nocy PI.

**Propozycja (do decyzji użytkownika), kolejność:**
1. **Test skokowy w dzień** (1 raz, ~3 h, tryb serw RECZNY): ustabilizować T≈50 °C przez 60 min bez ruchu serw, potem
   jednym ruchem otworzyć klapę o ~30° serwa i nie ruszać przez 90–120 min; opcjonalnie wrócić i znów 90 min.
   `python3 symulacje/test_skokowy.py "data start" "data koniec"` policzy K, τ, θ i gotowe `ZD_PI_KP/KI` wg SIMC
   (wersje tight/łagodna). To jedyny sposób, by przestać zgadywać tauF.
2. Dopiero potem 3.58.42: KP/KI z testu (spodziewane: KP ~0,05–0,08, **KI ~0,0005–0,0015**), D=0 (usunięcie poprawki
   wykładniczej), wyprzedzenie — **A/B przez dwie noce** (noc 1: jak dziś, noc 2: wyprzedzenie 0), bo dane i symulacja
   się tu nie zgadzają.
3. Nie zmieniać: okno 30, alpha 0,4, próg 10°, odstęp 5 min — nie są przyczyną.

Jeśli test skokowy jest nie do zrobienia (brak czasu/pilnowania), najbezpieczniejsza „ślepa” zmiana to **tylko KI 0,004→0,0015**
(τI = 53 min): w symulacji neutralna dla błędu, mniej ruchów; wg SIMC nadal po agresywnej stronie, więc bez ryzyka „zbyt wolno”.

## 5. Błędy w moich wcześniejszych wypowiedziach (do sprostowania)
- „Termometr oszukuje, gdy pompa stoi, pokazuje mniej” — **nieprawda** w danych; poprawione w `docs/wykres-chipy-prosto.html`.
- „Pompa 2 min co 21” — nastawa to **1 min ON / 20 min OFF**; „2 min” to rozdzielczość próbek.
- Stare symulacje (`sym_pi.py`, `siatka.py`, `WYNIKI-symulacje.txt`, `WYNIKI-siatka.txt`) używały modelu z tauF=3 min,
  natychmiastowym chłodzeniem przy pompie i artefaktem 3–4,5 K — **ich rankingi wariantów nie są wiarygodne**
  (w tym uzasadnienia dla alpha 0,4 w 3.58.39 i dla KI 0,004 w 3.58.34).
- Wcześniejsza identyfikacja `okna.json` (D=5,9 K, tauF=20 na granicy) — artefakt dopasowania.
