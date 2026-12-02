# Klapa i syberek — geometria, ile powietrza dają naprawdę, i plan napraw (02.12.2026)

Zapis rozmowy z 01–02.12 po analizie dwóch eksportów Firebase (01.12 13:50–20:38) i opisu mechaniki od użytkownika.
Uzupełnia `2026-12-01-popoludnie-klapa-syberek.md` (+ PNG).

## 1. Co wiemy o mechanice (od użytkownika)

### Klapa (powietrze do paleniska)
- Prostokątna, **wielkości telefonu: ~16 cm szeroka × ~7 cm wysoka**, **dwa zawiasy u góry**, wisi w dół i zasłania otwór.
- Podciągana **sznurkiem/drutem nawijanym na szpulę** na serwie.
- Zapamiętane: **obrót serwa o 180° podnosił klapę o ~100°** (pełne otwarcie).
- Aktualna nastawa `katMaxKlapy = 36°` → serwo kręci się tylko o 36/180 skoku.

### Syberek (przysłona w rurze spalinowej)
- **Pół-tarcza na pionowej osi** przez środek rury wylotowej (pół-motylek). Tarcza zasłania tylko jedną połowę przekroju,
  druga połowa jest **zawsze wolna**.
- Serwo 0–90°; w aplikacji 100 % = 90° = tarcza wzdłuż rury (wolny przelot); `katMinSyberka = 45` = „0 %” regulatora.
- (Do potwierdzenia: 90° = tarcza wzdłuż rury — z danych 01.12 tak wynika, bo „otwórz” kręciło syberkiem w górę do 90.)

## 2. Rachunek — ile przepuszczają przy danym kącie

### Klapa
Otwór ≈ 16 × 7 = **112 cm²**. Przy uchyleniu o kąt α powietrze wchodzi dołem (16 × 7·sin α) i dwoma bokami
(trójkąty ½·7²·sin α każdy). Dla tak niskiej klapy boki znaczą dużo.

| katMaxKlapy (serwo) | klapa (α ≈ 100°·serwo/180°) | szczelina | powietrza wzgl. pełnego otworu |
|---|---|---|---|
| **36° (stan 01.12)** | ~20° | ~55 cm² | **~50 %** |
| 54° | ~30° | ~80 cm² | ~72 % |
| **72° (propozycja)** | ~40° | ~103 cm² | **~92 %** |
| 81° | ~45° | 112 cm² | 100 % — szczelina = otwór |
| > 81° | — | — | nic więcej, otwór jest wąskim gardłem |

Krok klapy `skokKlapy = 33 %`: przy katMaxKlapy 36 → 12° serwa ≈ **7° klapy** (niezauważalne);
przy 72 → 24° serwa ≈ **13° klapy** (realna zmiana w 2 krokach).

Bezwzględnie (bardzo zgrubnie, ciąg 10–20 Pa): 55 cm² → ~50–70 m³/h, 112 cm² → ~100–130 m³/h.
Nieszczelności, ruszt i popielnik potrafią zmienić te liczby dwukrotnie — decyzje opierać na tabeli względnej.

### Syberek
Zasłonięty przekrój = ½ · sin(kąt tarczy od położenia „wzdłuż”).

| serwo | tarcza | zasłonięte | wolny przelot |
|---|---|---|---|
| 90° (100 %) | wzdłuż rury | 0 % | 100 % |
| 70° | 20° | 17 % | 83 % |
| **45° (katMinSyberka = 0 %)** | 45° | **35 %** | 65 % |
| 0° (regulator tam nie schodzi) | w poprzek | 50 % | 50 % |

Syberek to tylko jeden z oporów w torze ciągu (popielnik, ruszt, warstwa paliwa, syberek) — przytkanie przekroju o 35 %
zmniejsza ciąg realnie o kilkanaście procent. W zakresie regulatora (45–90°) syberek zmienia ciąg o ~10–15 % od końca
do końca; `skokSyberka = 10` (8° serwa/ruch) to zmiana **poniżej progu zauważalności**.

## 3. Co to tłumaczy z 01.12 (eksporty Firebase)

- 14:06–16:02: **8 ruchów syberkiem** (54 → 90°), klapa cały czas **0°** — czerwona nie zareagowała na żaden.
- 16:17 i 16:32: klapa 0 → 22 → **36° (max)**; od 16:32 **wszystko na 100 %** i piec przez 4 h nie dociągnął do 50 °C,
  bez dokładania. Przy katMaxKlapy 36 „100 %” to ~połowa powietrza.
- 18:25 ▼ klapa 36 → 25°, 18:50 ▲ 25 → 36°: różnica 7° klapy — **bez widocznego efektu**.
- Skok 50 → 53,8 °C o 18:12 (5 min) przy stałym powietrzu i regularnej pompie (co 21 min po 2 min) → osunięcie żaru.
- Każdy bieg pompy daje na czujniku garb +1…2 °C na ~3 min — artefakt czujnika, regulator koryguje go poprawką D (OK).
- Prognoza: przy W 30 pudła 4–5 °C; przy **W 20** trzyma się czerwonej na 1–1,5 °C (na stromej rampie 18:12–18:25
  przesadziła o 2,3 °C — jednorazowo).

**Wniosek:** regulator przez 1,5 h kręcił słabym pokrętłem (syberek), a mocnego (klapa) miał tylko pół zakresu.
„Huśtawka 49↔55 bez reakcji” i „duża bezwładność” to objaw ograniczeń mechanicznych + gasnącego paliwa,
nie nastaw W/odstęp/histereza.

| | klapa (powietrze) | syberek (komin) |
|---|---|---|
| co robi | wpuszcza powietrze do paleniska | lekko dławi ciąg |
| zakres 01.12 | 0–36° serwa = 0–~50 % powietrza | 45–90° = 65–100 % przelotu |
| wpływ na piec | **silny** (gdy zakres pełny) | **słaby** |
| kolejność przy „otwórz” (3.58.33) | **druga** (po syberku) | **pierwsza** |

## 4. Plan napraw — jedna zmiana naraz

1. **Przy rozpalaniu: `katMaxKlapy` 36 → 72.** Telegram `/nastawy` → strona 2 → katMaxKlapy +3 (×12), patrząc na klapę
   i sznurek. **Stop wcześniej, jeśli sznurek zaczyna się napinać** — nawet gdy wyjdzie mniej niż 72.
   Sprawdzian: po ▲ czerwona ma ruszyć w górę w ciągu 10–15 min.
2. **Po jednym cyklu z p. 1: `skokSyberka` 10 → 45** — syberek przeleci zakres w 1 ruchu, regulator traci na nim
   15 min zamiast 1,5 h, zanim sięgnie po klapę.
   (Alternatywa w firmware 3.58.34: przy otwieraniu najpierw klapa, potem syberek — tylko na wyraźne „tak”.)
3. **W 20, odstęp 15, histereza 1, odchył 3, mnożnik 2 — bez zmian** do czasu zobaczenia cyklu z działającą klapą.
4. Pomysł na 3.58.34 (do decyzji): alarm Telegram „serwa na 100 % + Ogrz. < zadana − 5 °C przez 30 min → dołóż do pieca”.
   01.12 poszedłby ok. 17:02.

## 5. Otwarte pytania do użytkownika
- Czy syberek 100 % (serwo 90°) = tarcza wzdłuż rury? (potwierdzić)
- Czujnik dymu zgłaszał się jako wyłączony 16:43–~17:30 i od 19:36 — przełączany ręcznie, czy sam gaśnie?

## 6. Stan aplikacji / centrali
- Centrala **3.58.33** (bez zmian). Android **0.31.123** (commit `3416442`): celownik pisze „wszystko już otwarte (100 %)”,
  gdy klapa i syberek stoją na granicy zakresu; „Różnica A − B” działa dla serii regulatora; pamięć telefonu trzyma pola
  regulatora po restarcie; jednostki wszędzie °C.
  Build: `cd C:\SterownikCO-git\android; git pull; .\gradlew assembleDebug; copy .\app\build\outputs\apk\debug\app-debug.apk "$env:USERPROFILE\Desktop\SterownikCO-0.31.123-debug.apk"`

## 7. Noc 01/02.12 — pierwszy cykl z klapą 72 (eksport „02”, dane od 01:00; 20:40–00:59 brak w eksportach)

Syberek całą noc 90° (nietknięty — przy domykaniu regulator rusza najpierw klapą). Wszystkie ruchy klapą:

| Czas | Ruch | Klapa ° | Ogrz w tej chwili | Prognoza | Komentarz |
|---|---|---|---|---|---|
| 01:06 | ▲ ×2 (mnożnik) | 0 → 46 | 52,8 ↓ | 49,5 | e = −5,5 > odchył 3 → podwójny krok |
| 01:21 | ▲ | 46 → 72 | 52,8 | 49,7 | pełne otwarcie |
| 01:21–02:12 | — | 72 | 50–52,8 płasko | | reakcja na otwarcie przyszła dopiero po ~50 min |
| 02:13–02:20 | — | 72 | **52,5 → 57,0 w 6 min** | | wybuch żaru; szczyt 57,5 (02:21–02:24) |
| 02:20 | ▼ | 72 → 49 | 57,0 ↑ | 56,6 | słusznie |
| 02:35 | **▼ ×2 (mnożnik)** | 49 → **3** | **54,0 ↓ (−0,5 °C/min)** | **59,7** | **pod prąd**: czujnik już 15 min spada, a prognoza dalej rośnie |
| 02:51 | ▲ ×2 | 3 → 49 | 52,5 | 50,7 | naprawa po 02:35 |
| 03:06 | ▲ | 49 → 72 | 52,8 | 51,6 | pełne otwarcie — i koniec ruchów |
| 03:06–04:20 | — | 72 | 52,8 → **43,3** | | paliwo się kończy; 04:20–05:09 powrót do 47,8 |

Błąd prognozy na szczycie: o 02:20 zapowiedź na 02:40 = 56,6, było 52,8 (+3,8); o 02:35 zapowiedź na 02:55 = 59,7, było 52,3 (**+7,4**).

**Przyczyna ruchu pod prąd 02:35:** trend `v` liczony regresją z 31 min Tf (EMA 0,2). Po ostrym szczycie Tf i regresja
„pamiętają” wzrost jeszcze ~15 min — o 02:35 regulator widział +12 °C/h, gdy czujnik spadał −30 °C/h. Opóźnienie
estymatora trendu ≈ horyzont W, więc prognoza = „to, co działo się 15 min temu, przedłużone o 20 min do przodu”.

**Asymetria pieca:** domknięcie gasi płomień w ~10 min; otwarcie podnosi temperaturę dopiero po ~50 min
(żar musi się odbudować). Regulator ma kroki symetryczne.

**Dobra wiadomość:** klapa 72 działa — każdy ruch ma widoczny skutek (01.12 przy 36°: żaden).

### Decyzja (jedna zmiana): `mnoznik` 2 → 1
Oba szkodliwe ruchy nocy były podwójne (01:06 i 02:35). Z mnożnikiem 1 domknięcie 02:35 byłoby 49 → 25°
(zostaje ~35 % powietrza zamiast 0), dołek płytszy, odbicie mniejsze. Nie dotyka prognozy ani W.

### Do firmware 3.58.34 (propozycja, do decyzji użytkownika)
1. Trend z krótszego okna (10 min Tkor zamiast 31 min Tf) albo hamulec: **nie domykać, gdy surowy Ogrz spada
   ≥ 3 min z rzędu** (i symetrycznie nie otwierać, gdy rośnie).
2. Przy domykaniu krok mniejszy niż przy otwieraniu (asymetria pieca).
3. Alarm „serwa 100 % + Ogrz < zadana − 5 °C przez 30 min → dołóż” (z 01.12).
