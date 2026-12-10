# NIR TIA — projekt PCB KiCad (placement + routing częściowy)

`NIR_TIA_DRAFT.kicad_pcb` jest szkicem zbudowanym z poprawionej netlisty: 49 referencji, w tym S4. Netlista wejściowa jest w `../dokumentacja/netlist_TIA.kicad_net`; `build_board.py` generuje PCB z jej pad-to-net connections.

## Zawartość bieżącego szkicu

- 49 footprintów (U1–U3, D1–D4, R1–R13, R_LID, pięć R_LED, C1–C9, K1, S1–S4, X1–X9).
- Obrys 80 × 60 mm, wstępna strefa GND na B.Cu oraz 4 keepouty B.Cu otaczające trasy SUM.
- Częściowe trasowanie: bezpośrednie krótkie odcinki SUM1–SUM4 i pętle sprzężenia FB1–FB4, plus odprowadzenia GND: 34 segmenty i 14 vias.
- `NIR_TIA_DRAFT.kicad_dru`: reguły minimum 0,20 mm ścieżka/clearance, otwór 0,30 mm, annular ring 0,12 mm.

## Dlaczego w poprawionej kopii jest 34 wpisy sieci, a nie 30

Pobrana netlista deklarowała 30 wpisów (z netem 0), ale miała R10.2 jednocześnie w `GND` i `ADDR_GND`; te nazwy reprezentują jedną fizyczną masę. Po scaleniu aliasu pozostaje o jeden wpis mniej. Jednocześnie źródło miało oba pady każdego rezystora LED na jednej sieci, co zwierało rezystory. Rozdzielenie pięciu rezystorów szeregowych wymaga pięciu dodatkowych sieci (GPIO→R oraz R→anoda). W rezultacie poprawiona lokalna netlista ma **33 nazwane sieci plus pustą sieć 0 = 34 wpisy**. Zachowanie „30” wymagałoby błędnej topologii, która omija rezystory.

## Zanim można dokończyć / wyprodukować PCB

1. **Placement/footprinty są nadal wstępne.** Geometrie są osadzone w PCB jako uproszczone kształty, nie zweryfikowane footprinty bibliotek. Szczególnie K1 i S1–S4 muszą zostać dopasowane do konkretnych części i wymiarów producenta (aktualne źródła nie potwierdzają numeru TME przekaźnika ani mechaniki przycisków/styków).
2. D1–D4 zostały przesunięte blisko odpowiednich wejść, aby SUM mieściły się w krótkim odcinku, ale położenie trzeba sprawdzić względem geometrii optycznej wer. 6 i mechaniki obudowy.
3. **Pozostałe sieci są nieroutowane:** V_BIAS, zasilania, wszystkie AIN, I²C, pull-upy, S4/LID_SW, interlock, RESET, LED i złącza. Ground zone wymaga refill w KiCad i sprawdzenia wysp/powrotów.
4. **DRC KiCad 9.0.9 został uruchomiony; nie przeszedł.** Raport: `reports/DRC_report.txt`, kod wyjścia: `reports/DRC_exit_code.txt`. Wykryto 216 naruszeń, w tym 81 niepołączonych padów, zwarcia między sieciami, naruszenia odstępów/otworów, keepoutów, solder mask, 14 niepodłączonych via oraz błędy/ostrzeżenia footprintów i silk. Samo zakończenie zadania Actions nie oznacza poprawnego DRC; workflow jest ustawiany tak, by kończyć się błędem przy niezerowym kodzie DRC.
5. Nie wygenerowano Gerberów/Excellon ani ZIP-a — nie należy tego robić przed pełnym routingiem, weryfikacją footprintów i DRC.
6. **S4** jest osobnym stykiem LID_SW–GND; R_LID podciąga LID_SW do 3,3 V. Ten tor jest elektrycznie oddzielony od sprzętowego interlocka S1/S2.
7. Sprawdź wartość 220 Ω z rzeczywistymi emiterami i dopuszczalnym prądem GPIO/LED; jeśli wymagany prąd jest większy, użyj drivera tranzystorowego i przelicz rezystory.

## Kolejność dalszej pracy

1. Otworzyć `NIR_TIA_DRAFT.kicad_pcb` w KiCad, zamienić uproszczone footprinty na biblioteczne/mechanicznie zweryfikowane i potwierdzić orientację pinów.
2. Dokończyć routing SUM1–SUM4 i pętle FB, sprawdzić ich długości oraz keepouty; następnie V_BIAS, AIN, I²C, zasilania, S4/LID_SW, interlock, LED i pozostałe sygnały.
3. Dodać ścieżki/vias GND pod wszystkie pady SMD i sprawdzić wypełnienie B.Cu.
4. Uruchomić ERC/DRC i osiągnąć 0 błędów/niepołączonych sieci, ręcznie ocenić każde ostrzeżenie.
5. Dopiero potem plotować Gerber X2 i Excellon, otworzyć je w GerbView i zapakować do ZIP.
