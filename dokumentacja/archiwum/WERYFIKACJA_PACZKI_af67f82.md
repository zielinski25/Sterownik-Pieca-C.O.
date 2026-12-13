# WERYFIKACJA PACZKI `af67f82` + SCHEMAT_30PIN

**Data:** 2026-12-07

---

## ✅ SPRAWDZONE I POPRAWNE

### Paczka
```
NIR_TIA_30PIN_af67f82_paczka.zip  1 098 757 B, 14 plików
md5 płytki w paczce  : 2d12ac47b8e2094cfcd63983ffb554cc  ✅
md5 w commicie af67f82: 2d12ac47b8e2094cfcd63983ffb554cc  ✅
```
**Plik w paczce = plik w commicie.** Bez rozjazdu. ✅

### Bundle v15
```
verify: complete history, HEAD af67f8253288a212934181a5e03df36c5856d856
5 gałęzi: db24361, 223db5f, 50ae25b, af67f82, af06c46
```
✅

### Tor EN — poprawny elektrycznie
```
X1.25 (GPIO19) → R15 100 Ω → bramka Q1 (1)
                              R16 100 kΩ → GND   (pull-down)
Q1.2 (źródło) → GND
Q1.3 (dren)   → X6.1
```
**Bramka przez 100 Ω, pull-down 100 kΩ, źródło do masy.** Wszystko jak trzeba. ✅

### Poprawki literówek — potwierdzam wszystkie trzy
- `c1e0a15` usunięte ✅
- Obrys **100,00 × 70,00** — wyjaśnienie z grubością linii 0,10 mm jest **trafne** ✅
- **12 plików, nie 13** — ZIP pokazuje 13 pozycji bo liczy wpis katalogu. **Sprawdziłem: `unzip -l` daje `gerbers_30pin/` jako osobną pozycję. Masz rację.** ✅

### Stare gerbery przeniesione
```
gerbers_30pin_STARE_d67c047/ + README_NIEAKTUALNE.txt
```
**Dobra decyzja.** Nikt ich nie wyśle przez pomyłkę. ✅

### Gerberów nie ma w paczce — celowo
✅ Zgodnie z poleceniem.

---

## 🔴 PROBLEM MERYTORYCZNY — X6 nie może zasilić lasera

### Co mówi schemat (strona 1, sekcja 4)

```
1  LASER_DRV — dren klucza Q1 (sygnał do sterownika lasera)
2  LASER_RET — powrót przez styk przekaźnika K1 do GND

• X6 to złącze 2-pinowe: sygnał + powrót. Samo nie podaje zasilania laserowi.
```

**Schemat sam przyznaje: X6 nie podaje zasilania.** To jest uczciwe. ✅

### Ale uzasadnienie z poprzedniej wiadomości było inne

Padło: *„laser w dokumentacji to **goła dioda** (41,7 mA)… czyli GPIO19 rzeczywiście szedłby w diodę"*.

**Sprawdziłem notę producenta — i to jest nieprawda w sposób, który zmienia wszystko.**

### NOTA LCU982561A (Laser Components, Ver. 02)

```
FEATURES:
1. Peak wavelength 975 nm (typical)
2. Standard light output 25 mW (CW)
3. TO-18 (fi 5.6 mm) packaged, cap window with flat Pb-free lens,
   monitor PD inside

ELECTRICAL CHARACTERISTICS (Tc = 25 C):
| Threshold Current   Ith | -  | 12  | 20 | mA |
| Operating Current   Iop | -  | 44  | 55 | mA |
| Operating Voltage   Vop | -  | 1.5 | 2.0| V  |
| Slope Efficiency    eta | 0.5| 0.8 | -  | mW/mA |
```

**To NIE jest goła dioda.** To **dioda laserowa z wbudowanym monitor PD** (fotodioda do pomiaru mocy wyjściowej), w obudowie TO-18.

### Dlaczego to przesądza sprawę

**Monitor PD istnieje tylko po to, żeby sterownik regulował prąd w pętli sprzężenia.**

Bez sterownika monitor PD jest bezużyteczny. A **z samą diodą laserową bez sterownika nie wolno pracować** — dioda laserowa ma prąd progowy **Ith = 12 mA (typ.) / 20 mA (max)** i nachylenie **eta = 0,5–0,8 mW/mA**. Podanie napięcia wprost oznacza:
- poniżej progu — nic nie świeci,
- powyżej progu — prąd rośnie wykładniczo, **dioda ulega zniszczeniu w milisekundach**,
- brak ograniczenia prądu = **spalona dioda za 33 zł**.

Dlatego dokumentacja projektu mówi o **rezystorze nastawczym 30 Ω** (`CZYTAJ_MNIE_dropbox.txt:117`, `LISTA_TME_do_wklejenia.txt:84`) i **prądzie 41,7 mA** mierzonym multimetrem (`ETAP1_URUCHOMIENIE.md:129`).

**Zauważ: 30 Ω i 41,7 mA nie wynika z napięcia 5 V.**
```
(5 V − 1,5 V) / 30 Ω = 117 mA  ≠ 41,7 mA
```
Więc w torze **musi być aktywny sterownik prądowy**. Rezystor 30 Ω jest elementem *nastawczym* tego sterownika, nie ogranicznikiem.

**Ale w projekcie nie ma żadnego sterownika.** Sprawdziłem `design.py` — są tylko diody, rezystory, kondensatory, przekaźnik i teraz Q1/R15/R16. **Zero układu sterownika lasera.**

### Wniosek

| Element | Stan |
|---|---|
| Dioda laserowa LCU982561A | ✅ jest w BOM |
| Monitor PD wewnątrz diody | ✅ jest (cecha elementu) |
| **Sterownik prądowy** | 🔴 **nie ma go w projekcie** |
| Rezystor nastawczy 30 Ω | 🔴 **nie ma go na płytce** (jest w liście TME jako element zewnętrzny) |
| X6.1 — sygnał | ✅ (dren Q1, open-drain do GND) |
| X6.2 — powrót | ✅ (przez styk K1 do GND) |

**X6 jest złączem sygnałowym do zewnętrznego sterownika**, który trzeba dokupić albo zbudować osobno. **Schemat to teraz mówi wprost** — i to jest poprawne.

**Ale to znaczy, że Q1 jest zbędny albo szkodliwy**, i to jest pytanie do rozstrzygnięcia:

### Q1 jest teraz w złym miejscu

Jeśli X6.1 ma dostawać **sygnał** do sterownika z wejściem EN, to sterownik zwykle ma **własne wejście EN aktywne w stanie wysokim** (3,3 V = włącz). Q1 robi z tego **zwarcie do masy** — czyli **odwraca logikę i zwiera wyjście GPIO19 do masy przez dren**.

Schemat sam to zauważa w „Do zapamiętania":
> *„jeśli laser ma własny sterownik z wejściem EN, klucz nie przeszkadza: X6.1 jest wtedy zwierany do masy zamiast podawać 3,3 V."*

**„Nie przeszkadza" to za mocne słowo.** Zwieranie do masy wejścia EN sterownika, które ma własny pull-up do 5 V, to **prąd 5 V / R_pullup płynący przez dren Q1 do masy** przy każdym włączeniu. Jeśli pull-up ma 10 kΩ — 0,5 mA, przeżyje. Jeśli 1 kΩ — 5 mA, na granicy. **A jeśli sterownik ma wejście EN aktywne wysokim i żadnego pull-upu — Q1 nic nie robi poza zwieraniem sygnału do masy, i laser NIE ZAŚWIE CI.**

---

## CO TRZEBA ROZSTRZYGNĄĆ PRZED „tak"

**Trzy możliwe architektury — trzeba wybrać jedną, zanim powstaną gerbery:**

### (a) Dioda zasilana z płytki, sterownik na płytce
```
+5V → R_nastawczy → Q1 (high-side? nie — 2N7002 jest N-MOS, tylko low-side)
+5V → dioda → Q1 dren, Q1 źródło → R_sense → GND
```
**2N7002 nie nadaje się na high-side.** Potrzebny P-MOS albo gotowy driver. **Duża zmiana płytki.**

### (b) Zewnętrzny sterownik, X6 = sygnał + powrót (obecny stan)
```
X1.25 (GPIO19) → R15 → Q1 dren → X6.1 → wejście EN sterownika
X6.2 → K1 → GND
```
**Działa, ale Q1 odwraca logikę i zwierа EN do masy.** Jeśli sterownik ma EN aktywny wysokim — **Q1 trzeba usunąć i dać sygnał wprost** (albo przez R15 dla ochrony).
**Bez zmian w płytce, tylko decyzja czy Q1 zostaje.**

### (c) Zewnętrzny sterownik z wejściem EN aktywnym niskim
```
GPIO19 → R15 → Q1 dren → X6.1 (EN sterownika z pull-upem)
```
**Q1 w tym przypadku jest poprawny i potrzebny.** To jest dokładnie to, co jest teraz na płytce.

**Pytanie do AI: który sterownik lasera będzie użyty?** Dopóki to nie jest ustalone, Q1 jest **zgadywaniem** — może być zbędny, może być konieczny, a w wariancie (a) jest wręcz szkodliwy (2N7002 nie zrobi high-side).

**Bez tej odpowiedzi „tak" na gerbery to loteria za 33 zł diody plus koszt panelu.**

---

## PODSUMOWANIE

| Element | Status |
|---|---|
| Paczka kompletna, md5 zgodne | ✅ |
| Bundle v15, 5 gałęzi | ✅ |
| Tor EN (R15, R16, Q1 źródło) | ✅ poprawny elektrycznie |
| Trzy literówki poprawione | ✅ **wszystkie, wyjaśnienia trafne** |
| Stare gerbery odsunięte | ✅ |
| Gerberów brak w paczce | ✅ |
| **Uzasadnienie „goła dioda"** | 🔴 **nieprawda — nota mówi: monitor PD w środku, Ith 12–20 mA, Iop 44 mA** |
| **Gdzie jest sterownik prądowy lasera** | 🔴 **nigdzie w projekcie** |
| **Rezystor nastawczy 30 Ω** | 🔴 **nie ma na płytce** |
| **Czy Q1 jest potrzebny** | ⚠️ **zależy od sterownika — nieustalone** |
