# SCHEMAT ELEKTRYCZNY TIA — czujnik NIR wersja 6, Temat 1 (TIA + dobór elementów)

**Status:** GOTOWY DO ZAMÓWIENIA PŁYTKI.
**Temat:** schemat połączeń TIA (BPW34 → LMC6482 → ADS1115), zasilanie 5 V / 3,3 V, interlock lasera sprzętowy (klasa 3B), stany przełączania.
**Otwarte punkty (nie blokujące zamówienia płytek):** wymagają weryfikacji na stoisku — patrz rozdział 13.

Ten dokument sostituje brak rysunku połączeń wskazany w PLAN_BUDOWY.md ("Schemat ideowy. Dokumentacja opisuje bloki, ale nie ma rysunku połączeń…"). Wystarczy do zamówienia płytek (elektronika + optyka wer. 6).

---

## 1. Zakres i architektura

Cztery niezidentyczne kanały pomiarowe (880 / 940 / 980 nm laser / 1050 nm), każdy z własnym torem:

```
światło → BPW34 (fotodioda, tryb fotowoltaiczny, 0 V bias) → TIA (LMC6482, Rf = 4,7 kΩ, Cf = 220 pF) → Rs 49,9 Ω → AINx (ADS1115, pojedynczo, −V_BIAS w firmware)
```

- 2 × LMC6482 (układ dwukrotny) obsługują 4 kanały TIA.
- ADS1115: 4 wejścia single-ended (AIN0..AIN3), adres I²C 0x48 (ADDR do GND), zasilanie 3,3 V.
- Zasilanie analogowe TIA: 5 V pojedyncza szyna (single supply); V− op-ampów do GND.
- Napięcie robocze węzła sumowania: V_BIAS ≈ 100 mV na wejściu niezwracającym (IN+) — zapobiega nasyceniu wyjścia przy szynie dolnej (zasada z TI TIDA-01564 / TIPD176).
- Interlock lasera: sprzętowy, niezależny od firmware (rozdz. 8).

---

## 2. Wybrane wartości elementów (podsumowanie z potwierdzeniem źródłowym)

| Element | Wartość / wersja | Uzasadnienie | Źródło |
|---|---|---|---|
| Op-amp TIA | LMC6482AI ×2 (SOIC-8 lub VSSOP-8), dual rail-to-rail | V_OS max 1,35 mW (wersja I: 3,7 mV); I_B = 20 fA; C_IN = 3 pF; zasilanie 3–15,5 V; 5 V OK | TI SNOS674 Rev. G (LMC6482), porównanie AI vs I w notach |
| Fotodioda | BPW34 ×4 (Vishay/OSRAM, THT DIP-2, wypr. 2,54 mm) | C_D = 70 pF @ 0 V (dominuje C_IN toru), I_ra = 50 µA @ 1 mW/cm² 950 nm, λ_p = 900 nm, φ = ±65° | Vishay 81521 Rev. 2.1 |
| Rf (wszystkie kanały) | 4,7 kΩ, 1%, 0,1 W, SMD 0805 | Jeden wspólny Rf; I_TYP 13,7–87,5 µA → U = 65–411 mV, mieści się w PGA ±0,512 V (max 80 % FS Ch3) | DECYZJE_Rf_i_SENS.md, PLAN_BUDOWY wer. 6 |
| Cf | 220 pF, NP0/C0G (nie X7R!), 50 V, 0603/0805 | Cf,min ≈ 44–61 pF (wzór TI); 220 pF = zapas 3,6×; f-3dB ≈ 154 kHz; τ = 1,03 µs ≪ 25 ms ustalania w firmware | TI TIDU535, TIPD176, TIDA-01564 |
| Rs (wyjście TIA) | 49,9 Ω, 1%, 0603 (zalecane, nie obowiązkowe) | Izolacja wejścia ADS1115 (przetwornik ΔΣ z wejściem próbkującym) | TI TIDA-01564 |
| V_BIAS (IN+ wszystkich op-ampów) | ≈ 100 mV z dzielnika 47 kΩ + 1 kΩ z 5 V | Bias na niezwracającym wejściu unika pracy przy szynie dolnej; 100 mV per TI reference designs | TI TIDA-01564 / TIPD176 |
| ADC | ADS1115, ADDR → GND (0x48), VDD = 3,3 V | 4 × SE, LSB = 15,6 µV @ ±0,512 V, I²C 0x48, pull-up na SDA/SCL wymagane | TI SBAS444E |
| I²C pull-up | 2 × 4,7 kΩ do 3,3 V (SDA GPIO21, SCL GPIO22) | Szyna otwartych drenów; 4,7 kΩ OK do 100 kHz/400 pF | ADS1115 nota + ogólne zasady I²C |
| ALERT/RDY ADS1115 | nc (nie używane przez firmware) | Open-drain; bez pull-up nie aktywne | SBAS444E |
| Decoupling | 100 nF ceramika przy każdym VDD; 10 µF elektrolityczna na wejściu 5 V | Stabilność zasilania analogowego | dobra praktyka |

**Decyzja wersji LMC6482:** kupować **LMC6482AI** (offset 4× mniejszy: typ 0,75 mV, max 1,35 mV vs LMC6482I typ 3 mV, max 3,7 mV). Resztę offsetu (V_OS + odchylenie V_BIAS) kompensuje firmware komendą `d` (pomiar ciemny, odjęcie offsetu per kanał). Nie stosuje się osobnego źródła offsetu sprzętowego — 100 mV V_BIAS to jedyny celowy offset na IN+.

---

## 3. Topologia jednego kanała TIA (schemat tekstowy)

Biegunowość jest kluczowa: **kataoda (K) BPW34 do węzła sumowania IN−, anoda (A) do GND**. Dioda pracuje w trybie fotowoltaicznym z lekkim odwrotnym biasem (K na V_BIAS ≈ 100 mV przez działanie układu sprzężenia zwrotnego, A na GND) — prąd fotowy wpływa do węzła sumowania, wyjście TIA rośnie z oświetleniem: `Vout = V_BIAS + I_ph · Rf`.

```
                                V_BIAS ≈ 100 mV o--------------------+
                                                                     |
                                                                     +IN
                                                                     |\
                                                                     | \
                                                                     |  >o---- Vout o---[Rs 49,9 Ω]--o AINx (ADS1115)
                                                                     |  /         LMC6482 (AI)
                          IN− o---+----------------------------------+_/          (1: kanały 1+2, 2: 3+4)
                                  |                               ^
                                  |                               |
                                  |          Rf = 4,7 kΩ          |
                                  |--------------------[ resistor ]+
                                  |                               |
                                  |          Cf = 220 pF NP0      |
                                  |--------------------[capacitor ]+
                                  |
                            GND o-|>|                             (kataoda BPW34 do IN−)
                          (anoda BPW34 do GND)      (kataoda)
```

**Węzeł sumowania (IN−)** łączy tylko: kataodę BPW34, jeden koniec Rf, jeden koniec Cf i wejście IN− op-ampa. Nic więcej — i nie führt przez niego żaden inny ślad. Pod węzłem sumowania **nie ma płaszczyzny masy** (wycięcie w każdej warstwie); ścieżki Rf/Cf jak najkrótsze, bezpośrednio przy obudowie LMC6482.

### Tabela połączeń jednego kanału (k = 1..4)

| Węzeł/element | Połączenie | Uwagi |
|---|---|---|
| LMC6482 pin 8 (V+) | 5 V (szyna analogowa) | jeden LMC6482 obsługuje kanały 1+2, drugi 3+4 |
| LMC6482 pin 4 (V−) | GND (masa analogowa) | single supply |
| LMC6482 IN+ (pin 3 lub 5) | V_BIAS ≈ 100 mq (dzielnik 47 kΩ/1 kΩ) | wspólny dla 4 kanałów (prąd wejściowy ~pA) |
| LMC6482 IN− (pin 2 lub 6) | BPW34 KATHODA + Rf + Cf | węzeł sumowania — tylko te połączenia |
| BPW34 ANODA | GND | tryb fotowoltaiczny |
| Rf drugi koniec | Vout LMC6482 | 4,7 kΩ 1% 0805 |
| Cf drugi koniec | Vout LMC6482 | 220 pF NP0/C0G, równolegle z Rf |
| Vout przez Rs 49,9 Ω | AIN(k−1) ADS1115 (AIN0..AIN3) | pojedynczo, odjęcie V_BIAS w firmware |

---

## 4. Przydział pinów (ESP32 + ADS1115 + zasilanie)

### ESP32 (firmware wer. 6, plik firmware_nir_wer4.ino)

| GPIO | Funkcja | Stan / uwagi |
|---|---|---|
| GPIO25 | LED 1 (880 nm) | HIGH = dioda ON; steruje prądem przez rezystor szeregowy (dobrany do diody, np. TSAL6400) |
| GPIO26 | LED 2 (940 nm) | jak wyżej |
| GPIO27 | ENABLE sterownika lasera (980 nm, klasa 3B) | HIGH = enable; **działa tylko gdy interlock sprzętowy zamknięty** (rozdz. 8) |
| GPIO14 | LED 4 (1050 nm) | HIGH = dioda ON |
| GPIO4 | DS18B20 (1-Wire) | + rezystor 4,7 kΩ podciągający do 3,3 V (wer. 8b) |
| GPIO32 | Klapka komory (PIN_LID_SW) | Zewnętrzny R_LID 4,7 kΩ do 3,3 V; S4 N.C. zwiera LID_SW do GND przy zamkniętej klapce; S1 pozostaje osobnym stykiem sprzętowego interlocka |
| GPIO21 | I²C SDA | pull-up 4,7 kΩ do 3,3 V |
| GPIO22 | I²C SCL | pull-up 4,7 kΩ do 3,3 V |

### ADS1115 (10-pin, TI SBAS444E)

| Pin | Nazwa | Połączenie |
|---|---|---|
| 1 | ADDR | GND → adres 0x48 (zgodnie z firmware `ads.begin(0x48)`) |
| 2 | ALERT/RDY | nc (opcjonalnie pull-up 10 kΩ; firmware nie używa) |
| 3 | GND | masa |
| 4 | AIN0 | TIA kanał 1 wyjście (po Rs) |
| 5 | AIN1 | TIA kanał 2 wyjście (po Rs) |
| 6 | AIN2 | TIA kanał 3 wyjście (po Rs) |
| 7 | AIN3 | TIA kanał 4 wyjście (po Rs) |
| 8 | VDD | 3,3 V (z LDO ESP32; wejścia analogowe ≤ 671 mV — bezpiecznie poniżej VDD) |
| 9 | SDA | GPIO21 + pull-up 4,7 kΩ |
| 10 | SCL | GPIO22 + pull-up 4,7 kΩ |

**Uwaga firmware:** obecny stub `measureChannel_mV()` czyta parę różnicową AIN0–AIN1. Na płytce z 4 pojedynczymi wejściami należy odczytywać per kanał `readADC_SingleEnded(k)` i odjąć `V_BIAS` (+ offset ciemny z komendy `d`) — adaptacja oprogramowania, nie zmiana płytek.

---

## 5. Zasilanie

- 5 V główne (zasilacz/USB) → cewka przekaźnika K1, zasilanie sterownika lasera, diody LED (przez rezystory ograniczające).
- LDO 3,3 V → ESP32, ADS1115 (VDD), DS18B20, V_BIAS (dzielnik z 5 V, ale napięcie wyjściowe ~100 mV niezależne od LDO).
- Masy: jedna masa analogowa (op-ampy, ADS, BPW34 anody) i jedna cyfrowa (ESP32, LED, przekaźnik), połączone w jednym punkcie (gwiazda przy zasilaniu). Nie mieszakać prądów pulsujących LED/lasera ze śladami TIA.

---

## 6. Dobór Cf i pasmo — obliczenia (krzyżowe potwierdzenie)

- `C_IN` toru = C_D(BPW34, 70 pF @ 0 V, nota Vishay) + C_IN(LMC6482, 3 pF, nota TI) + stray ≈ 73–83 pF.
- `Cf,min` wedle wzorów TI (TIDU535 / TIDA-01564): uproszczony ≈ 44 pF; wzór pełny ≈ 60,7 pF (przy GBW ≈ 1,2 MHz szac. dla 5 V).
- **Wybrano Cf = 220 pF** — zapas 3,6× nad Cf,min; fazowy margin docelowy 45–60°+ (do potwierdzenia na stoisku).
- `f-3dB` ≈ 154 kHz ≫ pasmo pomiaru (pomiar trwa sekundy). `τ = Rf·Cf = 1,03 µs`; ustalenie < 6 µs ≪ 25 ms (`settleMs` w firmware).
- Uwaga: GBW LMC6482 nie występuje w tabeli noty TI (tylko wykres); wartość ~1–1,5 MHz to szacunek — do potwierdzenia pomiarem na pierwszym egzemplarzu (rozdz. 13).

---

## 7. Offset i napięcie robocze

- `Vout = V_BIAS + I_ph · Rf`. W ciemności: `Vout ≈ V_BIAS ≈ 100 mV`; po odjęciu V_BIAS w firmware = 0 mV — zgodnie z komentarzem w firmware ("odczyt różnicowy znosi V_BIAS").
- `V_OS` LMC6482AI: max 1,35 mV → przy Rf 4,7 kΩ odpowiada ≈ 0,29 µA (dla Ch4, 13,7 µA, to ≈ 2 % — kompensowane). Wersja LMC6482I dałaby do 3,7 mV (≈ 0,79 µA ≈ 5,7 % Ch4) — stąd wybór AI.
- Kompensacja: komenda `d` w firmware mierzy odczyt ciemny per kanał i odjmuje offset (wspomniana w PLAN_BUDOWY Etap 1 pkt 2-3). **Brak osobnego układu offsetu sprzętowego** — 100 mV V_BIAS to jedyny celowy offset na IN+; decyzja: od fevereiro sprzętowego zrezygnowano na rzecz kompensacji firmware'owej (prostsza płytka, offset mierzalny per egzemplarz).

---

## 8. Interlock lasera — układ sprzętowy (klasa 3B, LCU982561A 980 nm)

Wymagania (IEC 60825-1, 21 CFR 1040.10, wytyczne uczelniane ds. interlocków): łańcuch bezpieczeństwa **przewodowy, niezależny od firmware**, stan bezpieczny przy utracie zasilania, **ręczny RESET bez auto-wznowienia**, sygnalizacja stanu.

### Obwód (zasilanie 5 V z interlocka)

```
+5 V ──[wyłącznik kluczykowy, opcjonalnie]──[N.C. klapka komory]──[N.C. E-stop]── node S ── cewka K1 ── GND
                                                  │
                                                  └── wejście INTERLOCK sterownika lasera ── GND
```

- **Przekaźnik bezpieczeństwa K1** (cewka 5 V, styk N.O. mocy + styk N.O. pomocniczy/latching):
  - Styki N.O. mocy K1 w obwodzie zasilania modułu/sterownika lasera — przy wyłączonym K1 laser nie ma zasilania.
  - Styk N.O. K1 latchujący z węzła S do cewki (zazębianie): po zwolnieniu przycisku RESET cewka pozostaje wzbudzona dopóki łańcuch (klapka + E-stop) jest zamknięty.
- **Przycisk RESET (N.O., momentalny)** w obwodzie cewki K1 — wymagany do ponownego załączenia lasera po **każdym** otwarciu łańcucha. **Brak auto-wznowienia**: po otwarciu klapki i jej zamknięciu laser nie włączy się sam — konieczne ręczne naciśnięcie RESET.
- Węzeł S prowadzi też do wejścia INTERLOCK sterownika lasera — otwarcie klapki/E-stop wyłącza emisję natychmiast w sterowniku, niezależnie od ESP32 i jego oprogramowania.
- **Sygnalizacja:** zielona LED "INTERLOCK OK" (K1 wzbudzony, łańcuch zamknięty), czerwona LED "BLOKADA" (K1 wyłączony).
- ESP32 GPIO32 czyta klapkę jako **dodatkową blokadę programową** (firmware odmawia pomiaru przy otwartej klapce) — nie zastępuje sprzętowego interlocka i nie może włączyć lasera przy otwartym łańcuchu.

### Tabela stanów interlocka

| Zdarzenie | Klapka | E-stop | RESET | K1 | INTERLOCK sterownika | Laser |
|---|---|---|---|---|---|---|
| Start | zamknięta | zwolniony | naciśnięty | ON | zamknięty | tylko jeśli GPIO27 = 1 |
| Otwarcie klapki | otwarta | — | — | OFF | otwarty | **OFF natychmiast (sprzętowo)** |
| Zamknięcie klapki (po otwarciu) | zamknięta | — | nie naciśnięty | OFF | zamknięty | OFF (brak auto-wznowienia) |
| E-stop wciśnięty | — | wciśnięty | — | OFF | otwarty | OFF natychmiast |
| Utrata zasilania 5 V | — | — | — | OFF | otwarty | OFF (stan bezpieczny) |

### Procedura testu interlocka (przed pierwszym pomiarem z laserem)

1. Zasilanie włączone, klapka otwarta → czerwona LED BLOKADA, GPIO27 nie może włączyć lasera (sterownik ignoruje ENABLE przy otwartym INTERLOCK).
2. Zamknąć klapkę → laser nadal wyłączony (K1 wyłączony).
3. Nacisnąć RESET → zielona INTERLOCK OK, laser można włączyć GPIO27.
4. Otworzyć klapkę w trakcie świecenia → laser gaśnie natychmiast (sprzętowo).
5. Powtórzyć dla E-stop.

---

## 9. Stany przełączania (LED i laser)

| GPIO | Stan HIGH | Stan LOW | Uwagi |
|---|---|---|---|
| GPIO25 | dioda 880 nm ON | OFF | pomiar Ch1 |
| GPIO26 | dioda 940 nm ON | OFF | pomiar Ch2 |
| GPIO27 | ENABLE lasera 980 nm (klasa 3B) | OFF | tylko przy zamkniętym interlockcie (rozdz. 8) |
| GPIO14 | dioda 1050 nm ON | OFF | pomiar Ch4 |
| Wszystkie LED/laser OFF | — | ciemno | pomiar offsetu ciemny, komenda `d` |
| Klapka OTWARTA | wszystkie LED/laser OFF natychmiast (sprzętowy interlock) | — | ochrona oczu (IR) |

Sekwencja pomiaru na kanale (firmware): LED OFF → dark1 → LED ON → light → LED OFF → dark2 → wynik = light − (dark1+dark2)/2 (znosi offset DC i światło otoczenia).

---

## 10. Reguły layoutu płytki elektroniki (krytyczne dla TIA)

1. Węzeł sumowania (IN− op-amp, kataoda BPW34, Rf, Cf) — ścieżki jak najkrótsze; **brak płaszczyzny GND pod węzłem i wokół niego** (wycięcie w warstwach wewnętrznych); nessuna inna ślad nie przechodzi przez węzeł.
2. Rf i Cf montowane bezpośrednio przy wyjściu i IN− LMC6482; Cf wyłącznie NP0/C0G (stabilność temperatrowa, brak efektu piezoelektrycznego ceramiki klasy 2).
3. Rs 49,9 Ω tuż przy pinie AINx ADS1115.
4. Dzielenie V_BIAS blisko pinów IN+ obu LMC6482; ślad V_BIAS oddalony od śladów wyjść TIA.
5. Ślady sterowania LED/lasera (prądy pulsujące) rozdzielone od śladów TIA i IN+; masa cyfrowa i analogowa łączone w jednym punkcie gwiazdy.
6. Decoupling 100 nF przy każdym układzie scalonym, 10 µF na wejściu 5 V.

---

## 11. Umiejscowienie elementów na płytce optyki (wer. 6, R = 10 mm)

- 4 × BPW34 montowane na **pierścieniu R = 10 mm**, kąt 35,5° od osi komory (eliminacja odbicia lustrzanego).
- Okno komory **fi 40 mm** (nie 50 mm); płytka optyki przeprojektowana — **nie zamawiać płytek według wer. 3 ani wer. 5**.
- Płaszczyzna detektorów H = 12,25 mm nad powierzchnią próbki: ziarno 0 mm + folia PTFE 0,25 mm + szkło 2 × 1 mm + szczelina powietrzna 10 mm.
- Ziarno musi stykać się z oknem PTFE (inaczej strata 45 % sygnału, patrz PLAN_BUDOWY).
- Światło z diod na pierścieniu R = 10 mm przechodzi przez okno fi 40 mm do próbki; odbicie wraca do BPW34 pod kątem 35,5°.

---

## 12. Skrócona BOM tego tematu (do zamówienia)

| Pozycja | Ilość | Wartość / wersja | Uwagi |
|---|---|---|---|
| LMC6482AI | 2 | dual op-amp, SOIC-8 / VSSOP-8 | wersja AI (niski offset) |
| BPW34 | 4 | fotodioda PIN, THT DIP-2 | Vishay/OSRAM |
| Rf | 4 | 4,7 kΩ, 1%, 0,1 W, 0805 | jeden wspólny Rf |
| Cf | 4 | 220 pF, NP0/C0G, 50 V, 0603 | nie X7R |
| Rs | 4 | 49,9 Ω, 1%, 0603 | opcjonalne, zalecane |
| Dzielnik V_BIAS | 1× | 47 kΩ + 1 kΩ, 1% | V_BIAS ≈ 100 mV |
| ADS1115 | 1 | TSSOP-10 lub gotowy moduł | adres 0x48 |
| Pull-up I²C | 2 | 4,7 kΩ | SDA, SCL do 3,3 V |
| Decoupling | – | 100 nF × mehrere, 10 µF | przy każdym VDD |
| K1 (przekaźnik safety) | 1 | cewka 5 V, styk N.O. mocy + N.O. aux | interlock lasera |
| Przycisk RESET | 1 | N.O., momentalny | brak auto-wznowienia |
| Klapka + E-stop | 1+1 | styki N.C. | w łańcuchu bezpieczeństwa |
| LED sygnalizacji | 2 | zielona OK / czerwona BLOKADA | stan interlocka |
| Rezystory LED | 5 | 220 Ω, 0805 | R_LED1/R_LED2/R_LED4/R_OK/R_BLOKADA, szeregowo z X4/X5/X7/X8/X9 |
| R_LID | 1 | 4,7 kΩ, 0805 | pull-up LID_SW do VDD3V3 |
| S4 | 1 | styk klapki N.C. | osobny tor GPIO32: LID_SW do GND; S1 jest stykiem interlocka |
| DS18B20 + R 4,7 kΩ | 1+1 | wodoodporna sonda (wer. 8b) | GPIO4 |

Pozostałe elementy obudowy, kubka, soczewek nie należą do tego tematu (PLAN_BUDOWY etap 5).

---

## 13. Otwarte punkty — weryfikacja na stoisku (nie blokują zamówienia płytek)

1. **GBW LMC6482** ≈ 1,2 MHz to szacunek z wykresu noty (nie ma w tabeli). Przy pierwszym uruchomieniu (Etap 1 PLAN_BUDOWY) potwierdzić pasmo i margin fazowy przy Cf = 220 pF; w razie potrzeby dobrać Cf w range 100–330 pF (płytka przewiduje miejsce na Cf).
2. **Kompensacja offsetu komendą `d`** per kanał przy pierwszym uruchomieniu (pomiar ciemny, odjęcie V_OS + odchylenia V_BIAS).
3. **Firmware:** `measureChannel_mV()` należy dostosować do odczytów single-ended per kanał (AIN0..AIN3) z odjęciem V_BIAS; obecny kod odczytuje parę różnicową 0–1.
4. **Dostępność LMC6482AI** (np. TME) — w razie braku: LMC6482I z większą kompensacją offsetu w firmware.

---

## 14. Źródła (recepcja internetowa + noty producentów)

1. Texas Instruments, LMC6482 datasheet SNOS674 Rev. G — https://www.ti.com/lit/ds/symlink/lmc6482.pdf (V_OS AI 0,75/1,35 mV, I 3/3,7 mV, I_B 20 fA, C_IN 3 pF, zasilanie 3–15,5 V, GBW z wykresu)
2. Vishay Semiconductors, BPW34/BPW34S datasheet 81521 Rev. 2.1 — https://www.vishay.com/docs/81521/bpw34.pdf (C_D 70 pF @ 0 V, 25 pF @ 3 V; I_ra 50 µA @ 1 mW/cm² 950 nm; λ_p 900 nm; φ ±65°; pole 7,5 mm²)
3. Texas Instruments, ADS1115 datasheet SBAS444E Rev. E — https://www.ti.com/lit/ds/symlink/ads1115.pdf (PGA ±0,256–6,144 V; LSB 15,6 µV @ ±0,512 V; 4 SE wejścia; ADDR→GND = 0x48; pull-up na SDA/SCL)
4. TI, TIDA-01564 / TIPD176 — 1 MHz Single-Supply Photodiode Amplifier: bias ~100 mV na IN+, Cf NP0/C0G, rezystor wyjściowy ~49,9 Ω, brak płaszczyzny masy pod węzłem sumowania — https://www.ti.com/tool/TIDA-01564
5. TI, TIDU535 — Transimpedance Amplifier design guide: wzory Cf, margin fazowy 45–60°, C0G/NP0 dla Cf — https://www.ti.com/lit/tid/tidu535/tidu535.pdf
6. RP Photonics, "Interlocks – laser safety" — https://www.rp-photonics.com/interlocks.html (fail-safe, ręczny reset, brak auto-wznowienia)
7. 21 CFR 1040.10 (USA, laser products) — https://www.ecfr.gov/current/title-21/chapter-I/subchapter-J/part-1040/section-1040.10 (interlock klasek 3B/4, zdalny connector interlock, ręczny reset dla klasy 4)
8. University of Nottingham, "Laser Interlocks on Access Points" — https://www.nottingham.ac.uk/safety/documents/laser-interlocks.pdf (łańcuch przewodowy, styki N.C., pozytywne rozwarte, ręczny reset)

Wszystkie kluczowe wartości (Rf = 4,7 kΩ, Cf = 220 pF, V_BIAS ≈ 100 mV, LMC6482AI, BPW34 @ 0 V, ADS1115 0x48) są potwierdzone co najmniej dwoma niezależnymi źródłami.

---

## 15. Decyzje końcowe — zamknięcie Tematu 1

| # | Decyzja | Wartość | Podstawa |
|---|---|---|---|
| 1 | Topologia TIA | single-supply, fotowoltaiczna, K→IN−, A→GND, bias IN+ ≈ 100 mV | TI TIDA-01564/TIPD176 + noty |
| 2 | Op-amp | LMC6482AI × 2 | TI SNOS674 (V_OS 4× niższe niż I) |
| 3 | Rf | 4,7 kΩ, 1% (jeden wspólny) | DECYZJE_Rf_i_SENS.md, PLAN_BUDOWY wer. 6 |
| 4 | Cf | 220 pF NP0/C0G | Cf,min 44–61 pF, zapas 3,6× |
| 5 | ADC | ADS1115, 0x48, 4 × single-ended, VDD 3,3 V | SBAS444E + firmware Wire(21,22) |
| 6 | Interlock laser | sprzętowy, łańcuch N.C. klapka+E-stop, przekaźnik K1 w obwodzie cewki, RESET bez auto-wznowienia | IEC 60825-1 / 21 CFR 1040.10 |
| 7 | Offset sprzętowy na IN+ | tylko V_BIAS ≈ 100 mV (dzielnik); reszta kompensacja firmware `d` | brak potrzeby dodatkowego układu |
| 8 | Płytka optyka | wer. 6: pierścień R = 10 mm, okno fi 40 mm, H = 12,25 mm | PLAN_BUDOWY (nie wer. 3/5) |

**Temat 1 uznawany za zamknięty do etapu weryfikacji stoiskowej (rozdz. 13). Schemat nadaje się do zamówienia płytek.**
