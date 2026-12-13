# ZLECENIE DLA AI PROJEKTUJĄCEGO PŁYTKĘ — NIR_TIA_DRAFT.kicad_pcb

**Data:** 2026-12-07
**Branch:** `arena/b6b60e59-sterownik-pieca-c-o`
**Klasyfikacja:** ZLECENIE WIAŻĄCE — proszę o odpowiedzi ponumerowane jak pytania

---

## 0. KONTEKST — co się zmieniło od czasu Twojej pracy

Od czasu, gdy tworzyłeś `NIR_TIA_DRAFT.kicad_pcb`, **zmieniły się dwie rzeczy w BOM i netliście**,
o których mogłeś nie wiedzieć lub które mogły zostać przyjęte inaczej:

| # | Zmiana | Data |
|---|---|---|
| 1 | **ADS1115 = GOTOWY MODUŁ z Allegro**, nie goły TSSOP-10 | 2026-12-07 |
| 2 | **ESP32 = GOTOWA PŁYTKA DevKit 38-pin**, nie moduł WROOM-32 SMD | 2026-12-07 |

**Konsekwencje, które MUSZĄ być w pliku .kicad_pcb:**
- U3: footprint `PinHeader_1x10_P2.54mm_Vertical`, pinout modułu (1=VDD … 10=A3)
- X1: **2× gniazdo** `PinSocket_1x19_P2.54mm_Vertical`, rozstaw rzędów **25,4 mm**
- **NIE ma stabilizatora 3,3 V na płytce** — DevKit ma własny AMS1117-3.3

---

## 1. PIERWSZE PYTANIE — czy plik istnieje i jest dostępny?

**To najważniejsze. Bez tego nie da się zweryfikować niczego.**

| # | Pytanie | Czego oczekuję |
|---|---|---|
| 1.1 | Czy plik `NIR_TIA_DRAFT.kicad_pcb` istnieje i jest aktualny? | TAK/NIE + data ostatniej modyfikacji |
| 1.2 | Na jakiej gałęzi i commicie jest wersja, którą uważasz za aktualną? | nazwa gałęzi + hash commita |
| 1.3 | Czy jest wypchnięty na GitHub (`git push`), czy tylko lokalnie? | TAK/NIE |
| 1.4 | Jeśli lokalnie — czy możesz go wypchnąć na `arena/b6b60e59-sterownik-pieca-c-o`? | TAK/NIE |
| 1.5 | Jeśli nie możesz wypchnąć — czy możesz udostępnić plik inaczej (Google Drive / Dropbox / wklejenie tekstu)? | metoda |
| 1.6 | Czy plik zawiera **wszystkie 49 komponentów** z aktualnej netlisty? | liczba komponentów w pliku |
| 1.7 | Czy plik był tworzony z netlisty **przed czy po** zmianie ADS1115 na moduł? | data / wersja netlisty |
| 1.8 | Czy plik był tworzony z netlisty **przed czy po** zmianie ESP32 na DevKit? | data / wersja netlisty |

---

## 2. RAPORT DRC — surowe dane, nie deklaracja

**Nie wystarczy „DRC 0 naruszeń". Potrzebuję surowego outputu.**

| # | Pytanie | Czego oczekuję |
|---|---|---|
| 2.1 | Wklej **pełny tekst** wyniku DRC (nie streszczenie) | tekst z `kicad-cli pcb drc` lub z GUI |
| 2.2 | Jaka była **dokładna komenda**? | np. `kicad-cli pcb drc --severity-all --exit-code-violations NIR_TIA_DRAFT.kicad_pcb` |
| 2.3 | Jaki był **kod wyjścia** komendy? | 0 = OK, ≠0 = błędy |
| 2.4 | Ile **unconnected items** (niepołączonych padów)? | liczba |
| 2.5 | Ile **violations** (naruszeń reguł)? | liczba, z podziałem na typy |
| 2.6 | Jaka wersja KiCad / kicad-cli? | np. `kicad-cli version` |
| 2.7 | Czy DRC było uruchamiane **po** zmianie footprintów U3 i X1? | TAK/NIE + data |
| 2.8 | Czy są jakieś **wyjątki (exclusions)** w DRC? Jeśli tak — jakie i dlaczego? | lista wykluczeń |

---

## 3. SIECI I POŁĄCZENIA — czy plik odpowiada netliście

| # | Pytanie | Czego oczekuję |
|---|---|---|
| 3.1 | Ile **sieci (nets)** jest w pliku .kicad_pcb? | liczba — powinno być 30 (29 nazwanych + pusta) |
| 3.2 | Czy wszystkie **33 nazwane sieci** z netlisty mają odpowiednik w pliku? | TAK/NIE + lista brakujących |
| 3.3 | Czy **każdy z 49 komponentów** ma footprint przypisany i rozmieszczony? | TAK/NIE + lista brakujących |
| 3.4 | Czy **każdy pad** jest przypisany do sieci (poza świadomie wolnymi)? | TAK/NIE |
| 3.5 | Podaj listę **wszystkich padów bez sieci** i uzasadnienie dla każdego | lista: ref.pin → dlaczego wolny |

**UWAGA KRYTYCZNA — 7 zwarć w netliście, które MUSISZ sprawdzić w pliku:**

W aktualnej netliście `dokumentacja/netlist_TIA.kicad_net` (commit `ec441a4`) wykryto
**7 rezystorów, których oba piny są w tej samej sieci**:

| Ref | Sieć | Skutek |
|---|---|---|
| R11 | I2C_SDA | pull-up nie działa — SDA bez podciągnięcia |
| R12 | I2C_SCL | pull-up nie działa — SCL bez podciągnięcia |
| R_LED1 | LED1_CTRL | dioda bez ograniczenia prądu |
| R_LED2 | LED2_CTRL | dioda bez ograniczenia prądu |
| R_LED4 | LED4_CTRL | dioda bez ograniczenia prądu |
| R_OK | LED_OK | dioda bez ograniczenia prądu |
| R_BLOKADA | LED_BLOKADA | dioda bez ograniczenia prądu |

Dodatkowo **R10.2 występuje w dwóch sieciach**: `GND` i `ADDR_GND`.

| # | Pytanie | Czego oczekuję |
|---|---|---|
| 3.6 | Czy w Twoim pliku te rezystory też są zwarte (oba pady w jednej sieci)? | TAK/NIE dla każdego z 7 |
| 3.7 | Jeśli NIE — jak je rozwiązałeś? (który pin do której sieci) | opis dla każdego |
| 3.8 | Czy R10.2 jest w jednej sieci (GND), czy w dwóch? | która sieć |
| 3.9 | Czy **poprawiłeś netlistę**, czy tylko plik .kicad_pcb? | TAK/NIE |
| 3.10 | Jeśli poprawiłeś netlistę — wyślij diff lub wklej poprawione sekcje | tekst |

---

## 4. PŁASZCZYZNA GND I WĘZŁY SUMOWANIA (krytyczne dla TIA)

| # | Pytanie | Czego oczekuję |
|---|---|---|
| 4.1 | Czy na B.Cu jest **płaszczyzna GND**? | TAK/NIE |
| 4.2 | Czy pod **SUM1-SUM4** są **wycięcia** w płaszczyźnie GND? | TAK/NIE |
| 4.3 | Jaki jest **odstęp** wycięcia od ścieżek SUM (wymagane ≥ 3 mm)? | mm |
| 4.4 | Czy ścieżki SUM1-SUM4 są **krótsze niż 8 mm**? | TAK/NIE + zmierzona długość |
| 4.5 | Czy Rf (R1-R4) i Cf (C1-C4) leżą **bezpośrednio przy pinach IN− / OUT**? | TAK/NIE |
| 4.6 | Czy R5-R8 (49R9) leżą **przy pinach AINx** modułu ADS? | TAK/NIE |
| 4.7 | Czy masa analogowa i cyfrowa schodzą się w **jednym punkcie gwiazdy**? | TAK/NIE + gdzie |
| 4.8 | Czy przez węzły SUM przechodzi **jakakolwiek inna ścieżka**? | TAK/NIE |

---

## 5. ROZMIESZCZENIE (placement) — czy uwzględnia nowe obudowy

| # | Pytanie | Czego oczekuję |
|---|---|---|
| 5.1 | Jaki jest **wymiar płytki** w pliku (Edge.Cuts)? | X × Y w mm |
| 5.2 | Czy na płytce jest miejsce na **moduł ADS1115 27,5 × 17 mm**? | TAK/NIE + gdzie |
| 5.3 | Czy na płytce jest miejsce na **DevKit 54,4 × 27,9 mm**? | TAK/NIE + gdzie |
| 5.4 | Jaki jest **rozstaw gniazd X1** (powinno być 25,4 mm między rzędami)? | mm |
| 5.5 | Czy DevKit ma **dostęp do USB micro** (wylot za krawędź płytki)? | TAK/NIE |
| 5.6 | Czy przyciski **BOOT i EN** DevKitu są dostępne? | TAK/NIE |
| 5.7 | Czy jest **≥ 10 mm wolnej przestrzeni** nad gniazdami DevKitu? | TAK/NIE + ile |
| 5.8 | Czy **K1 (przekaźnik)** wystaje poza krawędź płytki? | TAK/NIE + jak daleko |
| 5.9 | Czy **SS-5GL (S1/S2/S4)** są obrócone tak, by dźwignia 14,5 mm nie wystawała? | TAK/NIE + orientacja |
| 5.10 | Jaki jest **procent zapełnienia** płytki? | % |

---

## 6. GERBERY I PLIKI PRODUKCYJNE

| # | Pytanie | Czego oczekuję |
|---|---|---|
| 6.1 | Czy Gerbery są **wygenerowane**? | TAK/NIE |
| 6.2 | Czy są **spakowane w ZIP**? | TAK/NIE + nazwa pliku i rozmiar |
| 6.3 | Podaj **listę plików w ZIP** (nazwy warstw) | lista |
| 6.4 | Czy jest **Excellon drill (.drl)**? | TAK/NIE |
| 6.5 | Czy jest plik **.gbrjob** (job file)? | TAK/NIE |
| 6.6 | Czy Gerbery były generowane **po** ostatnim DRC? | TAK/NIE + data |
| 6.7 | Jaki **format** Gerber (RS-274X / X2)? | nazwa |
| 6.8 | Czy weryfikowałeś Gerbery w **GerbView** lub podobnym? | TAK/NIE + co widziałeś |
| 6.9 | Czy możesz **wypchnąć ZIP na GitHub** lub udostępnić linkiem? | TAK/NIE + metoda |

---

## 7. ZASILANIE — czy netlista i płytka są spójne

| # | Pytanie | Czego oczekuję |
|---|---|---|
| 7.1 | Czy plik zawiera **jakikolwiek stabilizator 3,3 V**? | TAK/NIE (powinno być NIE — DevKit ma własny) |
| 7.2 | Czy sieć `VDD3V3` jest podłączona do **pinu 1 (3V3) DevKitu**? | TAK/NIE |
| 7.3 | Czy sieć `VCC5` jest podłączona do **pinu 19 (5V) DevKitu**? | TAK/NIE |
| 7.4 | Czy **GND DevKitu** (piny 14, 20, 26) są podłączone? | które piny |
| 7.5 | Czy jest **klucz (MOSFET/tranzystor)** dla LASER_EN? | TAK/NIE + jaki |
| 7.6 | Czy GPIO DevKitu steruje laserem **bezpośrednio** (błąd)? | TAK/NIE |
| 7.7 | Czy dodałeś **kondensatory odsprzęgające** przy module ADS? | TAK/NIE + wartości |

---

## 8. INTERLOCK LASERA (klasa 3B) — wymóg bezpieczeństwa

| # | Pytanie | Czego oczekuję |
|---|---|---|
| 8.1 | Czy łańcuch `INTERLOCK_LOOP` łączy **S1 (klapka) + S2 (E-stop) + K1** w szeregu? | TAK/NIE + schemat połączeń |
| 8.2 | Czy jest to **N.C.** (normally closed) — utrata zasilania = laser OFF? | TAK/NIE |
| 8.3 | Czy RESET (S3) **nie ma auto-wznowienia**? | TAK/NIE |
| 8.4 | Czy interlock jest **sprzętowy** (nie tylko firmware)? | TAK/NIE |
| 8.5 | Czy ścieżki interlocka są **oddzielone** od ścieżek sygnałowych? | TAK/NIE |

---

## 9. ZNANE PROBLEMY — czy je napotkałeś i jak rozwiązałeś

| # | Problem | Pytanie |
|---|---|---|
| 9.1 | Brak biblioteki `NIR_Draft` | Czy naprawiłeś 49 ostrzeżeń? Jak? |
| 9.2 | Ostrzeżenia maski (soldermask) | Ile było, jak naprawiłeś? |
| 9.3 | Naruszenia odstępu od krawędzi | Ile było, jak naprawiłeś? |
| 9.4 | Niepołączone pady | Ile było, jak naprawiłeś? |
| 9.5 | Routing AIN (wycofany) | Czy w pliku są ślady starego routingu? |
| 9.6 | Warstwy | Czy płytka jest 2-warstwowa (F.Cu + B.Cu)? |

---

## 10. WERSJONOWANIE I PRZEKAZANIE

| # | Pytanie | Czego oczekuję |
|---|---|---|
| 10.1 | Podaj **pełną listę plików**, które stworzyłeś (ścieżki) | lista |
| 10.2 | Podaj **hash commitów**, które zawierają te pliki | `git log --oneline` |
| 10.3 | Czy wszystkie są na **origin** (GitHub)? | TAK/NIE |
| 10.4 | Jeśli nie — jak je przekażesz? | metoda |
| 10.5 | Czy jest **CHECKLIST_produkcja.md**? Wklej zawartość | tekst |
| 10.6 | Czy jest **DRC_report.txt**? Wklej zawartość | tekst |
| 10.7 | Czy jest **netlist_weryfikacja.txt**? Wklej zawartość | tekst |
| 10.8 | Czy jest **README** opisujący co jest w `nir_tia_pcb/`? | TAK/NIE |

---

## FORMAT ODPOWIEDZI

Odpowiedz **numerami** (0.1, 1.1, 2.1, …). Przy każdym pytaniu:

- **TAK/NIE** — jeśli pytanie jest zamknięte
- **wartość/liczba** — jeśli pytanie liczbowe
- **tekst/wklejka** — jeśli proszę o surowe dane
- **NIE WIEM** — jeśli czegoś nie sprawdziłeś. To jest OK. Gorzej udawać.

**NIE pisz ogólników typu „wszystko działa".**
**NIE deklaruj „0 naruszeń" bez wklejenia surowego outputu.**
**Jeśli czegoś nie wiesz — napisz „nie sprawdzałem".**

---

## PRIORYTET — co jest najważniejsze

Jeśli nie możesz odpowiedzieć na wszystko, **odpowiedz najpierw na te 5**:

1. **1.2** — gałąź i hash commita z aktualnym plikiem
2. **1.4** — czy możesz wypchnąć na GitHub
3. **2.1 + 2.3** — surowy tekst DRC + kod wyjścia
4. **3.6** — czy 7 rezystorów jest zwartych w Twoim pliku
5. **6.3 + 6.9** — lista plików w ZIP + czy możesz go udostępnić

**Bez punktu 1 i 6 nie da się zweryfikować niczego.** Plik, do którego nie ma dostępu,
to plik, którego nie ma.
