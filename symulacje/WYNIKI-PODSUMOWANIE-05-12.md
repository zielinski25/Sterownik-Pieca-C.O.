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
