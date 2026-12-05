# 1092 + 144 + 36 kombinacji nastaw regulatora na danych 01–04.12 — czy da się dobrać nastawy bez „huśtawki”?

Skrypt: `symulacje/sym_siatka.py` → pełny wydruk `symulacje/WYNIKI-siatka.txt` (46 s, 2 rdzenie).

## Jak liczone
1. Model pieca (`model_pieca.py`) dopasowany do **całych 4 dni** (5169 min): moc ognia = (przeciek 0,68 + 0,32·powietrze)·G(t),
   zwłoka ognia 30 min, straty b 0,018/min, pompa c 0,0013 (mało — zgodne z testem pompy), artefakt czujnika D 2,1 °C.
   G(t) = siła ognia w 44 oknach po 2 h (paliwo) — dopasowana razem z resztą, RMSE 1,9 °C.
   Wniosek z samego dopasowania: **68 % mocy ognia nie zależy od serw** (ogień na przecieku).
2. Regulator Ciągły PI (port firmware 1:1, z korektą czujnika D, przewidywaniem, progiem 10°, odstępem 5 min) puszczany
   w zamkniętej pętli na tym modelu z prawdziwym paliwem G(t), pompą i powrotem z 4 dni. Zadana 55.
3. Siatka 1: piKp {10…200} × piTi {10…240} × wyprzedzenie {0…60} = **1092 kombinacje** (wszystko ustawialne z aplikacji).
   Odporność: 9 wariantów modelu (przeciek 0,55/0,80, zwłoka 15/45, paliwo ×0,85/×1,15, artefakt D 1/4,5).
   Test uczciwości: artefakt pompy o **zmierzonym** kształcie (+1 po starcie, −0,8 w 13–15 min) ×1 / ×2,5 / ×4 —
   kształt, którego korekta D w regulatorze nie zna. Siatka 2: 144 kombinacje stałych firmware (EMA, odstęp, próg).
4. Ranking po okresie PI 02.12 20:20 → 04.12 15:52 (mocne palenie — to, na co narzekamy). Miary: std od zadanej,
   pasmo (wahania 20 min–3 h), **hust = huśtawka 5–60 min** (pompa + regulator), max+ (przegrzanie).

Sprawdzian: nastawy faktyczne 50/50/10 na modelu dają std 2,02 / pasmo 0,49 / hust 0,57; pomiar PI: 2,89 / 1,32 / 1,62
(pomiar z zadaną 58 przez część dnia → bias +2,3). **Model jest ~2,5× spokojniejszy od rzeczywistości** — kształt i amplituda
dołka po pompie w dzień (±5 °C) są większe niż jego średni artefakt. Dlatego test uczciwości ×2,5 i ×4.

## Wynik — co mówi 1092 kombinacji
| nastawy (piKp/Ti/wyprz) | std | pasmo | hust | max+ | ruch/h | uwagi |
|---|---|---|---|---|---|---|
| **obecne 50/50/10** | 2,02 | 0,49 | 0,57 | +7,0 | 5,7 | |
| 80/50/10 (poprzednie) | 1,94 | 0,48 | 0,57 | +7,1 | 6,7 | |
| 100/100/30 | 1,84 | 0,36 | 0,57 | +7,1 | 8,2 | |
| **130/130/45** | 1,78 | 0,30 | 0,57 | +7,1 | 9,1 | kandydat „bezpieczny” |
| 200/200/45 (najlepsze) | 1,69 | 0,26 | 0,56 | +7,1 | 7,0 | najlepsze w 7 z 9 wariantów modelu |
| 10/130/0 (najgorsze) | 3,60 | 0,46 | 0,56 | +13,4 | 0,8 | za słaby — ucieka |

Wpływ parametrów (średnia po pozostałych, okres PI): **piKp 10→200: std 2,91→1,78, pasmo 0,47→0,33** (monotonicznie,
większe = lepiej, aż do granicy siatki); **piTi** 10→240: std 1,95→2,16 (krótsze Ti nieco lepsze na std, dłuższe lepsze
na pasmo — różnice małe); **wyprzedzenie** 0→60: std 2,18→2,04, pasmo 0,48→0,39 (dłuższe = lepiej, bo zwłoka ognia 30 min).
Stałe firmware (EMA 0,2–1,0, próg 5–20°): bez znaczenia (std 1,69–1,77); odstęp ruchów 15 min pogarsza (1,81).

### Najważniejsze: huśtawka 5–60 min jest IDENTYCZNA dla wszystkich 1092 kombinacji
`hust` = 0,56–0,57 przy każdej nastawie; w teście uczciwości ×2,5 → 1,55 i ×4 → 2,48 **dla każdej nastawy co do setnej**.
Czyli wahania o okresie pompy (20–22 min, w dzień ±5 °C) **nie pochodzą od regulatora i żadna nastawa PI ich nie
zmniejszy** — to czujnik zasilania widzi mieszanie wody po starcie pompy (test pompy 04.12: obieg 2–3 min, Δ 1–1,5 °C przy
pompie ciągłej). To samo z `max+` = +7 °C przy każdej nastawie: przegrzanie 04.12 w południe przy powietrzu 4 % — ogień na
przecieku, regulator nie ma już czym zamknąć.

Co nastawy zmieniają naprawdę: **wolne pasmo** (dryf 20 min–3 h za paliwem) — z 0,49 do 0,26–0,30 (o połowę) przy
większym Kp i dłuższym wyprzedzeniu. Przy dużym artefakcie dziennym (×4) przewaga maleje (std 3,18–3,35 dla wszystkich),
ale mocne nastawy nie rozbiegają się (ruch/h 11,5 vs 10,4).

## Zalecenie
1. Huśtawki ±5 °C nie da się „wystroić” — trzeba ją ugryźć od strony instalacji/czujnika (zawór/ bypass na powrocie,
   miejsce czujnika, ewentualnie filtr w firmware ignorujący 15 min po starcie pompy — do rozważenia osobno).
2. Do wypróbowania z aplikacji (bez firmware), krok umiarkowany: **piKp 130, piTi 130, wyprzedzenie 45** —
   w modelu std 1,78 (−12 %), pasmo 0,30 (−40 %), odporne na wszystkie 9 wariantów i na zmierzony kształt artefaktu.
   Jeśli po dobie nie ma więcej ruchów serw niż ~10/h i nie ma rozbiegania przy pompie → można iść na 200/200/45.
3. Nie schodzić poniżej piKp 40 ani Ti > 100 z małym Kp (regulator za słaby, max+ > 9 °C).

Ograniczenia: model liniowy w powietrzu (0,32·G), zakłócenia paliwa G w oknach 2 h (gładsze od prawdziwych), artefakt
pompy uśredniony — wynik to ranking i rzędy wielkości, nie dokładne wartości. Pierwsza wersja (liniowe odtwarzanie różnicowe
na modelu A z testu skokowego) odrzucona: K 157 °C/u dawało absurd (−140 °C) przy zamykaniu powietrza.

## Weryfikacja na danych (05.12) — zalecenie WYCOFANE
Noc 04/05.12 piec chodził z piKp ~130–150 / Ti 50 (odczytane z telemetrii, `WYNIKI-noc-04-05-i-05-12.md`): pasmo 1,58
(noc wcześniej przy 80/50: 0,86), powietrze 4–100 % zamiast 4–57 %, corr(u,T) −0,93 — regulator kopiuje dołki po pompie.
Model premiował wysokie Kp, bo jego artefakt pompy ma kształt zgodny z korektą D regulatora; prawdziwy jest inny i większy.
**Aktualne zalecenie: piKp 80 / piTi 50 / wyprzedzenie 10.** Ranking siatki pozostaje ważny tylko w jednym punkcie:
huśtawka i przegrzania nie zależą od nastaw.
