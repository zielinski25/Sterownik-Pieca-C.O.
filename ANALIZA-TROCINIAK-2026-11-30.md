# Analiza pracy trociniaka — 30.11.2026 (eksport RTDB `…-30-export (1).json`, 01:00–18:19)

Źródło: 1032 próbek minutowych `/piec/telemetry/1m/v1/2026/11/30`. Czas lokalny (UTC+1).
Kanały: ogrz = rura wyjściowa pieca C.O. (za wpięciem płaszcza trociniaka), powrót, trociny = płaszcz
przystawki na trociny, bojler, pokój, zewn, dym (ADC). Bity `state`: 0 pompa, 3 mieszadło.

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
| 16:27–16:30 | restart centrali (licznik `mono` od zera) — prawdopodobnie wgranie nowego firmware. Mieszadło (bit 3) ciągle 16:37–16:52 (rozpalanie / ręcznie?), potem co ~15 min po 1 min. |
| 17:04–17:08 | pompa 5 min (ręcznie?): ogrz 51 → 43,8, powrót 34,5 → 41,8. |
| 17:35–17:38 | drugi restart (kolejne wgranie?). Potem pompa 17:39, **17:53–54, 18:14–15 — okres 21 min = cykl 1 min ON / 20 min OFF Trociniaka** (najpewniej tryb przełączony ok. 17:52). |

## Rozkłady temperatur w fazach

| faza | ogrz min…max (śr.) | powrót min…max (śr.) | trociny | pompa | dym ADC śr. |
|---|---|---|---|---|---|
| noc 01:00–07:45 | 12,5…23,5 (16,6) | 12,0…18,8 (14,4) | 7,8…9,8 | 0 % | 185 |
| piec C.O. 07:45–12:45 | 23,5…93,8 (73,6) | 12,8…85,3 (66,2) | 7,8…12,0 | 95 % | 206 |
| **sam trociniak 14:00–18:19** | **39,8…54,0 (48,7)** | **28,0…42,5 (33,3)** | 20,5…65,0 | 4 % | 320 |
| trociniak po 17:40 (cykl 1/20) | 48,5…53,3 (50,4) | 34,5…42,5 (39,1) | 62,8…65,0 | 10 % | 412 |

Tempo nagrzewania płaszcza trocin: +15 °C/h (14–15), **+21 °C/h (15–16)**, +5,5 °C/h (16–17), +2,5 °C/h (17–18),
+1,6 °C/h (18–18:19) → płaszcz wysyca się ok. 62–65 °C przy obecnym ciągu.

Skutek pojedynczego impulsu pompy (1 min) po 17:40: powrót +4…+7,5 °C na 2–3 min, ogrz praktycznie bez zmian
(+1…+2 °C, bo w rurze stała gorętsza woda). Impuls 5-minutowy (17:04) zbił ogrz o 7 °C.

Pokój: 9,8 °C rano → 11,3 °C po paleniu w piecu (12:00) → **11,1–11,2 °C przez cały trociniak** (ani w górę, ani w dół).
Bojler: szczyt 74,5 °C (11:40) → 46,5 °C (18:18), spada 3,5–4 °C/h — trociniak go nie dogrzewa.

## Wnioski

1. **Trociniak sam z siebie trzyma piec na 48–53 °C** przez 4 godziny i jeszcze lekko rośnie (płaszcz 65 °C).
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
7. **Mieszadło po 16:30** pracuje planowo co ~15 min po 1 próbce — warunek trociny > 35 °C spełniony (61–65 °C).
   Ciągłe 16 min 16:37–16:52 to faza rozpalania albo ręczny test — warto zerknąć w `/logi tag=MIESZADLO`.
8. Dwa restarty (16:30, 17:38) = dwa wgrania. Proszę potwierdzić `/version` → `v3.58.28`.

## Co ustawić teraz (propozycja)

- Tryb pompy: TROCINIAK, Czas ON **2**, Czas OFF **8**, Temp MIN cyklu **40** (ew. 42, jeśli powrót ma być cieplejszy).
- Kopciuch (na później): START 50 / STOP 47.
- Obserwować przez 2 h: cel = powrót ≥ 36 °C, piec ≥ 42 °C, pokój zaczyna rosnąć. Jeśli piec < 40 → OFF 12 min.
