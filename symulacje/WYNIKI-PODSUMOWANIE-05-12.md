# PODSUMOWANIE 05.12 — wszystko od nowa, w jednym miejscu

Skrypt `symulacje/podsumowanie_05_12.py` liczy wszystko poniżej z surowych danych (01.12 01:00 → 05.12 12:59) i zapisuje wydruk
do `WYNIKI-PODSUMOWANIE-05-12.txt`. Ta notatka **zastępuje** `WYNIKI-pompa.md`, `WYNIKI-pompa-inteligentny.md` i
`WYNIKI-wzorce-05-12.md` tam, gdzie się różnią. Mapa czujników: `MAPA_CZUJNIKOW.md` (a[10] = czujnik dymu MQ, **nie** spaliny).

## A. Trzy noce 22–06, zadana 55 °C — pomiar
| noc | T śr | std T | wolne wahania (pasmo) | w 53–57 | u śr / std | klapa > 0° | ruchy/h | okres oscylacji |
|---|---|---|---|---|---|---|---|---|
| 02/03 piKp 80 / piTi 20 | 56,2 | 1,91 | 1,49 | 70 % | 15 / 13 % | 9 % | 8,6 | 42 min |
| **03/04 piKp 80 / piTi 50** | 56,1 | 1,83 | **0,86** | 71 % | 25 / 18 % | 29 % | 7,8 | 20 min (= pompa) |
| 04/05 piKp ~140 / piTi 50 | 55,4 | 1,93 | 1,58 | 69 % | 40 / **31 %** | 44 % | 10,5 | 43 min |
**Fakt 1:** piTi 50 usunęło wolne wahania (1,49 → 0,86). piKp 140 przywróciło je (1,58), podwoiło ruch powietrza i regulator sam
wytworzył cykl ~43 min. Szybkie wahania (std ~1,9) są takie same we wszystkich trzech nocach — nastawy ich nie ruszają.

## B. Ślad pompy (1 min ON / 20 OFF) — 164 cykle
Średni ślad w odczycie kotła: **+1,2 °C** w 1. minucie, **−0,6 °C** w 14. minucie, zero po 19 min. Ale po 20 minutach odczyt jest
średnio **2,3 °C (std 2,8)** gdzie indziej niż przed pompą — w 77 % cykli > 1 °C, w 46 % > 2 °C. To prawdziwa zmiana wody (ogień),
nie pompa. Ruchy serw w pierwszych 15 min po pompie: 70 % przy 72 % czasu — **regulator nie „goni” pompy bardziej niż losowo.**
**Fakt 2:** pompa to ±1 °C; ogień to ±3 °C na cykl. Szybkie wahania z pkt A to ogień. „Ignorowanie dołka po pompie” niewiele da.

## C. Co przewiduje temperaturę za 20–60 min (RMS błędu, °C)
| horyzont | odczyt | zd_tf | **zd_pred (przewidywanie firmware)** | MA 21 min | MA 42 min |
|---|---|---|---|---|---|
| 20 min | 2,43 | 2,44 | **2,89** | 2,15 | **1,87** |
| 40 min | 2,38 | 2,33 | **2,73** | 2,03 | **1,97** |
| 60 min | 2,52 | 2,53 | **2,88** | 2,34 | **2,19** |
Żaden inny czujnik nie wyprzedza temperatury (dym MQ |r| ≤ 0,10, trociny ≤ 0,28 i to tylko faza pompy, powrót = zegar pompy,
pogoda ≈ 0). Wahnięcia w cyklu **zawracają**: ekstrapolacja trendu zawsze pogarsza.
**Fakt 3:** wartość, którą regulator faktycznie steruje (`zd_pred`), przewiduje przyszłość gorzej niż goły odczyt. Średnia 21–42 min — najlepiej.

## D. Klapa vs syberek — odpowiedź wody na ruch serwa (pętla zamknięta!)
| ruch | n | ΔT po 10 / 20 / 40 / 60 min |
|---|---|---|
| klapa +≥20° | 36 | +1,4 / **+2,6 / +2,8** / +1,9 |
| klapa −≥20° | 27 | +1,0 / +0,9 / −0,4 / −0,3 |
| syberek +≥15° (otwarcie) | 198 | −0,9 / −0,8 / −0,2 / −0,9 |
| syberek −≥15° (zamknięcie) | 125 | −0,5 / −1,4 / −1,4 / −1,3 |
Klapa = 0° przez **62 % czasu** (noce 91 / 71 / 56 %) — wtedy regulator rusza wyłącznie syberkiem.
**Fakt 4:** na klapę woda odpowiada wyraźnie; na syberek (większość ruchów regulatora) odpowiedzi wody w danych nie widać.
Pętla zamknięta zaciemnia (serwo rusza, bo T spada) — rozstrzygnie dopiero test w trybie ręcznym.

## E. Symulacja — jeden zestaw, 4 modele, ślad pompy jak zmierzony (std temperatury wody, °C)
| wariant | M1 5 dni | M2 4 dni | M3 szybki ogień | M4 szybki, mały przeciek | śr. | ruchy/h |
|---|---|---|---|---|---|---|
| A dziś 80/50, wyprz 10 | 1,74 | 1,91 | 1,91 | 0,77 | 1,59 | 6,1 |
| B 80/50, wyprz 0 | 1,77 | 1,95 | 1,95 | 0,85 | 1,63 | 5,9 |
| C 130/50, wyprz 0 | 1,66 | 1,88 | 1,90 | 0,58 | 1,50 | 7,3 |
| D 130/50 + trzymaj 12 min po pompie | 1,59 | 1,64 | 1,61 | 0,66 | 1,37 | 5,9 |
| E MA21 + 130/100, wyprz 0 | 1,67 | 1,73 | 1,71 | 0,84 | 1,49 | **3,0** |
| F MA21 + 130/50, wyprz 0 | 1,71 | 1,80 | 1,74 | 0,79 | 1,51 | 3,6 |
| G 140/50, wyprz 10 (= noc 04/05) | 1,61 | 1,83 | 1,86 | 0,51 | 1,45 | 7,8 |
**Sprawdzian uczciwości: model mówi, że G (140/50) jest lepsze od A (80/50) — a zmierzona noc 04/05 była GORSZA od 03/04 (pkt A).**
Model nie odtwarza jedynej rzeczy, którą możemy sprawdzić. Dlatego **symulacja nie może rozstrzygać o nastawach** — jest za
spokojna (brak ±3 °C/cykl zawracających wahnięć ognia, pkt B) i przez to nagradza agresywność. Z modelu zostaje tylko to, co
jest kosztem: filtr MA21 opóźnia o ~10 min (M4: 0,84 vs 0,58), a za to 2× mniej ruchów serw. Wariant D „wygrywa” tylko w modelu
— na danych trzymanie wartości sprzed pompy nie niesie lepszej informacji (RMS 2,87 vs odczyt 2,99…1,81).

## F. Wnioski — co jest pewne, co jest hipotezą
**Pewne (z pomiarów):** (1) piKp 80 / piTi 50 to najlepsza zmierzona noc; piKp 140 szkodzi. (2) Szybkie wahania ±2–3 °C to ogień,
nie pompa i nie nastawy. (3) Przewidywanie `zd_pred` pogarsza informację, na której steruje regulator. (4) Woda reaguje na klapę,
a regulator 62 % czasu rusza tylko syberkiem.
**Hipotezy (do testu):** (a) `wyprzedzenieServo 0` uspokoi powietrze bez straty regulacji — dane za, model obojętny; (b) syberek nie
grzeje wody — wtedy regulator powinien pracować klapą; (c) filtr MA21 w firmware zmniejszy ruchy serw 2× kosztem ~10 min opóźnienia.

## G. Co robić — kolejność
1. **Teraz (aplikacja):** `piKp 80`, `piTi 50`, `wyprzedzenieServo 0`. Jedna noc. Porównanie z 03/04 (pasmo 0,86, std u 18 %).
2. **Test nocny w trybie ręcznym (45 min każdy krok):** klapa 0/syb 90 → 0/40 → 0/90 → 30/90 → 0/90. To jedyny sposób, by
   rozstrzygnąć hipotezę (b) — i dopiero wtedy ma sens zmiana firmware (zakres regulatora od klapy).
3. **Firmware — nic do czasu wyniku testu.** Wszystkie wcześniejsze propozycje (`zdTrzymajMin`, `piFiltrMin`) zawieszone.
4. Poza regulatorem: hydraulika (bojler / powrót / pokój 12–16 °C) — zdjęcie i dotyk rur po powrocie.

---
# UZUPEŁNIENIE (05.12, późniejsze) — czy „górki/dołki po pompie same się korygują” i symulacja na prawdziwych zakłóceniach

## H. Dołek po pompie NIE koryguje się sam — to prawdziwe wychłodzenie wody (164 cykle)
| odchyłka w min 11–17 (dołek) | n | odchyłka po 20 min |
|---|---|---|
| −9…−2 °C | 39 | **−3,2** (std 1,7) |
| −2…−1 | 41 | −0,65 |
| −1…0 | 37 | +1,3 |
| > 0 | 47 | +2,8 |
Korelacja dołek → stan po 20 min: **+0,91, nachylenie 1,4** (1,0 = dołek zostaje w całości). Tylko średni ślad (+1,2 / −0,6 °C)
jest przejściowy; wszystko ponad to zostaje i pogłębia się. **Regulator ma na to reagować** — ignorowanie zabiera mu 12–15 min.
* Wielkość dołka tłumaczy w 51 % różnica kocioł − powrót (dołek ≈ 11,4 − 0,79·(T−powrót)); przy 12 °C różnicy ~−1 °C, przy 16 °C ~−1,3.
* **Mechanizm (profil fazowy wszystkich czujników):** powrót po 1-minutowej pompie **rośnie przez 8 min do +5,8 °C** i wraca po 17 min;
  szczyt powrotu = kocioł − 10 °C (r 0,85). Po wyłączeniu pompy woda **dalej krąży grawitacyjnie ~15 min** krótką pętlą (woda
  z kotła wraca na powrót tylko 10 °C chłodniejsza — grzejniki schłodziłyby ją bardziej; najkrótsza pętla bez zaworu to gałąź
  bojlera, ale z danych nie da się tego rozstrzygnąć — zdjęcie rur). Kocioł w tym czasie traci ciepło — to jest „dołek”.
  Bojler w cyklu +0,05 °C, trociny −0,3, pokój 0.

## I. Symulacja „na resztach” (`sym_replay.py`, `WYNIKI-replay.txt`) — prawdziwe zakłócenia, modelowany tylko wpływ powietrza
Zamiast sztucznego śladu pompy: z danych wyjęto wszystko, czego model nie tłumaczy powietrzem (ogień, pompa, dokładanie) i
puszczono te same zakłócenia z innym regulatorem. **Sprawdzian:** replay z rzeczywistymi nastawami odtwarza pomiar każdej nocy
(std T 1,94/1,92/2,09 vs zmierzone 1,86/1,92/2,05; pasmo 1,42/0,85/1,76 vs 1,33/0,84/1,74; std u 14/19/32 vs 13/19/33).
Trzy warianty siły powietrza (M1 wolny ogień, M3 szybki, M5 silne powietrze) — wyniki (śr. std T z 3 nocy / % czasu w ±2 °C / ruchy/h):
| wariant | M1 | M3 | M5 | ruchy/h |
|---|---|---|---|---|
| **A 80/50, wyprz 10 (dziś)** | **2,04 / 60 %** | 2,00 / 64 % | 2,03 / 63 % | 8,0 |
| B 80/50, wyprz 0 | 2,13 / 60 % | 2,11 / 62 % | 2,17 / 61 % | 7,3 |
| C 130/50, wyprz 0 | 1,96 / 60 % | 1,92 / 62 % | 1,93 / 63 % | 8,6 |
| D trzymaj 12 min po pompie | 2,13 / 52 % | 2,16 / 56 % | 2,21 / 53 % | 6,8 |
| E zamroź 12 min po pompie | 2,26 / 47 % | 2,23 / 53 % | 2,39 / 49 % | 4,4 |
| F steruj tylko w min 15–20 po pompie | 2,33 / 48 % | 2,32 / 50 % | 2,55 / 44 % | 3,1 |
| G jw. z Kp 160 | 2,16 / 42 % | 2,16 / 47 % | 2,38 / 38 % | 4,1 |
| H MA21 130/100 | 2,19 / 50 % | 2,05 / 59 % | 2,18 / 52 % | 7,3 |
| L 200/50, wyprz 0 | 1,82 / 56 % | 1,79 / 60 % | 1,83 / 58 % | 9,5 |
**Każdy wariant „nie reaguj na pompę” (D–G) jest gorszy od dzisiejszego** we wszystkich trzech modelach: +0,1…+0,5 °C std,
czas w ±2 °C spada z 60 % do 42–53 %. Zyskuje tylko liczba ruchów serw. Odpowiedź na pytanie: **nie — dołki nie są artefaktem
pompy, który sam zniknie; regulator ma na nie reagować.** Filtr MA21 też przegrywa (opóźnienie na prawdziwym, niezawracającym
w tym modelu zakłóceniu) — wycofuję propozycję `piFiltrMin`. `wyprzedzenieServo 0` (B) w replayu lekko gorsze niż 10 — nie zmieniać.

## J. Kp — pytanie pozostaje OTWARTE (uczciwie)
Replay mówi: Kp 140 na nocy 03/04 dałoby 1,56 zamiast 1,92, a Kp 80 na nocy 04/05 dałoby 2,28 zamiast 2,05 — czyli **gorszy wynik
nocy 04/05 to trudniejsza noc, nie Kp**. Zakłócenie niezależne od powietrza (suma 60-min): 02/03 std 3,5 °C, 03/04 **2,3**, 04/05 2,9
— najlepsza noc była też najspokojniejsza. Ale wpływ powietrza w replayu jest z modelu, którego nie da się zweryfikować w pętli
zamkniętej (model tłumaczy ~0 % wariancji minutowej ΔT). Pomiar mówi „80 lepsze”, model „140 lepsze”, a jedno i drugie jest
zmieszane z paliwem. **Rozstrzygnięcie tylko testem naprzemiennym:** przez 3 noce zmieniać piKp 80 ↔ 140 co 3 h (22, 01, 04),
reszta bez zmian; porównanie par godzin z tej samej nocy usuwa wpływ paliwa.

## K. Zalecenia po uzupełnieniu (zastępują pkt G)
1. Nastawy teraz: **piKp 80 / piTi 50 / wyprzedzenieServo 10** (bez zmian — nic nie udowodniło, że coś innego jest lepsze).
2. Test naprzemienny Kp 80 ↔ 140 co 3 h przez 3 noce (ustawianie z aplikacji; mogę dać harmonogram).
3. Test ręczny klapa/syberek (pkt G.2) — nadal najcenniejszy brakujący pomiar.
4. Firmware: bez zmian. `zdTrzymajMin`, `piFiltrMin`, „steruj tylko poza pompą” — **wycofane na podstawie replayu**.
5. Hydraulika: po pompie przez 15 min krąży grawitacyjnie krótka pętla (powrót +5,8 °C) — przy zdjęciu rur sprawdzić, czy to
   gałąź bojlera; zawór zwrotny/klapa grawitacyjna na tej gałęzi zlikwidowałaby większość dołka.

---
# L. CEL WŁAŚCIWY: żeby kocioł nie uciekał do 40 ani do 80 °C (05.12, na pytanie użytkownika)
Skoki ±2–3 °C to objaw; liczy się, czy temperatura główna trzyma się w paśmie. Pomiar z 5 dni (6428 min):
| zakres | czas | |
|---|---|---|
| < 45 °C | 6,3 % (6,7 h) | wszystko 01–02.12 |
| 45–50 | 11,0 % (11,8 h) | głównie 01–02.12 |
| **50–65** | **81,8 %** | |
| 65–70 | 0,9 % (1,0 h) | 04.12 10:35–14:19, zadana wtedy 58 |
| > 70 | **0 %** (max 67,8) | |
Od wieczora 02.12 (PI + regularna obsługa): **min 51,5, max 67,8** — kocioł nie uciekł ani razu poza 50–68.

**Ucieczki w dół (5 epizodów, do 37,5 °C):** za każdym razem powietrze było na **95–99 % przez godziny** (02.12 08:26–15:10:
405 min przy 99 %, trociny 67→56) — **paliwo się skończyło / przestało się palić.** Żadna nastawa tego nie naprawi; regulator już
dał wszystko. Powietrze przekroczyło 90 % na 27 / 38 / 321 min przed spadkiem poniżej 48 °C — jest czas na komunikat.
**Ucieczki w górę (4 epizody, do 67,8):** za każdym razem regulator był **już na minimum** (klapa 0°, powietrze 5–9 %) i ogień
palił sam (świeży zasyp w dzień, 67 % mocy niezależne od serw). Zamknąć bardziej się nie da.

**Co z tego wynika — dwie proste rzeczy, obie settable z aplikacji, bez ruszania PI:**
1. **„Dołóż” (Telegram + aplikacja):** powietrze ≥ 90 % przez ≥ 30 min **i** temperatura spada → komunikat; powtórka co godzinę.
   W danych zadziałałby 01.12 ~19:00, 02.12 ~03:00 i ~08:30 — na 1–5 h przed 41 / 43 / 37 °C. Zero ryzyka, zero wpływu na regulację.
2. **„Zrzut ciepła”:** gdy T > zadana + 8 (np. 63) i regulator na minimum → pompa ciągła, aż T < zadana + 4. Z testu 04.12: pompa
   ciągła w 3 min wyrównuje powrót do zasilania −1 °C i oddaje ciepło do domu/bojlera (pokój 12–16 °C — jest gdzie). Firmware ma
   już wymuszenie pompy przy alarmie przegrzania (wysoki próg) — to ten sam mechanizm z niższym, nastawialnym progiem.
Reszta (piKp/piTi/wyprzedzenie, pompa-dołek) decyduje o ±2 °C wokół 55 — i tam PI już robi, co może.

---
# M. Dokładnie to, o co prosi użytkownik: regulator NIE atakuje składowej cyklicznej (pompa), reaguje tylko na resztę
**Ile regulator dziś „atakuje” cykl pompy (dane od 02.12 20:20, średnia wg fazy cyklu):** składowa cykliczna T = 1,78 °C
(szczyt–dołek), w powietrzu **±3,2 % (6,5 % szczyt–dołek) = 1 % wariancji ruchu powietrza**. 99 % tego, co regulator robi, to
reakcja na zmiany niecykliczne. `zd_pred` ma składową cykliczną 1,1 °C — przewidywanie jej nie powiększa.
**Symulacja (replay, prawdziwe zakłócenia, 3 noce × 3 modele):** wariant „profil cykliczny” — regulator uczy się średniego śladu
pompy (21 punktów po fazie, EMA 0,2) i odejmuje go od odczytu; na resztę reaguje normalnie (klasa `Profil` w `sym_replay.py`).
| wariant | M1 std / ±2 / ruchy | M3 | M5 |
|---|---|---|---|
| A dziś 80/50/10 | 2,04 / 60 % / 8,0 | 2,00 / 64 % / 8,1 | 2,03 / 63 % / 8,2 |
| **P profil cykliczny 80/50/10** | 2,09 / 55 % / 7,2 | 2,01 / 60 % / 7,6 | 2,03 / 60 % / 7,2 |
| P profil 130/50/10 | 1,92 / 53 % / 8,9 | 1,87 / 56 % / 8,9 | 1,89 / 55 % / 9,3 |
| C 130/50/0 bez profilu | 1,96 / 60 % / 8,6 | 1,92 / 62 % / 8,5 | 1,93 / 63 % / 8,0 |
**Wynik: obojętny** (±0,05 °C std, ±2 °C o 3–5 pkt gorzej, ruchy serw o 10 % mniej). Nie szkodzi, nie pomaga — bo nie ma czego
odejmować: reakcja na cykl pompy to 1 % pracy regulatora. Jeśli użytkownik chce — wariant jest gotowy do firmware (zastąpiłby
wymyśloną poprawkę D, która i tak nic nie robi) jako opcja `zdProfilPompy 0/1`; nie zmieni zachowania temperatury.

---
# N. DECYZJA — co będzie najlepsze (przegląd nastaw wg właściwego kryterium)
Dotąd porównywałem nastawy po „std” — a std nagradza tłumienie drobnych wahnięć i przez to pchało w górę Kp, wbrew pomiarowi.
Kryterium użytkownika to **trzymać temperaturę główną**: czas w ±3 °C od zadanej, brak ucieczek > 5 °C. `sym_final.py` → `WYNIKI-final.txt`:
216 replayów (prawdziwe zakłócenia; 3 noce + cały okres PI 02.12 20:20 → 05.12 13:00; 3 modele siły powietrza; piKp 50–220, piTi 30–120, wyprzedzenie 0/10/20).

| nastawy piKp/piTi/wyprz | czas w ±3 °C (śr.) | najgorszy przypadek | > 5 °C od zadanej | std u | ruchy/h |
|---|---|---|---|---|---|
| **80 / 30 / 0** | **81 %** | **72 %** | **5,3 %** | 18 % | 7,8 |
| 110 / 30 / 0 | 80 % | 70 % | 5,2 % | 20 % | 8,4 |
| 50 / 30 / 10 | 80 % | 72 % | 5,5 % | 17 % | 7,2 |
| 80 / 50 / 0 | 79 % | 69 % | 6,0 % | 17 % | 7,5 |
| 80 / 50 / 10 (dziś) | 77 % | 65 % | 6,5 % | 19 % | 8,4 |
| 50 / 50 / 10 (04.12) | 77 % | 67 % | 6,2 % | 15 % | 6,7 |
| 140 / 50 / 10 (noc 04/05) | 70 % | **48 %** | 9,1 % | 25 % | 10,0 |
Średnie brzegowe (czas w ±3 °C): piKp 50: 75 · 80: 74 · 110: 69 · 140: 64 · 180: 60 · 220: 56 — **im wyżej Kp, tym gorzej**;
piTi 30: 74 · 50: 69 · 80: 64 · 120: 59; wyprzedzenie 0: 71 · 10: 67 · 20: 61.
**Teraz model i pomiar mówią to samo:** Kp 140 jest gorsze (pomiar: noc 04/05 najgorsza; model: 70 % / najgorszy przypadek 48 %),
przewidywanie szkodzi (pomiar: `zd_pred` przewiduje gorzej niż odczyt; model: 0 > 10 > 20). To zamyka pytanie z pkt J.

**Decyzja: `piKp 80`, `piTi 30`, `wyprzedzenieServo 0`.** Zysk wobec dziś: +4 pkt czasu w ±3 °C, najgorszy przypadek +7 pkt,
ucieczki > 5 °C 6,5 → 5,3 %, o 7 % mniej ruchów serw. Różnice są małe, ale kierunek jest zgodny w 3 modelach, w najgorszym przypadku
i w pomiarze. Ryzyko: Ti 30 to krok w stronę Ti 20 z nocy 02/03 (wolne wahania 1,49); jeśli po nocy pasmo (std średniej 21-min)
wyjdzie > 1,2 — wrócić do `piTi 50` i zostawić tylko `wyprzedzenieServo 0` (79 %, drugi wybór).
Pozostałe 5 % czasu poza ±5 °C to paliwo (pkt L) — tam pomoże tylko „Dołóż” i „Zrzut ciepła”, nie PI.

---
# O. Eksport 05.12 23:41 (`google_drive/akwarium-367be-default-rtdb-05-2043-export.json`) — pierwsze godziny na 80/30/0
* **Nastawy potwierdzone z telemetrii** (regresja regulatora): od ~13:30 `piKp 78 / piTi 30 / zadana 55,0` (R² 0,92–0,94),
  `wyprzedzenieServo 0` od 13:17 (`zd_pred` = `zd_tf`). Wcześniej 05.12 06–12: 138 / 59 / 54,8.
* **14:00–17:00: paliwo się kończyło** — powietrze 97 % (≥ 90 % przez 91 % czasu), T 53,5 → 48,0, trociny 74 → 69,8; dokładanie
  15:50 i 16:32 (czujnik dymu 611 / 763), potem T do 61,8 (17:xx). Komunikat „Dołóż” (pkt L) odezwałby się **14:28**.
  21:00–22:00 znów: T 54,3 → 50,5 przy powietrzu 20 → 94 %, trociny −5 — ogień słabnie.
* Wieczory 17:00–23:41 (ta sama pora, inne paliwo — porównanie orientacyjne):
  | dzień | nastawy | T śr | std | pasmo | w ±3 °C | min–max | u śr / std | ruchy/h |
  |---|---|---|---|---|---|---|---|---|
  | 02.12 | 80/20/10 | 56,1 | 2,82 | 2,07 | 74 % | 50,0–64,5 | 26 / 26 % | 8,4 |
  | 03.12 | 80/50/10 | 57,3 | 1,73 | 0,62 | 74 % | 54,0–63,3 | 13 / 9 % | 8,8 |
  | 04.12 | ~140/50/10 | 56,6 | 1,39 | 0,67 | 90 % | 53,5–60,8 | 20 / 18 % | 10,1 |
  | **05.12** | **80/30/0** | 55,3 | 2,41 | **2,34** | 79 % | 50,5–61,8 | 45 / 27 % | **6,8** |
  Za wcześnie na wnioski: w tych 6,5 h były dwa zdarzenia paliwowe (zasyp 16:32 → 61,8; słabnięcie 21:00 → 50,5), które
  robią całe „pasmo”. Mniej ruchów serw (6,8/h) zgodnie z symulacją. **Rozstrzyga noc 22–06**: jeśli pasmo > 1,2 → `piTi 50`
  (zostawić `wyprzedzenieServo 0`); jeśli ≤ 1,0 — zostaje 80/30/0.

---
# P. Noc 05/06 na 80/30/0 — eksport 06.12 13:42 (`google_drive/…-06-1342-export.json`; luka w danych 23:41–01:00)
| noc | nastawy | T śr | std | pasmo | w ±3 °C | w ±2 °C | min–max | u śr / std | klapa > 0 | ruchy/h | zewn |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 02/03 | 80/20/10 | 56,2 | 1,91 | 1,49 | 85 % | 70 % | 52,8–63,0 | 15 / 13 % | 9 % | 8,6 | −4,6 |
| 03/04 | 80/50/10 | 56,1 | 1,83 | 0,86 | 86 % | 71 % | 52,8–61,8 | 25 / 18 % | 29 % | 7,8 | +5,5 |
| 04/05 | ~140/50/10 | 55,4 | 1,93 | 1,58 | 88 % | 69 % | 51,5–60,5 | 40 / 31 % | 44 % | 10,5 | +4,8 |
| **05/06** | **80/30/0** | 54,8 | **1,52** | 1,21 | **96 %** | **86 %** | **52,3–59,3** | 69 / 13 % | 100 % | **4,8** | +4,4 |
Nastawy z regresji: piKp 81 / piTi 30 / zad 55,1, wyprzedzenie 0 (R² 0,88). Poza ±5 °C: 0 % czasu. Godzinowe std 0,5–0,9
(wyjątek 03:00: 2,0, wahnięcie 52,5–59,3). Pasmo 1,21 = dokładnie na progu reguły (> 1,2 → Ti 50), ale liczone na krótszej nocy
(luka 80 min) i wszystkie pozostałe miary — te, o które chodzi (czas w ±3/±2, zakres min–max, ruchy serw) — są **najlepsze z czterech nocy**.
**Decyzja: zostaje 80/30/0.** Zastrzeżenie: ogień był całą noc słaby (powietrze 59–79 %, klapa 30–49°, regulator **100 % czasu
w zakresie klapy**, nie syberka) — czyli w strefie, gdzie wg pkt D regulator realnie działa. Przy mocnym paliwie (zakres syberka)
może być inaczej — potrzebna druga noc. Pokój 16,4 → 17,1 (najcieplej w całym okresie).
**06.12 06:00–13:42: paliwo się kończy** — powietrze ≥ 90 % przez 86 % czasu, klapa 78 → 146°, T 54 → 50,9 (12:00), trociny 77 → 73,6.
„Dołóż” odezwałoby się ~06:30. Na 13:42 kocioł 51, powietrze 100 % — dołożyć.

---
# Q. Eksport RTDB 01.12 01:00–08.12 00:37 (czas lokalny; załącznik z 07.12)

Loader `dane.py` po scaleniu i deduplikacji po sesji+`ts` odczytał **9 992 unikalne próbki** (co ok. minutę), od 01.12 01:00:28 do 08.12 00:37:04. Jest jedna luka >5 min: **01.12 13:11, 6,47 min**. `zd_u` jest obecne w 7 474 próbkach (74,8%); najstarszy fragment nie ma wszystkich pól PI. Temperatury niżej to `a[2]/10` (zasilanie kotła), a temperatura trocin to `a[7]/10` (płaszcz wodny paleniska). `a[10]` pozostaje surowym ADC MQ i nie jest interpretowane jako temperatura.

## Regresja nastaw

Dopasowanie według `Δu = Kp·Δe + (Kp/Ti)·e`, `e = zad − zd_pred`; `u` przeliczono na ułamek 0–1, a podane `Kp×1000` jest porównywalne z nastawą firmware. Wspólne dopasowanie całego eksportu (4 827 nie-nasyconych par) daje **R²=0,746**, więc jedna nastawa nie opisuje całego zakresu — dopasowanie podzielono na noce/odcinki:

| okres lokalny | pary | Kp×1000 | Ti [min] | zad [°C] | R² | uwaga |
|---|---:|---:|---:|---:|---:|---|
| 02/03 | 325 | 75 | 19 | 55,02 | 0,906 | zgodne z wcześniejszym okresem 80/20/55 |
| 03/04 | 400 | 77 | 50 | 54,99 | 0,903 | zgodne z 80/50/55 |
| 04/05 | 361 | 147 | 50 | 55,02 | 0,972 | odpowiada podwyższonemu Kp w raporcie P |
| 05/06 | 476 | 76 | 29 | 55,00 | 0,898 | zgodne z 80/30/55 |
| 06/07 | 0 | — | — | ok. 55* | — | u nasycone na 99%; nie ma danych do identyfikacji Kp/Ti |
| 07/08, 22:00–00:37 | 128 | 75 | 28 | 52,01 | 0,888 | tylko 2,6 h, noc niepełna |
| 07.12, 21:00–23:59 | 126 | 78 | 30 | 51,90 | 0,936 | potwierdza nastawę około 80/30 i cel 52°C w chwili ostrzeżenia |

\* Cel 55°C dla 06/07 jest zgodny z poprzednim okresem i regresją 07.12 01:00–12:00 (127 par; zad 54,97°C; R²=0,941), ale tej nocy nie da się odtworzyć z regresji z powodu nasycenia wyjścia. Odcinek 07.12 12:00–18:00 (274 pary) ma R²=0,604; prawdopodobnie obejmuje zmianę nastaw/celu, dlatego nie użyto go do dopasowania jednego zestawu.

## Godzinowo — 07.12, dzień ostrzeżenia

`T` = średnia ± odchylenie standardowe i min–max w °C; `u` = średnie `zd_u` [%]; `k/s` = średnie pozycje serw [° serwa]; `ruchy` = liczba zmian k lub s o co najmniej 1°; `pompa` = procent próbek z pompą włączoną.

| godz. | T śr ± std | min–max | zd_u śr | k śr | s śr | ruchy | pompa |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 00 | 44,7 ±0,6 | 43,5–45,5 | 99,0 | 180,0 | 90,0 | 0 | 10,0% |
| 01 | 44,4 ±0,5 | 43,5–45,3 | 99,0 | 180,0 | 90,0 | 0 | 6,7% |
| 02 | 43,3 ±0,7 | 42,0–44,8 | 99,0 | 180,0 | 90,0 | 0 | 10,0% |
| 03 | 42,4 ±0,4 | 41,8–43,0 | 99,0 | 180,0 | 90,0 | 0 | 10,0% |
| 04 | 42,5 ±0,5 | 41,8–43,5 | 99,0 | 180,0 | 90,0 | 0 | 10,0% |
| 05 | 40,6 ±0,9 | 39,5–42,8 | 99,0 | 180,0 | 90,0 | 0 | 6,7% |
| 06 | 40,8 ±0,9 | 39,0–42,5 | 99,0 | 180,0 | 90,0 | 0 | 6,7% |
| 07 | 39,2 ±1,2 | 37,3–41,3 | 99,3 | 171,5 | 90,0 | 2 | 5,0% |
| 08 | 40,0 ±3,0 | 37,8–45,5 | 96,7 | 111,6 | 90,0 | 10 | 3,3% |
| 09 | 47,1 ±1,9 | 44,8–51,3 | 95,3 | 117,3 | 90,0 | 9 | 10,0% |
| 10 | 52,3 ±2,4 | 48,5–57,0 | 84,7 | 73,6 | 90,0 | 9 | 8,8% |
| 11 | 58,7 ±2,7 | 53,5–63,5 | 27,7 | 12,2 | 58,9 | 9 | 10,0% |
| 12 | 57,0 ±1,3 | 54,5–59,8 | 21,7 | 1,0 | 68,1 | 10 | 10,0% |
| 13 | 59,9 ±2,9 | 55,0–66,5 | 17,2 | 1,4 | 59,1 | 11 | 10,0% |
| 14 | 56,7 ±1,1 | 54,5–59,0 | 8,3 | 0,0 | 38,0 | 11 | 10,0% |
| 15 | 56,5 ±1,6 | 54,5–60,0 | 10,8 | 0,0 | 39,8 | 11 | 6,7% |
| 16 | 54,7 ±1,1 | 53,0–57,3 | 25,1 | 3,3 | 65,6 | 7 | 10,0% |
| 17 | 55,6 ±2,9 | 52,0–61,5 | 9,1 | 0,0 | 39,0 | 8 | 10,0% |
| 18 | 52,2 ±3,0 | 46,0–57,0 | 43,3 | 14,4 | 83,1 | 11 | 10,0% |
| 19 | 51,7 ±2,5 | 46,0–56,8 | 52,7 | 27,6 | 88,7 | 8 | 10,0% |
| 20 | 51,4 ±1,1 | 49,3–53,5 | 52,6 | 24,7 | 90,0 | 4 | 10,0% |
| 21 | 47,8 ±1,9 | 45,3–54,8 | 93,5 | 120,0 | 90,0 | 8 | 10,0% |
| 22 | 53,7 ±1,0 | 52,3–55,8 | 24,0 | 1,7 | 81,4 | 8 | 6,8% |
| 23 | 53,7 ±0,9 | 52,3–55,8 | 9,5 | 0,0 | 43,3 | 10 | 10,0% |

## Cały okres i rozdzielenie według celu

W całym surowym eksporcie T śr=53,29°C, std=5,50°C, zakres 37,3–67,8°C; `zd_u` śr/std=46,6/37,2%, klapa k>0 przez 52,9% próbek, 6,0 ruchu/h, pompa ON przez 9,4%. To miesza różne cele i okresy przed/po PI, więc poniżej miary odchyłek liczę osobno dla odcinków ze stałym celem. Pasmo to std(MA21−MA181) w ciągłych fragmentach, bez przenoszenia okien przez luki >150 s.

| odcinek z danymi PI | n / czas | zad | T śr | std | pasmo | w ±2°C | w ±3°C | poza ±5°C | min–max | u śr/std | k>0 | ruchy/h | zewn. śr |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 02.12 18:39–07.12 12:00 | 6 718 / 112,0 h | 55 | 54,38 | 5,29 | 1,32 | 43,8% | 57,7% | 25,6% | 37,3–67,8 | 48,5/37,7 | 48,9% | 7,2 | +3,2 |
| 07.12 18:00–08.12 00:37 | 395 / 6,6 h | 52 | 51,90 | 2,72 | 2,30 | 59,0% | 73,2% | 7,3% | 45,3–57,0 | 42,7/30,3 | 50,9% | 8,4 | +4,4 |

12:00–18:00 dnia 07.12 pominięto z wyliczeń odchyłek celu: regresja ma R²=0,604 i nie daje pewnej stałej zadanej dla tego przejściowego odcinka.

## Noce 22:00–06:00 i porównanie z tabelą P

Pasmo = std(MA21−MA181); dla nocnej próbki krótszej niż 181 min nie jest wyliczane. `u` podano jako średnia/odchylenie [%], klapa >0 jako udział próbek, ruchy serw na godzinę. Dla 06/07 przyjęto zad 55°C; 07/08 ma tylko dane do 00:37.

| noc | zad | T śr | std | pasmo | w ±2°C | w ±3°C | poza ±5°C | min–max | u śr/std | k>0 | ruchy/h | zewn. śr |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 02/03 | 55 | 56,23 | 1,91 | 1,49 | 69,9% | 85,2% | 2,9% | 52,8–63,0 | 15,3/13,5 | 8,8% | 8,6 | −4,6 |
| 03/04 | 55 | 56,10 | 1,83 | 0,86 | 70,8% | 85,8% | 2,5% | 52,8–61,8 | 25,1/18,5 | 29,0% | 7,8 | +5,5 |
| 04/05 | 55 | 55,42 | 1,93 | 1,58 | 68,8% | 87,8% | 0,6% | 51,5–60,5 | 40,8/31,8 | 43,6% | 10,2 | +4,8 |
| 05/06 | 55 | 54,75 | 1,48 | 1,16 | 86,0% | 96,9% | 0,0% | 52,3–59,3 | 69,7/13,5 | 100% | 4,9 | +4,5 |
| 06/07 | 55* | 43,66 | 1,81 | 0,50 | 0,0% | 0,0% | 100% | 39,5–47,3 | 99,0/0,0 | 100% | 0,0 | +1,9 |
| 07/08† | 52 | 53,66 | 1,16 | — | 67,3% | 85,3% | 0,0% | 51,3–55,8 | 15,1/9,0 | 4,5% | 9,2 | +4,4 |

Wartości 02/03–04/05 odtwarzają tabelę P. Dla 05/06 nowe zrzucenie różni się nieznacznie od wcześniejszego eksportu: P podawała T śr 54,8/std 1,52/pasmo 1,21; tutaj 54,75/1,48/1,16. Wnioski tej nocy się nie zmieniają: najlepszy udział w ±2/±3 i brak czasu poza ±5°C z tych czterech nocy.

\* Noc 06/07 poprzedzała zakończoną aktualizację centrali do 3.58.43 o 10:34 dnia 07.12. Od 22:00 do 06:00 powietrze było na 99%, k=180° serwa, a temperatura zasilania spadła z 46,3 do 40,3°C; płaszcz wodny trocin spadł z 66 do 59°C. To pełny ślad słabnięcia palenia z długim nasyceniem, ale wystąpił **przed** wdrożeniem nowej reguły ostrzegawczej.

† Niepełna noc: tylko 22:00–00:37 (156 próbek), więc nie porównywać jej jak pełnych ośmiu godzin ani wyciągać wniosków z braku pasma.

## Zdarzenia

- **Możliwe wygasanie 07.12 21:38:** przy 21:07 powietrze przekroczyło próg (91%; poprzednia minuta 89%). Do 21:38 pozostawało wysokie; rekord ostrzeżenia ma `zd_u=100%`, kocioł 45,8°C przy zadanej 52°C, `zd_v=−4,9°C/h`. To odpowiada warunkowi utrzymanemu ponad 30 min i zgadza się z Telegramem. Płaszcz wodny trocin spadł z 70,5°C o 21:07 do 67,3°C o 21:38. O 21:52 powietrze spadło do 87%, a o 21:55 trend stał się dodatni (+1,2°C/h); epizod się odwrócił. To uzasadnia wczesne ostrzeżenie, nie dowodzi całkowitego wygaśnięcia.
- **Możliwe dokładanie 05.12 ok. 16:32:** kandydat, nie pewnik — ADC MQ wzrósł z ok. 399 do 634, temperatura zasilania wzrosła o ok. 10°C w 30 min, a płaszcz trocin o ok. 1°C. ADC MQ nie jest temperaturą spalin.
- **Przestrzał w okresie celu 55°C:** maksimum 67,8°C wystąpiło 04.12 12:04; w okresie regresyjnie potwierdzonego celu 55°C temperatura była >60°C przez 9,5% próbek. W okresie celu 52°C (07.12 18:00–08.12 00:37) nie było próbek >57°C; 7,3% było poniżej 47°C, głównie podczas epizodu o 21:45.

## Wniosek

Eksport potwierdza, że alert z 21:38 był zgodny z 30-minutowym progiem: po przekroczeniu 90% o 21:07 powietrze utrzymywało się wysoko, temperatura była poniżej zadanej i trend ujemny. To ostrzeżenie wyprzedzające — warunki odwróciły się po kilku minutach. **Rekomendacja: pozostawić próg ostrzeżenia 90%/30 min bez zmian; z tego pojedynczego, odwróconego epizodu nie zmieniać nastaw PI.**

## Ograniczenie replayu

Wskazane `sym_replay.py` i `sym_final.py` wymagają `okna5d.json` z parametrami modelu; plik został wyłączony zgodnie z poleceniem, a modele fizyczne są zakazane do rankingu. Dlatego Q porównuje pomiar z nocami w P i nie przedstawia rankingu symulowanych nastaw. Surowy eksport pozostał w `/tmp` i nie został dodany do repozytorium.

---
# R. Nastawy PI względem przebiegów temperatury i powietrza

**Tak — da się odczytać nastawy z tego eksportu pośrednio i zestawić je z wykresem.** Eksport nie zapisuje `piKp`, `piTi`, `wyprzedzenieServo` ani osobnego pola zadanej; są tylko wyjście `zd_u`, `zd_pred` i mierzone temperatury. Dlatego nastawy wyznaczyłem regresją z kolejnych próbek, a przebieg oceniam na podstawie temperatury zasilania `a[2]/10`, powietrza oraz ruchów serw. To identyfikacja z zachowania regulatora, nie odczyt bezpośredniego dziennika nastaw.

| noc / oszacowane nastawy (Kp/Ti/wyprz) | Co pokazuje wykres T względem celu 55°C | Powietrze i reakcja regulatora | Ocena |
|---|---|---|---|
| 02/03 — 80/20/10 | T śr 56,23°C; std 1,91°C; pasmo 1,49°C; ±2°C przez 69,9%; zakres 52,8–63,0°C | u śr 15,3%, std 13,5%; 8,6 ruchu serw/h | Punkt odniesienia. Większa zmienność pasma niż w następnej nocy. |
| 03/04 — 80/50/10 | T śr 56,10°C; std 1,83°C; pasmo 0,86°C; ±2°C przez 70,8%; zakres 52,8–61,8°C | u śr 25,1%, std 18,5%; 7,8 ruchu/h | Najmniejsze wolne wahania z tych trzech nocy na Kp≈80. Ti≈50 wyciszyło wolne pasmo względem 02/03; czas w ±2°C poprawił się tylko nieznacznie. |
| 04/05 — 147/50/10 | T śr 55,42°C; std 1,93°C; pasmo 1,58°C; ±2°C przez 68,8%; zakres 51,5–60,5°C | u śr 40,8%, std 31,8%; 10,2 ruchu/h | Podwyższone Kp wiązało się z większym wachlowaniem powietrzem i ruchem serw. Nie poprawiło udziału w ±2°C; ta noc miała jednak inne warunki spalania, więc nie jest to czysty test przyczynowy. |
| 05/06 — 76/29/0 | T śr 54,75°C; std 1,48°C; pasmo 1,16°C; ±2°C przez 86,0%; zakres 52,3–59,3°C | u śr 69,7%, std 13,5%; klapa k>0 przez 100%; 4,9 ruchu/h | Najlepszy pomiar nocny z tabeli P: najwyższy czas w ±2/±3°C oraz najmniej ruchów. Regresja potwierdza około 80/30/0. To zgodność wyniku z nastawą, ale nie dowód, że same nastawy spowodowały całą poprawę — siła palenia i obciążenie też się różniły. |
| 06/07 — wyjście nasycone | T śr 43,66°C; cały czas ponad 5°C poniżej celu 55°C; 39,5–47,3°C | u=99,0% ze std 0; k≈180°, bez ruchów serw; płaszcz trocin 66→59°C w przedziale 22:00–06:00 | To nie wygląda na problem do skorygowania przez zmianę Ti/Kp: regulator żądał maksymalnego powietrza, ale temperatura dalej opadała. Zbiega się to z wyczerpywaniem paliwa. Nastawy w stanie nasycenia są nieidentyfikowalne z tych danych. |
| 07/08 — 75/28/0, tylko 22:00–00:37; cel 52°C | T śr 53,66°C; std 1,16°C; ±2°C przez 67,3%; ±3°C przez 85,3%; zakres 51,3–55,8°C | u śr 15,1%, std 9,0%; 9,2 ruchu/h | Krótki odcinek po wcześniejszym spadku temperatury. Po dołku 45,3°C o 21:45 temperatura odbiła; około 22:00 osiągnęła 55,3°C. Nie porównywać z pełną nocą. |

**Jak czytać wykres 07.12:** w godzinach 00–07 temperatura była daleko poniżej celu, a `zd_u` tkwiło przy 99% bez ruchu serw — regulator był nasycony i nie mógł już zwiększyć żądania. Później temperatura odbiła, wzrosła ponad cel około południa, a po południu regulator ograniczał powietrze. Wieczorem, przy celu około 52°C, od 21:07 znów wzrosło żądanie powietrza; w chwili ostrzeżenia 21:38 temperatura zasilania wynosiła 45,8°C, `zd_u=100%`, `zd_v=−4,9°C/h`, a płaszcz paleniska 67,3°C. O 21:52 `zd_u` spadło poniżej 90%, a o 21:55 trend stał się dodatni. Czyli w tym epizodzie sygnał PI i spadek temperatury zgadzały się z ostrzeżeniem o możliwym słabnięciu ognia; samo zwiększenie Kp/Ti nie jest uzasadnione.

**Wniosek nastawowy:** wykresy wspierają dwa ograniczone wnioski: (1) 80/50/10 miało spokojniejsze wolne pasmo niż 80/20/10; (2) potwierdzona regresją nastawa około 80/30/0 dała najlepsze wyniki nocy 05/06. Noc 06/07 pokazuje natomiast, że przy braku mocy ognia nawet 99% powietrza nie utrzyma temperatury — to nie jest argument za podkręcaniem PI. **Rekomendacja pozostaje: nie zmieniać obecnie PI; zachować alert wygasania i oceniać kolejną pełną noc na porównywalnym paliwie oraz obciążeniu.**
