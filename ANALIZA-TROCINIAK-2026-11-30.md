# Analiza pracy trociniaka — 30.11.2026 (eksport RTDB `…-30-export (1).json`, 01:00–18:19)

Źródło: 1032 próbek minutowych `/piec/telemetry/1m/v1/2026/11/30`. Czas lokalny (UTC+1).
Kanały (wg `MAPA_CZUJNIKOW.md`, opis od użytkownika): **ogrz = pion nad piecem C.O. = woda z kotła**; **trociny =
pion nad przystawką = woda w płaszczu wodnym wokół paleniska trocin** (płaszcz chłodzi ścianki, jego woda ma iść do
obiegu). **Płomień trociniaka idzie korytarzem do pieca C.O. i to piec (kopciuch) jest głównym wymiennikiem** —
więc moc trociniaka widać przede wszystkim na `ogrz`, a `trociny` to stan paleniska. Bity `state`: 0 pompa,
2 czujnik dymu aktywny, 3 mieszadło.

## Oś czasu

| godz. | co się działo |
|---|---|
| 01:00–07:45 | piec wygasa: ogrz 23,5 → 12,5 °C, powrót 18,8 → 12,0, trociny 9,8 → 7,8 (zimne), pompa 0 %. Zewn −2,3…−3,7 °C. Bojler 55 → 48,8 (−0,9 °C/h). |
| 07:45–12:45 | **piec C.O. (węgiel/drewno)**: ogrz do **92,8 °C** (11:01), powrót do 85, pompa 95 % czasu (AUTO, piec > 55). Bojler 48,8 → 74,5. Pokój 9,8 → 11,3. |
| 12:44 | ogrz spada pod 55 → AUTO wyłącza pompę. Od tej chwili do 17:04 pompa **nie włącza się ani razu**. |
| 13:58–14:05 | **rozpalenie trociniaka**: trociny 13,5 → 30,5 °C w 6 min. Piec w tym momencie już tylko 39,8 °C, powrót 29,5. |
| 14:06 / 14:40 | syberka 0 → 90, klapa 0 → 176 (serwa). Po otwarciu klapy trociny ruszają w górę (34 → 61 °C do 16:22). |
| 14:00–14:30 | sam trociniak podnosi piec 39,8 → 48,8 °C **przy wyłączonej pompie** (powrót stoi na 28). |
| 14:30–18:19 | plateau: ogrz 47–54 °C, powrót 28–34 (bez pompy), trociny rosną dalej do **65 °C**. Dym ADC 267 → 400–485 (coraz więcej). |
| 16:27–16:30 | restart centrali (licznik `mono` od zera). Mieszadło ciągle 16:37–16:52 = `mieszadloCzasOff` ustawione na 1 (16:36:56), przywrócone 15 o 16:53:03. Potem co ~15 min po 1 min — planowo. |
| 17:02:52 | przełączenie na TROCINIAK (1/20). Pompa 17:04–17:08 = 5 min ciągiem — więcej niż Czas ON=1, więc przynajmniej część ręcznie. Efekt: ogrz 51 → 43,8, powrót 34,5 → 41,8, po 20 min piec z powrotem 50. |
| 17:35–17:38 | drugi restart (wgranie 3.58.28). 17:39 pompa 1 min = ON-first Trociniaka przy piecu 53,5 °C (< 55, czyli stary próg by to zablokował → **3.58.28 działa**). 17:52:27 przełączenie na KOPCIUCH 56/54 → pompa automatycznie już się nie włączy (piec 48–53). Impulsy 17:53–54 i 18:14–15 nie wynikają z logiki Kopciucha — ręczne `pompa_wl`/`pompa_auto` z aplikacji (o 17:53 razem z mieszadłem, o 18:15 ruch klapy 176→180). |

## Rozkłady temperatur w fazach

| faza | ogrz min…max (śr.) | powrót min…max (śr.) | trociny | pompa | dym ADC śr. |
|---|---|---|---|---|---|
| noc 01:00–07:45 | 12,5…23,5 (16,6) | 12,0…18,8 (14,4) | 7,8…9,8 | 0 % | 185 |
| piec C.O. 07:45–12:45 | 23,5…93,8 (73,6) | 12,8…85,3 (66,2) | 7,8…12,0 | 95 % | 206 |
| **sam trociniak 14:00–18:19** | **39,8…54,0 (48,7)** | **28,0…42,5 (33,3)** | 20,5…65,0 | 4 % | 320 |
| trociniak po 17:40 (3.58.28; Trociniak → od 17:52 Kopciuch 56/54) | 48,5…53,3 (50,4) | 34,5…42,5 (39,1) | 62,8…65,0 | 10 % (w tym ręczne) | 412 |

Tempo nagrzewania płaszcza trocin: +15 °C/h (14–15), **+21 °C/h (15–16)**, +5,5 °C/h (16–17), +2,5 °C/h (17–18),
+1,6 °C/h (18–18:19) → płaszcz wysyca się ok. 62–65 °C przy obecnym ciągu.

Skutek pojedynczego impulsu pompy (1 min) po 17:40: powrót +4…+7,5 °C na 2–3 min, ogrz praktycznie bez zmian
(+1…+2 °C, bo w rurze stała gorętsza woda). Impuls 5-minutowy (17:04) zbił ogrz o 7 °C.

Pokój: 9,8 °C rano → 11,3 °C po paleniu w piecu (12:00) → **11,1–11,2 °C przez cały trociniak** (ani w górę, ani w dół).
Bojler: szczyt 74,5 °C (11:40) → 46,5 °C (18:18), spada 3,5–4 °C/h — trociniak go nie dogrzewa.

### Płaszcz przystawki nie reaguje na pompę

| start pompy | trociny (min −1 … +3) | ogrz (min −1 … +3) |
|---|---|---|
| 17:04 (5 min) | 61,8 61,8 61,8 61,8 61,8 | 50,5 51,0 50,3 47,3 45,0 |
| 17:39 (1 min) | 62,3 62,5 62,8 62,8 62,8 | 53,0 53,5 53,3 52,8 52,8 |
| 17:53 (1 min) | 64,0 64,0 64,3 64,0 64,0 | 48,5 49,0 49,5 49,8 49,5 |
| 18:14 (1 min) | 64,8 64,8 65,0 65,0 64,8 | 50,5 51,5 52,3 52,5 52,5 |

Kocioł po każdym starcie pompy spada o 1–7 °C (zimny powrót wchodzi), **płaszcz przystawki ani drgnie** — nawet po
5 minutach pracy. Czyli woda z płaszcza **nie jest wymieniana przez pompę** (obieg płaszcza odcięty zaworem /
tylko grawitacja / czujnik na ślepym odcinku pionu). Płaszcz grzeje się od paleniska i wysyca na 62–65 °C.
Do sprawdzenia na miejscu: czy zawór na pionie przystawki jest otwarty — zamknięty płaszcz przy mocniejszym paleniu
może dojść do wrzenia.

## Wnioski

1. **Płomień trociniaka sam z siebie trzyma kocioł C.O. na 48–53 °C** przez 4 godziny i jeszcze lekko rośnie (płaszcz 65 °C).
   To realne, stabilne źródło ok. 1–1,5 kW (szacunek z nagrzania 39,8 → 48,8 °C w 30 min przy stojącej wodzie),
   ale **bez pompy to ciepło zostaje w piecu**: powrót 28–34 °C = grzejniki zimne, pokój stoi w miejscu.
2. **Dotychczasowe 55 °C było nie do przeskoczenia** — trociniak nigdy nie dociągnął pieca do 55, więc AUTO/stary
   Trociniak nie włączał pompy (12:44 → 17:04 zero pracy). Próg 40 °C z 3.58.28 rozwiązuje to: dziś piec był
   ≥ 40 °C od 14:03 bez przerwy.
3. **Cykl 1 min ON / 20 min OFF to za mało** przy takiej mocy: 5 % czasu pracy pompy przenosi do instalacji ułamek
   tego, co daje trociniak, a piec i tak nie spada (ogrz po impulsie wraca w 2 min). Propozycja: **2 min ON / 8 min
   OFF** (20 %) albo 3/10 — piec powinien ustabilizować się ok. 42–46 °C zamiast 50, a powrót podnieść do 36–40.
   Jeśli po zmianie piec spadnie pod 40 i pompa zacznie się blokować — wydłużyć OFF.
4. Alternatywa bez zgadywania: **KOPCIUCH z Temp START 50 / STOP 47** — przy trociniaku piec sam oscyluje 47–53,
   więc pompa włączałaby się „z ciepła”, a nie z zegara. Wadą jest ryzyko krótkich cykli (ochrona 60 s w firmware
   i tak je ogranicza).
5. **Dym rośnie z temperaturą płaszcza** (267 → 480 ADC, próg alarmu dymu w ustawieniach — sprawdzić, dzisiaj
   nie przekroczony). Trociny się tlą; więcej powietrza (klapa 176 od 14:40) dało skok z 34 do 61 °C w 1h40.
6. **Bojler** nie korzysta z trociniaka (spada 4 °C/h, 46,5 °C o 18:18) — wieczorem zabraknie ciepłej wody, jeśli
   piec C.O. nie zostanie dołożony. Woda z pompy (powrót 40) go nie podniesie.
7. **Mieszadło po 16:30** pracuje planowo co ~15 min po 1 min — warunek trociny > 35 °C spełniony (61–65 °C).
   Ciągłe 16 min 16:37–16:52 = chwilowo `mieszadloCzasOff=1` (dziennik nastaw).
8. Restart 17:38 = wgranie 3.58.28 (ON-first pompy o 17:39 przy 53,5 °C potwierdza nowy próg). Restart 16:30 bez
   zmiany nastaw w dzienniku — do sprawdzenia w `/logi` (reset reason).
9. **Stan na koniec eksportu (18:19): tryb KOPCIUCH, START 56 / STOP 54** — przy trociniaku (piec 48–53) pompa nie
   włączy się nigdy. Trociniak był aktywny tylko 17:02–17:52 (1 min ON / 20 OFF) i w tym czasie poza ręcznym
   impulsem dał jeden cykl automatyczny (17:39).
10. **Klapa**: `trybSerwa=1` (auto), `tempZadServo=55`, `histerServo=3` (13:51). Piec przez cały trociniak < 55,
   więc regulator trzyma klapę na maks. (176°) — pełne powietrze, stąd trociny 65 °C i dym 480. Jeśli zasyp ma
   wystarczyć na noc, zadana klapy ok. 48–50 °C spowoduje przymykanie klapy przy obecnej mocy (kosztem ciepła).
11. `dymProgTemp=50` — czujnik dymu aktywny tylko przy piecu > 50 °C (bit 2 `state` migał razem z ogrz 49–51);
   `progAlarmDym=900`, dzień max 485 — zapas jest.

## Dziennik nastaw z 30.11 (log_ustawien.txt) nałożony na telemetrię

| czas | zmiana | co to dało |
|---|---|---|
| 10:45:58 | trybSerwa=2 (ręczny) | palenie w piecu C.O. |
| 13:50:55–13:52:21 | trybSerwa=1, tempZadServo 75→55, histerServo 1→3 | przygotowanie pod trociniak |
| 14:05:40 | trybSerwa=2 | rozpalanie (syberka 90 od 14:06) |
| 14:06:49 / 14:10:44 / 14:11:00 | wybor 3 → 1 (16 s) → 3 | próba Trociniaka na starym fw przy piecu 43 °C — zablokowany (próg 55), powrót do AUTO |
| 14:35:39–14:40:14 | trybSerwa 1 → 2 → 1 | klapa 0 → 176 o 14:40, trociny 34 → 61 °C do 16:22 |
| 16:18:12–16:20:01 | tempOn 62, czasOff 20, tempOn 56 | nastawy Kopciucha/Trociniaka (tempOff został 54 z 06.11) |
| 16:36:56 / 16:53:03 | mieszadloCzasOff 1 → 15 | mieszadło ciągiem 16:37–16:52 |
| 17:02:52 | wybor=1 TROCINIAK | pompa 17:04–17:08 (5 min, częściowo ręcznie) |
| 17:38 | restart (3.58.28) | 17:39 ON-first przy 53,5 °C |
| 17:52:27 | wybor=2 KOPCIUCH 56/54 | automatyka pompy martwa przy trociniaku |

## Co ustawić teraz (propozycja)

- Tryb pompy: TROCINIAK, Czas ON **2**, Czas OFF **8**, Temp MIN cyklu **40** (ew. 42, jeśli powrót ma być cieplejszy).
- Jeśli Kopciuch: **START 50 / STOP 47** (dziś 56/54 — nigdy nie zadziała przy trociniaku).
- Obserwować przez 2 h: cel = powrót ≥ 36 °C, piec ≥ 42 °C, pokój zaczyna rosnąć. Jeśli piec < 40 → OFF 12 min.

---

# Noc 30.11 → 1.12 (eksporty `…-30-export (2).json` + `…-01-export.json`, 18:13–06:18, 725 próbek)

**Korekta:** impuls pompy 18:14 to nie było ręczne włączenie — to ON-first po przełączeniu na TROCINIAK ok. 18:13
(po zrzucie dziennika nastaw). Od tej chwili **35 cykli pompy co dokładnie 21,0 min** (1 min ON / 20 min OFF),
**ani jednej blokady zimnej** (kocioł cały czas ≥ 45 °C > 40), **zero restartów** przez 12,5 h (jedna 2-min luka
telemetrii 19:26). 3.58.28 pracuje stabilnie.

## Godzinowo

| godz. | kocioł (ogrz) min/śr/max | powrót śr | płaszcz trocin | bojler | pokój | zewn | klapa | syberka | pompa | dym śr |
|---|---|---|---|---|---|---|---|---|---|---|
| 18 | 45,3/48,7/52,5 | 38,8 | 65,0 | 46,1 | 11,3 | 0,3 | 176–180 | 90 | 13 % | 407 |
| 19 | 46,8/49,6/53,5 | 38,2 | 64,3 | 44,8 | 11,3 | −0,3 | 180 | 90 | 8 % | 379 |
| 20 | 52,5/56,0/59,5 | 41,6 | 69,0 | 44,9 | 11,4 | −0,8 | 180→126 | 90 | 8 % | 386 |
| 21 | 55,0/57,9/62,0 | 44,4 | 74,8 | 47,1 | 11,4 | −1,6 | 126→18→0 | 90→63 | 10 % | 312 |
| 22 | 48,8/52,7/56,5 | 42,9 | 74,7 | 48,0 | 11,6 | −2,9 | 0 | 63→90 | 10 % | 291 |
| 23 | 49,3/52,7/56,0 | 41,4 | 72,8 | 47,3 | 11,6 | −3,1 | 0→54 | 90 | 10 % | 362 |
| 00 | 53,0/58,1/65,0 | 42,9 | 73,4 | 47,2 | 11,8 | −2,8 | 54→0 | 90→36 | 10 % | 328 |
| 01 | 51,8/54,7/60,3 | 43,7 | 76,2 | 48,9 | 11,9 | −3,6 | 0 | 36 | 10 % | 283 |
| 02 | 49,5/50,8/52,0 | 41,2 | 71,5 | 48,1 | 11,9 | −3,7 | 0 | 36→63→90 | 8 % | 285 |
| 03 | 50,5/53,0/55,8 | 41,1 | 69,3 | 47,1 | 11,9 | −3,5 | 54 | 90 | 8 % | 272 |
| 04 | 52,3/55,3/59,0 | 42,4 | 71,3 | 47,1 | 11,9 | −4,0 | 54→0 | 90 | 10 % | 345 |
| 05 | 52,5/54,7/57,0 | 42,8 | 72,7 | 47,6 | 12,0 | −4,7 | 0 | 90 | 10 % | 337 |
| 06 | 52,0/52,5/53,3 | 41,9 | 73,6 | 47,5 | 12,0 | −5,0 | 0 | 90 | 11 % | 285 |

(pompa % = próbki z bitem 0; przy zatrzasku 1 min ON daje 2 próbki, więc 10 % ≈ 5 % rzeczywistego czasu).

## Co z tego wynika

1. **Kocioł przez noc 50–60 °C (max 65 @00:53), powrót 38–49, pokój 11,3 → 12,0 °C przy −5 °C na dworze.**
   Trociniak sam utrzymał dom przez 12 h bez dokładania w piecu — ale dom grzeje się 0,06 °C/h.
2. **Pompa jest wąskim gardłem, nie palenisko.** Każdy 1-min impuls podnosi powrót o 5,5–9 °C (śr. +7,8),
   a kocioł po nim nie spada (śr. +0,3 °C) — ciepła jest nadmiar. Od 20:00 kocioł rósł do 60–65 mimo pompy, więc
   **regulator klapy (zadana 55, hist. 3) zaczął zamykać powietrze**: klapa 180 → 126 (20:21) → 18 (21:03) → 0
   (21:24), syberka 90 → 63 → 36. Czyli trociniak był dławiony, żeby kocioł nie przekroczył 55 — zamiast oddać to
   ciepło do grzejników. Płaszcz trocin doszedł do **77,3 °C (01:29)** przy zamkniętej klapie.
3. **Wniosek nastawczy:** zwiększyć odbiór — **TROCINIAK 2 min ON / 8 min OFF** (albo 3/10). Kocioł osiądzie na
   ~48–52, klapa zostanie otwarta, moc pójdzie do domu. Jeśli zasyp ma starczyć dłużej niż 12 h, zostawić 1/20 i
   zaakceptować, że dom stoi na 12 °C.
4. Klapa zmienia pozycję tylko na granicy cyklu pompy (co 21 min, `servo()` przy przejściu ON→OFF) — przy cyklu
   2/8 regulacja będzie co 10 min, szybsza.
5. **Płaszcz trocin 65–77 °C nie reaguje na pompę** (jak po południu) — obieg płaszcza nie jest pompowany.
   Przy zamkniętej klapie nadal rósł (74 → 77). Zapas do wrzenia ~20 K; przy większym zasypie/cięgu warto
   sprawdzić zawór na pionie przystawki.
6. Mieszadło: 48 załączeń, co 15 min po 1 min — zgodnie z nastawą 1/15 (trociny > 35 °C cały czas).
7. Bojler: 44,3 → 49,0 (01:14) → 47,5 — rośnie tylko gdy kocioł > 55; przy 2/8 kocioł będzie niżej, więc CWU
   z trociniaka nie będzie. Jeśli CWU ważne — Kopciuch 55/50 zamiast 2/8 (pompa chodzi tylko gdy kocioł > 55,
   bojler dostaje gorętszą wodę, a dom mniej).
8. Dym 250–475 ADC, czujnik aktywny 95 % czasu (kocioł > 50), alarm 900 nieprzekroczony.

---

# Kroki serw vs temperatura kotła (noc 30.11 → 1.12, tryb AUTO serw)

Nastawy (dziennik): `tempZadServo=55`, `histerServo=3`, `skokKlapy=30 %` (= 54° z 180), `skokSyberka=30 %` (= 27° z 90),
`odchylTemp=5`, `mnoznik=2`. Algorytm `servo()` (firmware): decyzja **tylko na przejściu ON→OFF pompy** (w Trociniaku
1/20 = co 21 min), z temperatury kotła uśrednionej w fazie ON. Zamykaj gdy > 58, otwieraj gdy < 52, między 52–58 nic.
Jeden krok na wywołanie; przy |T−55| > 5 krok ×2 (klapa 108°, syberka 54°). Kolejność: zamykanie = najpierw klapa
do 0, potem syberka; otwieranie = najpierw syberka do 90, potem klapa.

## Każda decyzja z nocy (algorytm odtworzony 1:1 z telemetrii)

| czas | kocioł @ON | decyzja | serwa przed → po | kocioł +20 min | +40 min |
|---|---|---|---|---|---|
| 18:14 | 51,5 | otwieraj | k176 → **k180** | 48,5 | 46,3 |
| 18:35–19:38 | 47–51 | otwieraj (×2) | k180 – już max, brak ruchu | | |
| 19:59 | 53,5 | pasmo | – | 57,3 | 54,5 |
| 20:20 | 58,5 | zamykaj | k180 → **k126** | 55,3 | 59,8 |
| 20:41 | 56,5 | pasmo | – | 60,3 | 57,8 |
| 21:02 | 61,3 | zamykaj ×2 | k126 → **k18** | 58,0 | 57,3 |
| 21:23 | 59,0 | zamykaj | k18 → **k0** | 57,5 | 55,5 |
| 21:44 | 58,3 | zamykaj | s90 → **s63** | 55,8 | 53,5 |
| 22:05, 22:26 | 56,3 / 53,8 | pasmo | – | | |
| 22:47 | 50,0 | otwieraj | s63 → **s90** | 51,3 | 55,5 |
| 23:08 | 51,8 | otwieraj | k0 → **k54** | 55,8 | 51,8 |
| 23:29–00:11 | 53–56 | pasmo | – | | |
| 00:32 | 59,8 | zamykaj | k54 → **k0** | **64,8** | 56,3 |
| 00:53 | 65,0 | zamykaj ×2 | s90 → **s36** | 56,5 | 53,5 |
| 01:14–01:56 | 57 → 52 | pasmo | – | | |
| 02:17 | 51,5 | otwieraj | s36 → **s63** | 50,5 | 50,8 |
| 02:38 | 51,0 | otwieraj | s63 → **s90** | 51,0 | 53,0 |
| 02:59 | 51,5 | otwieraj | k0 → **k54** | 53,3 | 53,8 |
| 03:20–04:23 | 54–55,5 | pasmo | – | | |
| 04:44 | 58,5 | zamykaj | k54 → **k0** | 56,3 | 55,3 |
| 05:05–06:08 | 57 → 53 | pasmo | – | | |

Wszystkie ruchy serw zgadzają się z algorytmem – regulator działa dokładnie tak, jak ustawiony. Problem jest w nastawach,
nie w kodzie.

## Co robi kocioł przy danej pozycji serw (nachylenie K/h)

| pozycja | okres | czas | kocioł | nachylenie | płaszcz trocin |
|---|---|---|---|---|---|
| k180 s90 | 18:15–20:20 | 125 min | 52 → 58,5 | **+3,0** | 65 → 68 |
| k126 s90 | 20:21–21:02 | 41 | 59 → 61 | +2,9 | 68 → 72 |
| k18 s90 | 21:03–21:23 | 20 | 62 → 59 | −8,4 | 72 → 74,5 |
| k0 s90 | 21:24–21:44 | 20 | 59,5 → 58 | −3,6 | 75 → 76 |
| k0 **s63** | 21:45–22:47 | 62 | 58,5 → 50 | **−8,2** | 76 → 73 |
| k0 s90 | 22:48–23:08 | 20 | 50 → 52 | +5,4 | |
| **k54 s90** | 23:09–00:32 | 83 | 52 → 60 | **+5,6** | 71 → 72,5 |
| k0 s90 | 00:33–00:53 | 20 | 60 → **65** | +15 (bezwładność) | 72,5 → 74 |
| k0 **s36** | 00:54–02:17 | 83 | 65 → 51,5 | **−9,6** | 74,5 → 72,5 |
| k0 s63 / s90 | 02:18–02:59 | 40 | 51,5 → 51,5 | ~0 | |
| **k54 s90** | 03:00–04:44 | 104 | 52 → 58,5 | **+3,9** | 70 → 72 |
| k0 s90 | 04:45–06:18 | 93 | 59 → 52,5 | **−4,1** | 72 → 73,5 |

## Wnioski

1. **Krok klapy 54° jest za duży.** Przy k54 kocioł rośnie +4…+5,6 K/h, przy k0 spada −4 K/h → punkt równowagi dla
   55 °C leży gdzieś przy **k≈20–25°**, a regulator potrafi tylko skakać 0 ↔ 54. Skutek: cykl graniczny 50 ↔ 60 °C
   (raz 65) o okresie ~3 h, zamiast stabilnych 55.
2. **Bezwładność ~20 min (kocioł) i ~60 min (płaszcz).** Po zamknięciu klapy o 00:32 kocioł rósł jeszcze +5 K do 65.
   Przy decyzji co 21 min i kroku 54° regulator zawsze „przestrzeliwuje”.
3. **Syberka dusi za mocno.** s63 daje −8 K/h, s36 −10 K/h – to szybciej niż klapa w drugą stronę. Po zduszeniu
   do s36 otwieranie z powrotem trwa 3 wywołania = **63 min** (s36→63→90→k54), przez które kocioł siedzi na 50–51.
   Pełne zamknięcie z k180 to z kolei 4 wywołania = 84 min.
4. **×2 (mnożnik) włącza się za często** – odchylenie > 5 K zdarzało się przy każdym przestrzeleniu i tylko
   pogłębiało huśtawkę (k126→18, s90→36).
5. Pasmo 52–58 (hist. 3) jest szerokie, ale przy tak dużych krokach i tak nie da się w nim utrzymać.

## Proponowane nastawy serw (do sprawdzenia przez jedną noc)

| parametr | teraz | propozycja | dlaczego |
|---|---|---|---|
| skokKlapy | 30 % (54°) | **10 % (18°)** | da pozycje 18/36/54 – da się trafić w równowagę ~20–36° |
| skokSyberka | 30 % (27°) | **10 % (9°)** | syberka ma dociskać delikatnie, nie dusić |
| odchylTemp | 5 | **4** | ×2 tylko przy wyraźnym odjeździe |
| mnoznik | 2 | 2 | zostaje (36° klapa / 18° syberka przy > 4 K) |
| histerServo | 3 | **2** | pasmo 53–57 |
| tempZadServo | 55 | 55 | zostaje |
| pompa | 1/20 | **2/8** | `servo()` wołane co 10 min zamiast 21 → dwa razy szybsza reakcja + większy odbiór |

Oczekiwany efekt: kocioł 53–57 zamiast 50–65, klapa oscyluje 18–36° zamiast 0–54, syberka prawie zawsze 90.

Opcja firmware (3.58.29, jeśli nastawy nie wystarczą): wołać `servo()` z własnego timera (np. co 5 min) niezależnie
od fazy pompy – dziś przy Kopciuchu regulator serw w ogóle nie działa, dopóki pompa nie zmieni stanu.

## Korekta 01.12 – „trzymać temperaturę, ale nie kosztem większego oddawania ciepła do mieszkania”

**Wiersz `pompa 1/20 → 2/8` z tabeli wyżej jest wycofany.** Krótszy cykl pompy = więcej ciepła do mieszkania
(impuls pompy podnosi powrót o 5,5–9 K, patrz „Noc 30.11 → 1.12”), a tego nie chcemy. Pompa zostaje **1/20**.

### Co wiadomo o geometrii klap (z firmware i raportów – osobnego pliku z geometrią na Dysku nie znalazłem)

| serwo | co to fizycznie | zakres | rola |
|---|---|---|---|
| **Klapa** (`pozycjaKlapa`) | **klapa dolna – dolot** powietrza pierwotnego pod ruszt | 0–180° | reguluje ilość powietrza do złoża → **moc spalania** |
| **Syberek** (`pozycjaSyberek`) | **przepustnica w kominie** (czopuch) | 0–90° | dławi ciąg całego kotła → ogranicza też powietrze z nieszczelności i stratę kominową |

Źródła: `main_centrala.cpp` (status Telegram: „Klapa dolna (dolot)”, „Syberek (komin)”), `PRZEKAZANIE-NOWY-WATEK.md`
(zakresy), `RAPORT-STEROWANIE-pieca-2026-10-28.html` (kocioł z ciągiem naturalnym, bez dmuchawy; moc zależy
głównie od ilości paliwa w palenisku, serwa tylko „podcinają” to, co już się pali, i robią to z opóźnieniem).
Czego **nie** wiadomo z plików: czy klapa 0° jest szczelna, jaka jest zależność kąt → przekrój (klapa uchylna
daje przekrój ~sin(kąt), więc pierwsze 20–30° robi najwięcej), gdzie dokładnie siedzi syberek. Dane nocne
podpowiadają, że **klapa 0° nie odcina spalania** (przy k0/s90 kocioł spada tylko −3,6…−4 K/h, a dopiero
syberek 63°/36° daje −8…−10 K/h) – czyli przy zamkniętej klapie powietrze dalej wchodzi bokiem i to **syberek
jest faktycznym „hamulcem”**, a klapa reguluje tylko górną połowę mocy.

### Bilans: skąd się bierze stała temperatura

Temperatura kotła jest stała, gdy **moc spalania = odbiór**. Odbiór przy pompie 1/20 jest z góry ustalony
(~stały, zależny tylko od ogrz−powrót). Skoro odbioru nie podnosimy, jedyne co można zrobić, to **sprowadzić moc
spalania do tego odbioru i tam ją trzymać** – czyli palić wolniej i równo, a nie na przemian „pełny dolot /
zamknięte”. To jest dokładnie przeciwieństwo tego, co robił regulator w nocy (0 ↔ 54°).

Z nachyleń nocnych (k54 → +4…+5,6 K/h, k0 → −3,6…−4,1 K/h) punkt równowagi dla 55 °C przy syberku 90°
leży przy klapie **≈ 20–27°**. Regulator musi umieć tam stanąć i robić wokół tego małe kroki.

### Nastawy pod ten cel (bez zmiany pompy)

| parametr | teraz | propozycja | dlaczego |
|---|---|---|---|
| pompa | 1/20 | **1/20 (bez zmian)** | odbiór ma zostać taki sam |
| skokKlapy | 30 % (54°) | **5 % (9°)** | pozycje 9/18/27/36 – trafia w równowagę ~20–27°; przy kroku 18° równowaga wypada *między* pozycjami |
| skokSyberka | 30 % (27°) | **5 % (4,5°)** | syberek to hamulec −8…−10 K/h; ma dociskać po 4–5°, nie o 27° |
| odchylTemp | 5 | **4** | ×2 (18° klapa / 9° syberek) tylko gdy kocioł ucieka > 4 K od zadanej |
| mnoznik | 2 | 2 | zostaje |
| histerServo | 3 | **2** | pasmo 53–57: regulator reaguje wcześniej, zanim odjedzie o 5–10 K |
| tempZadServo | 55 | 55 | zostaje |

Dlaczego małe kroki nie są „za wolne”: w pobliżu równowagi nachylenia są rzędu ±1–2 K/h, a decyzja co 21 min
(cykl pompy) przy kroku 9° przesuwa moc o ~0,7 K/h na krok – to jest adekwatne do bezwładności kotła (~20 min).
Problem w nocy nie polegał na tym, że regulator był za wolny, tylko że **wzmocnienie było ~6× za duże** (54° na raz).

Koszt tej zmiany: start z zimna i wyjście z głębokiego przegrzania są wolniejsze (z k0 do k27 trzy wywołania
= 63 min). Jeśli to przeszkadza – rozwiązaniem jest timer dla `servo()` (poniżej), nie większy krok.

Oczekiwany efekt: kocioł 53–57 °C, klapa krąży w 18–36°, syberek prawie zawsze 90°, taka sama (nie większa)
ilość ciepła do mieszkania, mniej paliwa niż przy huśtawce 50 ↔ 65 (przegrzanie do 65 °C to ciepło, które
w większości idzie w komin i w płaszcz, nie do mieszkania).

Opcja firmware 3.58.29 (tylko na wyraźną decyzję): `servo()` z własnego timera co 5–10 min niezależnie od pompy.
Wtedy można zostać przy kroku 5 % i mieć 2–4× szybszą reakcję bez dotykania pompy.

### Geometria serw – od użytkownika (01.12 rano)

**Klapa:** mała prostokątna klapa żelazna na zawiasie przy palenisku trociniaka, bez uszczelek – po opadnięciu
w miarę zatyka otwór, ale nie jest w 100 % szczelna. Wymiary (szer. × wys., zawias, realny kąt otwarcia przy
serwie 180°, bezpośrednio czy przez cięgno) – **do uzupełnienia**.

Przekrój szczeliny klapy na zawiasie (krawędź *w*, wysokość *h*, uchylenie θ): `A = (w·h + h²)·sin θ`, ale nie
więcej niż otwór `w·h`. Udział wolnego przekroju:

| θ klapy | w = h | w = 2h | h = 2w |
|---|---|---|---|
| 5° | 17 % | 13 % | 26 % |
| 10° | 35 % | 26 % | 52 % |
| 15° | 52 % | 39 % | 78 % |
| 20° | 68 % | 51 % | 100 % |
| 30° | 100 % | 75 % | 100 % |
| 40° | 100 % | 96 % | 100 % |
| 50–180° | 100 % | 100 % | 100 % |

Wniosek już bez wymiarów: mała klapa **kończy regulację po ~20–40° uchylenia**; powyżej jest „pełny otwór”.
Zgadza się z nocą: k54 +3,9…5,6 K/h, k126 +2,9, k180 +3,0 – brak różnicy między 54° a 180°. Cała regulacja mocy
klapą siedzi w pierwszych kilkunastu stopniach, a regulator wchodził tam skokiem 54°.

**Syberek:** półtarcza na osi przez środek okrągłej rury spalin (pół-motylek, szkic użytkownika). Serwo 0° =
w poprzek (zasłania **połowę** rury), 90° = wzdłuż (rura wolna). Wolny przekrój `= 1 − ½·cos(kąt)`:

| serwo | wolny przekrój |
|---|---|
| 90° | 100 % |
| 81° | 93 % |
| 72° | 85 % |
| 63° | 77 % |
| 45° | 65 % |
| 36° | 60 % |
| 18° | 52 % |
| 0° | 50 % |

Wnioski: (1) syberek nigdy nie dusi do zera – minimum połowa rury, stąd ogień tli się przy k0/s36 zamiast gasnąć;
(2) prawie cały efekt mieści się w 90° → 45° (100 → 65 %), poniżej 45° kolejne 45° daje tylko 65 → 50 % – nocny
×2 z 63° do 36° prawie nic nie dołożył (−8,2 → −9,6 K/h), a wydłużył powrót o 21 min; (3) opór ∝ 1/A², więc już
77 % przekroju (s63) ścięło moc z −4 do −8 K/h. **Krok 10 % (9°) ≈ −7…−8 % przekroju** – zostaje jako krok
syberka; w ewentualnym 3.58.29 warto ograniczyć dolny zakres regulatora do ~45°.

### Klapa – wymiary „jak smartfon”, zawias na górnej (długiej) krawędzi (szkic użytkownika 01.12 07:13)

Przyjęte: otwór **16 × 7 cm = 112 cm²**, zawias u góry (klapa opada grawitacyjnie), serwo 0° = klapa leży na
otworze, kąt klapy = kąt serwa (założenie – do sprawdzenia, patrz niżej). Szczelina = dół 16·7·sin θ + dwa boki
7²·sin θ = 161·sin θ cm², nie więcej niż 112 cm² → **nasycenie przy θ ≈ 44°**.

| serwo klapy | wolny przekrój | szczelina przy dolnej krawędzi |
|---|---|---|
| 0° | 0 % (+ nieszczelności) | 0 |
| 5° | 13 % | 0,6 cm |
| 9° (5 %) | 22 % | 1,1 cm |
| 12° | 30 % | 1,5 cm |
| 18° (10 %) | 44 % | 2,2 cm |
| 21° | 52 % | 2,5 cm |
| 27° (15 %) | 65 % | 3,2 cm |
| 36° (20 %) | 84 % | 4,1 cm |
| **45° (25 %)** | **100 %** | 4,9 cm |
| 54° (30 %, nocny krok) | 100 % | – |
| 126°, 180° | 100 % | – |

To domyka obraz nocy: krok 54° = z zera **od razu na pełny otwór**; k54, k126 i k180 to ta sama moc (+3…+5,6 K/h),
a k0 to „prawie zamknięte” z przeciekiem (−4 K/h). Punkt równowagi dla 55 °C (między −4 a +5 K/h) to ok.
**45–55 % przekroju → serwo ≈ 18–22°, szczelina ~2–2,5 cm**. Użyteczny zakres serwa klapy: **0–45°**; wszystko
powyżej to martwy ruch (i 4 wywołania × 21 min stracone na powrót z 180° do 54°).

Skok klapy w % → ile przekroju zmienia jeden krok w strefie roboczej (0–45°):

| skokKlapy | krok serwa | zmiana przekroju na krok | pozycje w strefie roboczej |
|---|---|---|---|
| 30 % (noc) | 54° | 100 % | 0 / pełny |
| 10 % | 18° | ~42 % | 18 / 36 |
| **5 %** | 9° | ~21 % | 9 / 18 / 27 / 36 |
| 4 % | 7° | ~17 % | 7 / 14 / 21 / 28 / 35 / 42 |
| 3 % | 5° | ~12 % | 5 / 10 / … / 40 |

Decyzja: **bez zmiany firmware – skokKlapy 5 %** (9°): pozycje 18° (44 %) i 27° (65 %) obejmują równowagę,
z k0 do 18° są 2 wywołania (42 min). 3–4 % byłoby dokładniejsze, ale przy decyzji co 21 min powrót z 0 trwałby
~1,5 h – to ma sens dopiero z timerem `servo()` (3.58.29: co 5 min → skok 3 %, pełna strefa robocza w 40 min).
**skokSyberka 10 %** (9°, ≈ −7…−8 % rury na krok) – bez zmian względem poprzedniej propozycji. Mnożnik 2 przy
odchyleniu > 4 K daje 18° klapy / 18° syberka – nadal w granicach rozsądku.

Sprawdzenie założenia „kąt klapy = kąt serwa” (do zrobienia przy piecu, 1 minuta): ustawić ręcznie `klapa 20` –
dolna krawędź powinna być ~2,5 cm od ramki; `klapa 45` – ~5 cm i klapa stoi pod 45°. Jeśli szczelina jest
wyraźnie inna, trzeba przeskalować tabelę (podać zmierzoną szczelinę przy 20° i 45°).

## Symulator i nowy algorytm (01.12, `narzedzia/symulator-serw/`)

Model kotła dopasowany do 34 cykli pompy z nocy (geometria klapy/syberka → „powietrze” u → ogień z opóźnieniem
10 min → kocioł z odbiorem; szczegóły i wyniki w `narzedzia/symulator-serw/README.md`). Pięć regulatorów na tym
samym kotle, tej samej pompie 1/20 i tych samych zakłóceniach (±15/±30 % mocy, skok +30 % po 6 h, szum 0,3/0,7 K):

| wariant | w ±2 K | RMS | zakres | ruchy/noc |
|---|---|---|---|---|
| A obecny, nastawy nocne | 47–57 % | 2,4–2,5 K | 49–61 | 10 |
| B2 obecny, nastawy 01.12 (5 %/10 %), start z 27° | 65–69 % | 1,8–2,1 K | 51–60 | 12–15 |
| B obecny, nastawy 01.12, start ze 180° | 43–48 % | 3,4–4,1 K | 50–66 | 20 |
| C obecny + kroki po powierzchni + blokada trendu | 55–72 % | 1,7–2,1 K | 52–60 | 7–10 |
| **D PI w dziedzinie powierzchni + predykcja 30 min, co cykl pompy** | **88–100 %** | **0,7–1,1 K** | **52–58** | 28–31 |
| E jak D, co 5 min (timer) | 62–93 % | 0,8–2,2 K | 49–57 | 135 |

Wnioski: (1) obecny dwustawny algorytm na opóźnionym obiekcie zawsze daje cykl graniczny – nastawy tylko go
zwężają; (2) **przy nastawach 5 %/10 % klapę trzeba najpierw ręcznie ustawić na ~25°**, bo ze 180° regulator
schodzi 5 h i przegrzewa gorzej niż przy 30 %; (3) **timer co 5 min jest zbędny, a przy szumie szkodliwy** –
wiarygodny pomiar jest tylko przy impulsie pompy, a cykl 21 min wystarcza; (4) zysk daje regulator PI sterujący
*powierzchnią* (klapa 0–45°, syberek 90–45°) z predykcją – odporny na błąd modelu (τ ×3, moc ±40 %: RMS ≤ 1 K).
Gotowy szkic C++ do 3.58.29 jest w README symulatora. Decyzja o wdrożeniu – Twoja.
