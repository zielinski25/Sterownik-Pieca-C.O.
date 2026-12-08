# Czujnik NIR - mapa folderu `dokumentacja/`

Ten folder NIE jest w gicie (`.gitignore`). Zyje lokalnie i jako lustro na
Google Drive + Dropbox. Zeby nie zrobic sobie smietnika drugi raz - kazdy
plik ma tu swoje miejsce.

## Poziom glowny - TYLKO rzeczy potrzebne do pracy

**Wynik (4 PDF-y, nie edytuje sie ich recznie):**
```
00_KARTA_KATALOGOWA_elementy_czujnika_NIR.pdf      16 s.   karta + BOM
01_PROJEKT_OBUDOWY_i_KUBKA_POMIAROWEGO.pdf         14 s.   obudowa, geometria R 10 mm
02_AUDYT_i_SYMULACJA_czujnika_NIR.pdf              17 s.   audyt + symulacja
03_BILANS_DOKLADNOSCI.pdf                          12 s.   budzet bledu
04_ODPOWIEDZ_NA_AUDYT.pdf                          11 s.   22 punkty + autokorekta
05_RAPORT_BADANIA_MODELU.pdf                        5 s.   degeneracja: 4 kanaly = 1 informacja
```

**Zrodla do PDF-ow - 7 generatorow (ASCII, fpdf2):**
```
make_pdf.py          -> 00     (uruchamiac Z KATALOGU GLOWNEGO repo!)
make_obudowa.py      -> 01
make_audyt.py        -> 02     (na koncu exec'uje rozdz11.py)
rozdz11.py           -> rozdzial 11 audytu (11.1 ... 11.8)
make_czulosc.py      -> 03
make_odpowiedz.py    -> 04     (odpowiedz na audyt zewnetrzny v3)
make_raport.py       -> 05     (raport z badania modelu - degeneracja)
degeneracja.py       -> dowod degeneracji: 4 kanaly mierza to samo
make_rysunki.py      -> 4 rysunki PNG
symulacja_czujnik.py -> budzet optyczny, fotoprady, 2 wykresy
mc_optyka.py         -> Monte Carlo osiowy, 400 000 promieni (kontrola)
optyka_mc.py         -> PRAWDZIWA geometria obudowy: MC fotonowy +
                        calka po siatce + analityka, przeglad wariantow
stale_projektu.py    -> JEDNO ZRODLO PRAWDY: liczby optyczne wer. 6
widma_zrodel.py      -> calka po widmie zrodel (FWHM z not producentow)
```

**Wazne (tura 55):** liczby optyczne NIE sa wpisywane recznie do generatorow.
Biora sie ze `stale_projektu.py`, ktory wola `optyka_mc.py`. Jesli zmieniasz
geometrie - zmien `R_DIOD`, `Z_DIOD`, `R_WIN` w `stale_projektu.py`
i przegeneruj WSZYSTKIE cztery dokumenty, inaczej liczby sie rozjada
(dokladnie tak stalo sie cztery razy przed tura 55).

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
CZYTAJ_MNIE_dropbox.txt    kopia pliku CZYTAJ_MNIE.txt z Dropboxa
PLAN_BUDOWY.md             etapy 1-5, koszty, ryzyka (tura 55)
```

**Nowe w turze 49:**
```
03_BILANS_DOKLADNOSCI.pdf  4 s., 46 KB - ile mV na 1 % wilgotnosci,
                           szum, temperatura, punk izozbestyczny 996 nm
make_czulosc.py            generator powyzszego
mc_plamka.py               JEDNO ZRODLO PRAWDY dla sprawnosci zbioru:
                           wzor zamkniety + kwadratura + Monte Carlo,
                           wypisuje fotoprady i dobor Rf
firmware_nir_wer4.ino      firmware wer. 4 - jeden Rf 4,7 kOhm, PGA na kanal
                           (byl pod Rf 10 MOhm - teraz 4,7 kOhm)
```

## Podfoldery - archiwum, nie do codziennej pracy

**`_archiwum_patchy/`** (68 K) - 10 jednorazowych skryptow `patch*.py`,
ktorymi latilem generatory w turach 44-48. Generatory ich NIE wywoluja.
Trzymane jako zapis historii zmian. Można usunac bez szkody dla wyniku.

**`_materialy_zrodlowe/`** (400 K) - najstarsza warstwa projektu: 2 strony
HTML + 2 ZIP-y z firmware `.ino`. Zawieraja NIEAKTUALNE zalozenia (5 %
sprawnosci, 10 MOhm, soczewka) - sluza tylko jako punkt wyjscia i jako
jedyne miejsce, gdzie jest firmware. Szczegoly w `CZYTAJ_TO.txt` w srodku.

## Zasady, zeby to nie wrocilo

1. Nic z NIR nie lezy w korzeniu repo - wszystko tutaj.
2. Pliki wynikowe (PDF, PNG, TXT) maja prefiks `_` albo numer `00-02`;
   zrodla maja nazwy `make_*` / `*.py`. Od razu widac, co jest czym.
3. Nowy plik tymczasowy -> do `_archiwum_patchy/`, nie na wierzch.
4. Po kazdej zmianie: uruchom generator z korzenia repo, sprawdz rozmiar
   PDF, wgraj na Drive I na Dropboxa (lustro 1:1), usun stara kopie.
5. Nie dodawac `dokumentacja/` do gita - decyzja z tury 47.

## Stan na 7.12.2026 (wer. 8), godz. 17:16

- korzen repo: `git status` czysty (0 plikow niesledzonych)
- `dokumentacja/`: 27 plikow w poziomie glownym + 2 podfoldery
- 3 PDF-y regenerowane po sprzataniu, rozmiary identyczne co do bajta
  (79979 / 384260 / 305743) - czyli przenoszenie niczego nie zepsulo
- Drive i Dropbox: po jednej kopii kazdego pliku, wer. 3
