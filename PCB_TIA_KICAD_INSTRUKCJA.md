# Instrukcja utworzenia PCB czujnika NIR TIA w KiCad

## Status wejścia i zakres

Źródła były na wskazanym przez użytkownika branchu `arena/b6b60e59-sterownik-pieca-c-o`, nie w pierwotnym checkoutcie bieżącego brancha. Pobrałem je bez przełączania bieżącego brancha i umieściłem kopie w `dokumentacja/`. Zaktualizowana netlista zawiera 49 referencji. Po rozdzieleniu pięciu gałęzi LED przez rezystory szeregowe i scaleniu `ADDR_GND` z `GND` ma 33 nazwane sieci plus pustą sieć 0 (34 wpisy), więc liczba „30 sieci” z instrukcji jest nieaktualna.

W katalogu `nir_tia_pcb/` jest plik KiCad z 49 footprintami, placementem i częściowym routingiem lokalnych pętli SUM/FB oraz krótkich odprowadzeń GND. Pozostałe sieci nadal są nieroutowane i DRC nie został wykonany. Netlista zawiera S4 na LID_SW, pull-upy i rezystory LED. Szczegóły topologii oraz rozbieżności liczby sieci są w `nir_tia_pcb/README.md`. Pliku nie wolno traktować jako produkcyjnego.

Niniejszy dokument pozostaje instrukcją kontynuacji; współrzędne i footprinty wynikają z `LAYOUT_PCB_TIA.md`, lecz elementy o nieznanym modelu mechanicznym nadal wymagają zatwierdzenia.

## 0. Warunki wstępne i przegląd elektryczny

1. Utwórz/otwórz projekt KiCad zawierający schemat i netlist. Użyj tej samej głównej wersji KiCad dla schematu i PCB (zalecane KiCad 8 lub 9).
2. Potwierdź, że zaktualizowana netlista ma **49 unikalnych referencji**. Po dodaniu pięciu rezystorów szeregowych LED trzeba mieć pięć osobnych sieci po stronie anody; dlatego liczba poprawnych wpisów sieci to 33 nazwane plus pusty net 0 (34), a nie 30.
3. Porównaj listę referencji z BOM-em i schematem. K1, S1–S3, ESP32 i złącza nadal wymagają potwierdzenia rzeczywistych części/footprintów. Wszystkie 49 pozycji muszą mieć footprint zweryfikowany mechanicznie lub być jawnie oznaczone jako nie montowane.
4. Zweryfikuj mapowanie pinów, a nie tylko nazwy sieci: LMC6482 SOIC-8 (A: OUT 1, IN− 2, IN+ 3; B: IN+ 5, IN− 6, OUT 7), ADS1115 TSSOP-10, BPW34 oraz wyprowadzenia przekaźnika. Koniecznie sprawdź numery pinów w symbolach i footprintach w podglądzie 3D.
5. **Istotna uwaga o polaryzacji/biasie:** anoda BPW34 do GND, a katoda do węzła IN−, przy IN+≈100 mV oznacza w przybliżeniu 100 mV różnicy polaryzującej fotodiodę (wirtualny potencjał wejścia jest w pobliżu IN+). To nie jest ścisły tryb fotowoltaiczny przy 0 V. Uzgodnij z projektantem, czy wymagany jest bias ~100 mV, czy rzeczywiście 0 V na fotodiodzie; nie zmieniaj tego bez zatwierdzenia.
6. Sprawdź, czy zasilanie, zakres wspólny wejść/wyjść op-ampów, zakres ADC, RESET i logika interlocka są zgodne z całym systemem. PCB nie zastępuje przeglądu bezpieczeństwa lasera klasy 3B. Interlock musi być sprzętowy, fail-safe i zweryfikowany pomiarami.

## 1. Konfiguracja projektu i import netlisty

### Wariant zalecany: netlista generowana ze schematu

1. Otwórz schemat w **Schematic Editor**.
2. Użyj `Tools → Assign Footprints…` i przypisz/zweryfikuj footprint każdej referencji. Dla opisanych elementów punkty wyjścia to: LMC6482 `Package_SO:SOIC-8_3.9x4.9mm_P1.27mm`, ADS1115 `Package_SO:TSSOP-10_3x3mm_P0.5mm`, rezystory 0805/0603 oraz kondensatory zgodnie z BOM. Nazwy bibliotek mogą się różnić między wersjami KiCad — wybieraj według wymiarów producenta, nie samej nazwy.
3. Uruchom ERC, napraw błędy i ponownie sprawdź numery pinów oraz nazwy sieci.
4. Otwórz PCB Editor i użyj `Tools → Update PCB from Schematic…` (F8). Zastosuj aktualizację, sprawdź raport, a następnie zapisz płytkę. To jest preferowana metoda, ponieważ schemat pozostaje źródłem prawdy.

### Wariant: otrzymana osobna netlista `.kicad_net`

1. Otwórz PCB Editor, utwórz/zapisz plik `.kicad_pcb` w katalogu projektu.
2. Wybierz `File → Import Netlist…` (w zależności od wersji pozycja może znajdować się w menu **Tools**).
3. Wskaż `netlist_TIA.kicad_net`, wykonaj odczyt i przejrzyj raport.
4. Zaimportuj komponenty i sieci. Nie akceptuj bez sprawdzenia ostrzeżeń o brakujących footprintach, nieznanych referencjach lub niezgodnych padach.
5. Umieść elementy tymczasowo poza obrysem, zapisz i ponownie otwórz plik, aby upewnić się, że import został zachowany.
6. Jeśli netlista została wygenerowana ze schematu, w przyszłości aktualizuj PCB przez `Update PCB from Schematic`; ręczne importowanie starej netlisty może nadpisać lub rozjechać przypisania.

Po imporcie sprawdź **Net Inspector**/wybór sieci dla SUM1–SUM4, OUT1–OUT4, wejść ADS1115, V_BIAS, zasilania, GND oraz SDA/SCL. Upewnij się, że nie ma niezamierzonych osobnych sieci `GND`, `AGND` i `DGND` bez zaplanowanego połączenia.

## 2. Ustawienia płytki, obrysu i reguł DRC

1. W Board Setup ustaw dwie warstwy miedzi: `F.Cu` i `B.Cu`; laminat FR-4 1,6 mm, miedź 1 oz należy później wpisać także w dokumentacji zamówienia.
2. W `Edge.Cuts` narysuj zamknięty prostokąt **80 × 60 mm** (np. x=0…80, y=0…60). Zachowaj margines montażowy pod otwory i złącza; otwory mocujące dodaj tylko wtedy, gdy ich położenie jest znane.
3. W `Board Setup → Design Rules → Constraints` ustaw co najmniej: minimalna szerokość ścieżki 0,20 mm, minimalny odstęp 0,20 mm, minimalny otwór przelotki 0,30 mm. Dla produkcyjności zastosuj większe wartości, jeśli pozwalają na to obudowy i fabryka.
4. Utwórz klasy sieci (Net Classes):
   - `DEFAULT`: clearance 0,20 mm, track 0,20 mm, via drill 0,30 mm (zgodnie z ograniczeniami zamówienia).
   - `SUMMING`: sieci SUM1–SUM4, bez vias w krytycznych odcinkach; utrzymuj możliwie krótko i z dala od sygnałów cyfrowych.
   - opcjonalnie zasilania: szerokości dobierz do prądu i długości ścieżki, nie pozostawiaj automatycznie 0,20 mm dla prądów przekaźnika/lasera.
5. Wybierz docelową klasę fabryki PCB i zweryfikuj jej minimalne parametry, tolerancje wiercenia oraz wymagania dotyczące maski i solderpaste. Reguły KiCad nie mogą być luźniejsze niż możliwości wybranej fabryki.

## 3. Rozmieszczenie (placement)

Przyjmij poniższy orientacyjny układ funkcjonalny na płytce 80 × 60 mm. Współrzędne są punktami startowymi w mm, liczone od lewego dolnego narożnika obrysu; dopasuj je do faktycznych footprintów, pinów i złączy. Użyj narzędzia `M` do przesuwania, `R` do obrotu; na początku nie obracaj footprintów bez kontroli numeracji padów.

| Obszar | Orientacyjne położenie | Zasada |
|---|---:|---|
| D1–D4 / wejście optyczne | x≈8–18, y≈12–48 | Fotodiody i wejścia czterech kanałów od strony optycznej; zachować kolejność kanałów i możliwość montażu optyki. Długość od katody do IN− minimalna. |
| U1 + R1–R2/C1–C2 | x≈25–38, y≈17–28 | Kanały 1–2; Rf/Cf przy odpowiednich pinach OUT/IN−, bez przelotek w pętli. |
| U2 + R3–R4/C3–C4 | x≈25–38, y≈34–45 | Kanały 3–4; analogicznie do U1. |
| U3 ADS1115 + R5–R8 | x≈51–65, y≈25–38 | ADS blisko op-ampów; Rs bezpośrednio przy pinach AINx ADS1115, wejściowa ścieżka od TIA krótka. |
| V_BIAS / wejście analogowe | x≈39–50, y≈28–34 | R9/R10 blisko op-ampów; node V_BIAS krótki i filtrowany zgodnie ze schematem. |
| zasilanie, pull-upy, złącza | x≈62–77, y≈5–23 | Oddziel obszar cyfrowy i wejście zasilania od węzłów SUM; dopasuj do rzeczywistych footprintów i kierunku przewodów. |
| K1, S1–S3, interlock | strefa przy krawędzi, poza analogową | Ustal złącza i odstępy według napięć/prądów oraz wymagań bezpieczeństwa; trasy prądowe nie mogą przebiegać pod TIA. |

Rozmieść następnie pozostałe elementy zgodnie ze schematem: C5–C8 przy pinach zasilania odpowiednich układów, C9 przy wejściu 5 V, R11/R12 przy magistrali i źródle VDD3V3, R13 przy DS18B20. Przy każdym układzie kondensator 100 nF ma mieć krótkie połączenie do pinów zasilania i GND (najlepiej kondensator po stronie elementów, z krótkim via GND przy padzie).

### Krytyczny detal TIA

- R1–R4 (4k7) oraz C1–C4 (220 pF) muszą tworzyć równoległe sprzężenie **bezpośrednio między wyjściem danego wzmacniacza i jego wejściem odwracającym**. Ułóż je przy właściwych pinach, minimalizując obwód OUT–Rf/Cf–IN−. Prowadzenie nieodwracającego biasu, wyjścia do ADC ani innych sygnałów nie może wchodzić do tego małego obszaru.
- BPW34: zgodnie z uzgodnioną polaryzacją katoda do właściwego SUMx/IN−, anoda do GND. Sprawdź symbol i pin 1/pin 2 footprintu względem dokumentacji BPW34 przed zatwierdzeniem.
- Zachowaj pętle feedback jako krótkie, szerokość zwykle 0,20–0,25 mm wystarcza dla sygnału, ale ważniejsza jest minimalna długość i małe pole pętli.

## 4. Routing

1. Ustaw widok ratsnest (`Show ratsnest`) i prowadź po jednej grupie funkcjonalnej. Nie zaczynaj od ścieżek cyfrowych.
2. Poprowadź SUM1–SUM4 jako pierwsze: fotodioda → pin IN− oraz sprzężenie Rf/Cf → OUT. Docelowo każdy odcinek węzła sumującego ma mieć **≤5–8 mm**; unikaj via, testpointów, odgałęzień i równoległego prowadzenia z zegarem/I²C/wyjściami cyfrowymi.
3. W `B.Cu` utwórz strefę GND, ale dodaj keepout miedzi pod każdym węzłem sumującym: promień/odstęp co najmniej **3 mm od ścieżki/pada SUM**. Należy uwzględnić wszystkie warstwy miedzi, więc jeśli F.Cu ma strefę GND, tam także wstaw keepout. Nie wycinaj bez potrzeby całej masy pod wzmacniaczem — wycięcie dotyczy czułego węzła i jego okolicy.
4. Poprowadź wyjścia OUT1–OUT4 do Rs i dalej do AIN0–AIN3. Ułóż Rs tuż przy pinach AINx ADS1115, nie przy op-ampie. Zweryfikuj przypisanie kanał↔AIN w netliście.
5. Poprowadź V_BIAS z dzielnika R9/R10 do wszystkich pinów IN+. Trzymaj tę sieć z dala od węzłów SUM i nie łącz jej z kanałami ADC.
6. Poprowadź zasilanie i decoupling. C5–C8 muszą być przy właściwych pinach zasilania; połączenie kondensator–pin oraz kondensator–GND powinno być krótkie. C9 umieść przy wejściu 5 V. Nie prowadź prądów K1/lasera przez cienkie ścieżki masy analogowej.
7. Poprowadź SDA/SCL, adres ADS1115 (ADDR do GND dla 0x48) i pozostałe sygnały sterujące na `F.Cu`, zachowując dystans od SUM1–SUM4. Warto unikać prowadzenia szybkich sygnałów na `B.Cu`, jeśli ta warstwa ma stanowić ciągłą referencję GND.
8. Zaplanuj powrót prądu. Na dwóch warstwach nie da się mieć jednocześnie dowolnie podzielonych AGND/DGND i nieprzerwanej płaszczyzny odniesienia. Preferowane jest spójne GND z kontrolowanym punktem zbiegu/trasą prądów analogowych i cyfrowych, albo jawne AGND/DGND połączone jednym zatwierdzonym punktem (net-tie/0 Ω zgodnie ze schematem). Nie twórz szczeliny, która wymusza powrót prądu pod czułym wejściem.
9. Obwód safety interlock poprowadź fizycznie odseparowany od toru pomiarowego. Dobierz szerokości do prądu i użyj footprintów o odpowiednim napięciu/prądzie; zachowaj odstępy dla danego napięcia i wymagań normatywnych. Zgodność z wymogami bezpieczeństwa musi zostać zweryfikowana osobno.
10. Używaj vias tylko tam, gdzie nie pogarszają pętli krytycznej. Dla każdej sieci kontroluj aktualny ratsnest i po zakończeniu uruchom ponownie strefy (`B`).

## 5. Płaszczyzna GND i gwiazda

1. Dodaj strefę `GND` na `B.Cu` obejmującą płytkę, z clearance nie mniejszym niż DRC. Zastosuj termiki dla łatwego lutowania, z wyjątkiem miejsc wymagających bezpośredniego połączenia.
2. Wstaw keepout pod SUM1–SUM4 (miedź, przelotki i strefy; minimum 3 mm od krytycznego węzła). Obejrzyj wynik po wypełnieniu stref i w podglądzie 3D; wąskie „języki” miedzi nie mogą wchodzić w keepout.
3. Ustal jeden zatwierdzony punkt połączenia masy analogowej i cyfrowej. Jeśli netlista ma jeden wspólny net `GND`, zaprojektuj geometrię tak, aby prądy cyfrowe nie przepływały przez masę wejścia TIA. Jeśli są oddzielne `AGND`/`DGND`, połącz je w jednym punkcie elementem/footprintem zatwierdzonym w schemacie. Nie zmieniaj nazw ani połączeń wyłącznie w PCB.
4. Dodaj via stitching GND tylko poza czułymi obszarami i nie w keepoutach. Sprawdź, czy każdy pin GND ma rzeczywistą drogę do płaszczyzny.

## 6. Kontrola DRC i przegląd przed produkcją

1. Uzupełnij wszystkie footprinty i przypisania sieci; usuń wszystkie pozostałe airwire. Pusta lista połączeń nie oznacza jeszcze poprawnego routingu analogowego.
2. Uruchom `Inspect → Design Rules Checker…` z włączonymi kontrolami unconnected items, clearance, width, hole-to-hole, silkscreen, maski i krawędzi.
3. Docelowo: **0 błędów DRC**. Ostrzeżenie można zaakceptować wyłącznie po sprawdzeniu i dodaniu konkretnego, lokalnego wyjątku/komentarza; nie wyłączaj globalnie reguły, żeby „wyczyścić” raport.
4. Osobno sprawdź checklistę:
   - [ ] obrys `Edge.Cuts` jest zamknięty i ma 80 × 60 mm;
   - [ ] strefa B.Cu GND jest wypełniona, keepouty SUM1–SUM4 mają ≥3 mm;
   - [ ] każdy węzeł sumujący ma odcinek ≤5–8 mm, bez via i odgałęzień;
   - [ ] Rf/Cf są fizycznie bezpośrednio przy właściwych pinach OUT i IN−;
   - [ ] katoda/anoda BPW34 są zgodne z zatwierdzonym schematem;
   - [ ] Rs 49R9 są przy właściwych pinach AINx;
   - [ ] decoupling 100 nF leży bezpośrednio przy każdym IC;
   - [ ] masa ma jeden zaplanowany punkt połączenia analog/cyfrowa i ciągły powrót prądu;
   - [ ] ADDR ADS1115 jest do GND, SDA/SCL i zasilanie są zgodne z netlistą;
   - [ ] obwód K1/S1–S4 jest fail-safe oraz oddzielony od wejść TIA;
   - [ ] footprinty i orientacja BPW34, złączy, przekaźnika oraz IC zostały sprawdzone w 3D i z dokumentacją producentów;
   - [ ] wykonano przegląd Gerberów/Excellon w niezależnym Gerber Viewer.
5. Wygeneruj podgląd 3D i sprawdź kolizje mechaniczne, dostęp do śrub/otworów, wysokość elementów, polaryzację i kierunek złączy. Sprawdź także margines miedzi od krawędzi.
6. Zachowaj raport DRC razem z wersją projektu i dokumentacją zamówienia. Przed zamówieniem wykonaj ERC schematu i porównaj ponownie PCB z aktualną netlistą.

## 7. Gerbery, Excellon i ZIP

1. Zapisz projekt i uruchom `File → Plot…` w PCB Editor.
2. Format: **Gerber**. Zaznacz warstwy potrzebne fabryce, minimum dla typowej płytki dwuwarstwowej:
   - `F.Cu`, `B.Cu`
   - `F.Mask`, `B.Mask`
   - `F.Silkscreen`, `B.Silkscreen` (jeśli używana)
   - `F.Paste`, `B.Paste` (dla szablonów pasty; można pominąć, jeśli fabryka ich nie chce)
   - `Edge.Cuts`
3. Użyj rozsądnego formatu współrzędnych (np. 4.6), włącz generowanie plików osobno dla warstw. Nie plotuj warstw technicznych `Dwgs.User`/`Comments` jako warstw miedzi produkcyjnej.
4. Kliknij `Generate Drill Files…`: format **Excellon**, jednostki mm, osobne otwory PTH/NPTH (jeśli fabryka tego wymaga), mapę wierceń PDF lub SVG jako materiał kontrolny. Zweryfikuj, czy otwory 0,3 mm są ujęte poprawnie i czy otwory montażowe są PTH albo NPTH zgodnie z projektem.
5. Otwórz wszystkie warstwy w `Gerber Viewer` i sprawdź obrys, maskę, solderpaste, oznaczenia polaryzacji i wiercenia. Nie polegaj wyłącznie na podglądzie PCB Editor.
6. Umieść pliki Gerber i Excellon w osobnym katalogu wydania (np. `fab/gerber/`), dołącz raport DRC oraz README z wymiarami, grubością, miedzią i wykończeniem. Spakuj zawartość tego katalogu do **jednego ZIP-a**; unikaj pakowania katalogu projektu z plikami tymczasowymi.

## Wynik

W repozytorium jest `nir_tia_pcb/NIR_TIA_DRAFT.kicad_pcb` z footprintami 49 referencji, częściowym routingiem lokalnych pętli SUM/FB i keepoutami GND. Nie przeszedł DRC (nie uruchomiono go), pozostałe sieci nie są trasowane, a LID_SW wymaga osobnego styku. Nie generowałem Gerberów. Dokończ routing, uruchom ERC/DRC w KiCad i dopiero potem sprawdź oraz spakuj pliki produkcyjne.