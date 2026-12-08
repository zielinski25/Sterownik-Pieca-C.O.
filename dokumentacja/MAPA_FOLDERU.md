# Czujnik NIR - mapa folderu `dokumentacja/`

Ten folder JEST w gicie (53 pliki, ~2,1 MB - decyzja z 7.12.2026: git jako
TRZECIA kopia, bo chmury ograniczaja liczbe wgranych plikow). Poza gitem sa
tylko `__pycache__/` i `*.pyc`. Zyje tez jako lustro na Google Drive +
Dropbox. Zeby nie zrobic sobie smietnika drugi raz - kazdy plik ma tu swoje
miejsce.

## Poziom glowny - TYLKO rzeczy potrzebne do pracy

**Wynik (6 PDF-ow, 80 stron, nie edytuje sie ich recznie):**
```
00_KARTA_KATALOGOWA_elementy_czujnika_NIR.pdf      17 s.   85 897 B   karta + BOM
01_PROJEKT_OBUDOWY_i_KUBKA_POMIAROWEGO.pdf         14 s.  503 641 B   obudowa, rys. 1-4
02_AUDYT_i_SYMULACJA_czujnika_NIR.pdf              17 s.  307 947 B   audyt + symulacja
03_BILANS_DOKLADNOSCI.pdf                          14 s.   81 783 B   budzet bledu
04_ODPOWIEDZ_NA_AUDYT.pdf                          11 s.   71 879 B   22 punkty + autokorekta
05_RAPORT_BADANIA_MODELU.pdf                        7 s.   55 452 B   degeneracja kanalow
```

Wersje w stopkach: 00 wer. 8, 01 wer. 8, 02 wer. 8, 03 wer. 8, 04 wer. 2,
05 wer. 1. Kazdy dokument ma DOKLADNIE JEDEN numer wersji, w stopce.

**Zrodla do PDF-ow - 7 generatorow (ASCII, fpdf2):**
```
make_pdf.py          -> 00     (uruchamiac Z KATALOGU GLOWNEGO repo!)
make_obudowa.py      -> 01
make_audyt.py        -> 02     (na koncu exec'uje rozdz11.py)
rozdz11.py           -> rozdzial 11 audytu (11.1 ... 11.8)
make_czulosc.py      -> 03
make_odpowiedz.py    -> 04     (odpowiedz na audyt zewnetrzny v3)
make_raport.py       -> 05     (raport z badania modelu - degeneracja)
```

**Silnik liczbowy (importowany przez generatory):**
```
stale_projektu.py    -> JEDNO ZRODLO PRAWDY: liczby optyczne wer. 8
                        (R_DIOD, Z_DIOD, R_WIN, RHO_ZIARNA, D_PTFE, D_SZKLA,
                        Rf, SENS_REL) + kontrola zgodnosci z optyka_mc
optyka_mc.py         -> PRAWDZIWA geometria obudowy: MC fotonowy +
                        calka po siatce + analityka, przeglad wariantow
mc_optyka.py         -> Monte Carlo osiowy, 400 000 promieni (kontrola)
mc_plamka.py         -> HISTORYCZNY (wer. 8): wzor + MC, ale Rf per kanal
                        i PGA +-1,024 V sa wycofane; nieuzywany przez generatory
symulacja_czujnik.py -> budzet optyczny, fotoprady, 2 wykresy
degeneracja.py       -> badanie nierozrozinalnosci kanalow (dok. 05)
widma_zrodel.py      -> calka po widmie zrodel (FWHM z not producentow)
```

**Wazne:** liczby optyczne NIE sa wpisywane recznie do generatorow.
Biora sie ze `stale_projektu.py`, ktory wola `optyka_mc.py`. Jesli zmieniasz
geometrie - zmien `R_DIOD`, `Z_DIOD`, `R_WIN`, `D_PTFE` w `stale_projektu.py`
i przegeneruj WSZYSTKIE szesc dokumentow, inaczej liczby sie rozjada
(dokladnie tak stalo sie cztery razy przed tura 55).

Od wer. 8 `stale_projektu.py` przy uruchomieniu SAM sprawdza, czy suma
warstw (PTFE + szklo + powietrze) daje `optyka_mc.H_DET`, i konczy sie
kodem 1 przy rozjezdzie. Grubosc PTFE nie moze juz dryfowac niezauwazenie.

**Kontrola spojnosci (uruchamiac PO kazdej zmianie liczb):**
```
test_spojnosci.py    -> 41 kontroli, kod wyjscia 0 = OK
                        python3 dokumentacja/test_spojnosci.py
_weryfikator.py      -> czyta GOTOWE PDF-y i porownuje kazda liczbe
                        w tabelach z modelem (88 komorek w 6 PDF-ach)
```
Bloki: (1) geometria plamki - analityka `A/(3 pi h^2)` vs Monte Carlo,
z odrzuconymi blednymi wzorami jako strazakami; (2) R w tabeli kanalow
policzone przy `RHO_ZIARNA` = 1,35, nie przy nasypowej 0,78; (2b) stos
warstw = 12,25 mm, PTFE 0,25, R_WIN 20, diody R 10 / z 14 / 35,5 st.;
(3) fotoprady zgodne z PDF-ami co do 0,15 uA; (3b) stale w firmware
(`I_TYP_uA`, `Rf_ohm`) zgodne z projektem; (3c) rozdz. 9 dok. 03 jest
zapisem bledu H = 12,00 mm i jego wnioski MUSZA byc identyczne dla 12,25 mm;
(4) Rf 4,7 kOhm, PGA 0,512 V, zaden kanal nie przekracza zakresu;
(5) wycofane wartosci (PR01-10R, 0,277 %, 978 nm, ...) nie wrocily do
generatorow. KONTROLA 4 jest inna niz wszystkie pozostale: nie porownuje
modelu z modelem, tylko czyta PDF-y - czyli to, co widzi czlowiek.
Sprawdzona mutacyjnie: 5 wstrzyknietych bledow (fotoprad, napiecie,
sprawnosc, % FS, SNR) zostalo zlapanych 5/5.

Ten test jest celowo psuty przy kazdej wiekszej zmianie (podmiana rho
na 0,78, PTFE na 1,0 mm) - musi wtedy zwrocic kod 1 i wskazac, ktora
kontrola pekla. Test, ktory nigdy nie zawodzi, nic nie sprawdza.

**Firmware:**
```
firmware_nir_wer4.ino   wer. 6 - jeden Rf 4,7 kOhm, PGA na kanal,
                        I_TYP_uA = {50.9, 42.1, 49.9, 25.4}
```
UWAGA przy kompilowaniu poza Arduino: `_fwstub/` (w .gitignore) pozwala
zbudowac firmware na PC:
`g++ -std=c++17 -I_fwstub -include Arduino.h _fwstub/*.cpp -o _fwstub/fw`
Taki build wypisuje TYLKO linie naglowka CSV, bo `loop()` czeka na znak
z portu szeregowego (`if (!Serial.available()) return;`). To NIE jest
awaria i NIE oznacza braku kanalow - zeby zobaczyc fotoprady i napiecia,
trzeba podac komende `g` (albo `d` dla diagnostyki TIA). Cisza przy starcie
jest zachowaniem poprawnym; sprawdzone w turze 62.

**Wyniki symulacji (generowane, ale warto miec pod reka):**
```
_symulacja_wyniki.txt      pelny wydruk
_wyk_absorpcja.png         _wyk_czulosc.png      _mc_wykres.png
_rys1_bok.png              _rys2_gora.png
_rys3_przod.png            _rys4_optyka.png
```

**Dokumenty tekstowe:**
```
LINKI_do_not_PDF.txt       149 linii, 47 pozycji zrodlowych
CZYTAJ_MNIE_dropbox.txt    kopia pliku CZYTAJ_MNIE.txt z Dropboxa (wer. 8)
PLAN_BUDOWY.md             etapy 1-5, koszty, ryzyka (wer. 7)
```

## Podfoldery - archiwum, nie do codziennej pracy

**`_archiwum_patchy/`** (68 K) - 10 jednorazowych skryptow `patch*.py`,
ktorymi latilem generatory w turach 44-48. Generatory ich NIE wywoluja.
Trzymane jako zapis historii zmian. Mozna usunac bez szkody dla wyniku.

**`_materialy_zrodlowe/`** (400 K) - najstarsza warstwa projektu: 2 strony
HTML + 2 ZIP-y z firmware `.ino`. Zawieraja NIEAKTUALNE zalozenia (5 %
sprawnosci, 10 MOhm, soczewka) - sluza tylko jako punkt wyjscia i jako
jedyne miejsce, gdzie jest firmware. Szczegoly w `CZYTAJ_TO.txt` w srodku.

## Zasady, zeby to nie wrocilo

1. Nic z NIR nie lezy w korzeniu repo - wszystko tutaj.
2. Pliki wynikowe (PDF, PNG, TXT) maja prefiks `_` albo numer `00-05`;
   zrodla maja nazwy `make_*` / `*.py`. Od razu widac, co jest czym.
3. Nowy plik tymczasowy -> do `_archiwum_patchy/`, nie na wierzch.
4. Po kazdej zmianie: uruchom generator z korzenia repo, sprawdz rozmiar
   PDF, wgraj na Drive I na Dropboxa (lustro 1:1), usun stara kopie.
5. `dokumentacja/` JEST w gicie (decyzja z 7.12.2026 - git jako trzecia kopia
   obok Drive i Dropboxa). Wczesniejsza zasada "nie dodawac do gita"
   (tura 47) zostala odwrocona. Nie usuwac tego z indeksu.
6. Jesli zmieniasz liczbe, ktora wystepuje w wiecej niz jednym pliku -
   najpierw sprawdz, czy nie ma jej w `stale_projektu.py`. Jesli nie ma,
   to znaczy, ze trzeba ja tam dodac.

## Stan na 8.12.2026 (wer. 8)

- 6 PDF-ow, 80 stron razem, wszystkie przegenerowane w wer. 8
- tabele odbicia R(m.c.), czulosci i grubosci warstwy przeliczone na
  rho = 1,35 g/cm3 (bylo 0,78) - R(975,16%) 0,711 -> 0,639
- 4 rysunki PNG przepisane i sprawdzone wizualnie (rys1, rys2, rys4)
- Drive: 6 PDF-ow + PLAN_BUDOWY + MAPA_FOLDERU + symulacja + 14 skryptow
  + 3 wykresy + 3 rysunki w podfolderze - wszystko w wer. 8
- Dropbox: to samo lustro, folder przemianowany na "(wer. 8)"
- `dokumentacja/`: 38 pozycji w poziomie glownym + 2 podfoldery
- `test_spojnosci.py`: 32 kontrole, wszystkie przechodza (kod 0)
- korzen repo: `git status` czysty
