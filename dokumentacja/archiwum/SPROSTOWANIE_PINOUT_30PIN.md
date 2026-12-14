# SPROSTOWANIE — „lewy rząd odwrócony" BYŁO BŁĘDNE. Prawdziwy problem: VIN↔VN zamienione

**Data:** 2026-12-07
**Podstawa:** dwa zdjęcia modułu użytkownika (`IMG20261212220700.jpg`, `IMG20261212220651.jpg`)

---

## 1. CO POWIEDZIAŁEM, A CO JEST NA ZDJĘCIACH

### Moje twierdzenie z poprzedniej wiadomości

> „Lewy rząd jest ODWROCONY. Twój spis idzie od EN do VN zamiast od VIN do EN.
> GND i VIN zamieniły się miejscami."

### Rzeczywisty odczyt ze zdjęcia (foto 2, rząd z VN i EN)

Zdjęcie pokazuje czytelnie, od lewej do prawej:

```
VN  GND  D13  D12  D14  D27  D26  D25  D33  D32  D35  D34  VIN  VP  EN
```

### Porównanie z kanonem

```
foto  : VN   GND D13 D12 D14 D27 D26 D25 D33 D32 D35 D34 VIN  VP EN
kanon : VIN  GND D13 D12 D14 D27 D26 D25 D33 D32 D35 D34 VN   VP EN
         ^                                              ^
      pozycja 1                                    pozycja 13
```

**Różnica: 2 pozycje na 15.** Pozycje 2–12 i 14–15 — **identyczne co do jednej.**
To **nie jest** rząd odwrócony. To **zamiana miejscami pary VIN ↔ VN**.

### Rząd z 3V3 (foto 1)

```
3V3  GND  D15  D2  D4  D16  D17  D5  D18  D19  D21  RX0  TX0  D22  D23
```

Porównanie z kanonem: **15 / 15 pozycji zgodnych.** ✅ Ten rząd jest bezbłędny.

---

## 2. WYCOFUJĘ ZARZUT — AI MIAŁO RACJĘ

Spis pinów, który podało AI (i użytkownik), **odpowiada temu, co jest na module.**
Napisy odczytałem bezpośrednio ze zdjęć — zgadzają się co do litery.

**To ja porównałem z podręcznikowym pinoutem i ogłosiłem „odwrócenie", którego nie ma.**
Za mało: zobaczyłem, że pierwszy element to `VN`, a w kanonie `VIN`, i skoczyłem
do wniosku o odwróceniu. Nie sprawdziłem pozycji 13, gdzie jest `VIN`.
**Błąd mojego rozumowania, nie AI.**

---

## 3. ALE ZOSTAJE REALNY PROBLEM — i jest poważny

Zamiana **VIN ↔ VN** na tym module **nie jest kosmetyką**. Konsekwencje:

| Pad na płytce (wg kanonu) | Trafiłby na moduł | Efekt |
|---|---|---|
| `VIN` (pozycja 1) — **5 V zasilania** | **VN = GPIO39, ADC1** | **5 V wprost na wejście analogowe** |
| `VN` (pozycja 13) | **VIN** — wejście zasilania | moduł **nie dostaje zasilania** z płytki |

**Skutek podwójny:**
1. Moduł **nie jest zasilany** z płytki (bo VIN nie ma tam, gdzie płytka go oczekuje).
2. Jednocześnie na **GPIO39 (VN)** pojawia się 5 V — jeśli moduł jest zasilony po USB,
   to **wejście analogowe dostaje 5 V** przy limicie 3,6 V. Ryzyko uszkodzenia.

### Dwie możliwe przyczyny — nie da się ich rozstrzygnąć ze zdjęcia

- **(a) Odmiana klonu** — ten egzemplarz ma VIN na pozycji 13 i tak jest naprawdę.
- **(b) Błąd sitodruku** — napisy `VN` i `VIN` są zamienione, ale elektrycznie
  płytka jest standardowa.

**Trzeba to zmierzyć. I to jest bezpieczne — patrz niżej.**

---

## 4. TEST 10 SEKUND, BEZ RYZYKA

**Metoda: napięcie na padzie przy zasilaniu z USB.** Nie zwarciowa, nieinwazyjna.

1. Podłącz moduł tylko kablem USB (nic więcej nie podłączaj).
2. Multimetr na **napięcie stałe (DC), zakres 20 V**.
3. Czarną sondę przytrzymaj do dowolnego GND na module.
4. Czerwoną sondą dotknij **pada podpisanego `VN`** (pozycja 1).
5. Potem dotknij **pada podpisanego `VIN`** (pozycja 13).

| Odczyt | Wniosek |
|---|---|
| `VN` ≈ 5 V, `VIN` ≈ 0 V | **Sitodruk zamieniony** — prawdziwy VIN to ten podpisany `VN` |
| `VN` ≈ 0 V, `VIN` ≈ 5 V | **Napisy poprawne**, ale i tak mamy odmianę klonu (VIN na 13) |
| oba ≈ 0 V | USB nie zasila — sprawdzić kabel |

**Uwaga:** nie przykładaj sondy do dwóch padów naraz. Jeden pad, jedna sonda.

**Wynik jest wiążący dla projektu.** Jeśli VIN jest na pozycji 13 — footprint
30-pin musi mieć **VN na 1 i VIN na 13**, dokładnie jak na module.

---

## 5. CZEGO ZE ZDJĘĆ NIE DA SIĘ ODCZYTAĆ: ROZSTAW RZĘDÓW

Zdjęcia są zrobione **pod kątem, wzdłuż jednego rzędu** — drugi rząd jest poza kadrem.
**Nie da się z nich zmierzyć rozstawu 22,86 vs 25,40 mm.** Nie będę zgadywał.

**Dwie drogi:**

- **Linijka (wystarczy zwykła, 1 mm podziałki)** — różnica 2,54 mm jest wyraźna.
  Zmierz od środka pinu w jednym rzędzie do środka pinu w drugim, w poprzek płytki.
- **Albo obejść problem:** konstrukcja z **podwójnymi padami** (22,86 i 25,40) autorstwa AI
  rozwiązuje to bez pomiaru — wlutowujesz w ten rząd, który pasuje. **To dobra myśl.**

Szerokość płytki to ~28,3 mm (DOIT 51,45 × 28,33 mm). Przy 25,4 mm zostaje ~1,45 mm
z każdej strony, przy 22,86 mm — ~2,7 mm. Obie wersje istnieją w sprzedaży.

---

## 6. CO Z TEGO ZOSTAJE DLA AI

| Ustalenie | Status |
|---|---|
| Rząd 3V3…D23 | ✅ **15/15 zgodne z kanonem** — bez zmian |
| Rząd VN…EN | ⚠️ **13/15 zgodne; VIN i VN zamienione** względem podręcznika |
| Mój zarzut „rząd odwrócony" | ❌ **wycofany** — to mój błąd |
| Rozstaw rzędów | ❓ nierozstrzygnięty ze zdjęć — linijka albo podwójne pady |
| `arena/variant-30pin` / `df10935` | 🔴 **brak w bundle v7** — nie ma czego weryfikować |

**Footprint 30-pin musi odwzorować TEN moduł**: `VN` na pozycji 1, `VIN` na pozycji 13
— po potwierdzeniu testem z punktu 4.
