# NOTY PRODUCENTOW - co tu jest i czego tu NIE ma

Data: 8.12.2026

## CZEGO TU NIE MA: oryginalnych PDF-ow

Srodowisko robocze ma dostep do sieci **tylko** przez github.com, pypi.org
oraz narzedzie do czytania stron internetowych. Probowalem pobrac PDF-y
bezposrednio (curl na vishay.com, ti.com, tme.eu) - **wszystkie zwrocily 000,
czyli brak trasy.** Nie da sie zapisac oryginalnych plikow PDF.

Dlatego w tym katalogu sa **zapisy tresci not** - tabele przepisane
z pobranego tekstu, z podanym URL i numerem dokumentu. To nie jest to samo
co oryginal, ale:

- kazda liczba ma podane miejsce w nocie (tabela / figura),
- jest URL, wiec oryginal da sie sciagnac recznie w 2 minuty,
- jest trwaly slad w repozytorium, ktory nie zniknie.

**Jesli zapis rozni sie od oryginalu - obowiazuje oryginal.**

## JAK UZUPELNIC (2 minuty pracy)

Otworz `LINKI_do_not_PDF.txt` w katalogu wyzej, sciagnij 6 PDF-ow
i wrzuc je tutaj pod nazwami:

```
BPW34_Vishay_81521.pdf
TSAL6400_Vishay_81011.pdf
TSHF5410_Vishay_81303.pdf
LCU982561A_LaserComponents_Ver02.pdf
ADS1115_TI_SBAS444E.pdf
LMC6482_TI_RevG.pdf
```

## CO JEST W KATALOGU

| plik | nota | parametrow zgodnych |
|---|---|---|
| `BPW34_Vishay_81521.txt` | Vishay BPW34, dok. 81521 Rev. 2.1 | 6 z 7 - **S(lambda) BLAD E1** |
| `TSAL6400_Vishay_81011.txt` | Vishay TSAL6400, dok. 81011 | zgodne |
| `TSHF5410_Vishay_81303.txt` | Vishay TSHF5410, dok. 81303 Rev. 1.4 | zgodne (moc +6 %) |
| `LCU982561A_LaserComponents_Ver02.txt` | Laser Components, Ver. 02 | 9 z 9 + **BLAD E2 (kat)** |
| `ADS1115_TI_SBAS444E.txt` | TI ADS1115, SBAS444E Rev. E | zgodne |
| `LMC6482_TI_RevG.txt` | TI LMC6482, Rev. G | 4 z 6 - **GBW i szum niepotwierdzone** |
| `PTFE_ThunderOptics_white-reference.txt` | karta produktu Thunder Optics | **karta nie podaje zadnych liczb** |

## STAN WIEDZY PO PRZECZYTANIU WSZYSTKICH SZESCU NOT

### Solidne (klasa A - z noty, sprawdzone)
- fotodiody: pole, kat, pojemnosc, prad odwrotny
- diody nadawcze: moce 50 mW i 40 mW, katy, dlugosci fali
- laser: 9 z 9 parametrow
- ADS1115: rozdzielczosc, zakresy PGA
- LMC6482: prad wejsciowy, C_IN, V_OS

### Znalezione bledy
- **E1**: czulosc widmowa BPW34 przy 1050 nm zawyzona 3x (0,422 vs 0,140)
- **E2**: kat wiazki lasera traktowany jako polowa, a nota podaje FWHM
- **E3**: dokument liczy dryf lasera przy 85 C, a praca jest do 60 C

### Niepotwierdzone (klasa A-, do sprawdzenia przy uruchomieniu)
- GBW wzmacniacza LMC6482 (1,5 MHz) - nota ma to na wykresie
- szum wzmacniacza (37 nV/sqrt(Hz)) - nota ma to na wykresie

### W calosci na zalozeniach (klasa C - NIE z noty)
- odbicie pszenicy R(16 %) = 0,639
- transmisja okna T = 0,92
- absorpcja suchej masy alpha_dry = 0,030 1/cm
- rozpraszanie S = 2,0 1/cm (dobrane, zeby wyszlo R)
- odbicie wzorca PTFE 97-99 %
- transmisja folii PTFE 28,3 % (model K-M, nie pomiar)

**Te szesc liczb to cala optyka projektu. Zaden z nich nie jest pomiarem.**
