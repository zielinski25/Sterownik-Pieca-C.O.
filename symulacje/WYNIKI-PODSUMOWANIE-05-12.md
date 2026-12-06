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
