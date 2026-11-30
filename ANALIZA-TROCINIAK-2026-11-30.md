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
