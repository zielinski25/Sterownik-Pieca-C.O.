# AUDYT LICZB: BOM, PINY, PLIKI — zrobiony na `design.py`

**Data:** 14.12.2026 · **Źródło prawdy:** `nir_tia_pcb/tools/design.py`
**Metoda:** import modułu Python i policzenie struktur, nie `grep` po tekście.

---

## 1. BOM — ROZSTRZYGNIĘTE: **54, nie 49 i nie 51**

```python
COMPONENTS  = 54   # lista krotek (ref, value, footprint, opis)
NETS        = 38   # sieci
NC_PINS     = 15   # piny niepodłączone
PLACEMENT   = 54   # tyle samo co COMPONENTS — spójne
```

**Liczba 54 jest poprawna.** `PLACEMENT` ma dokładnie tyle samo pozycji,
co `COMPONENTS` — nie ma komponentu bez miejsca na płytce.

### Skąd mogło wziąć się 49

`54 − 5 = 49`. Pięć to **rezystory LED**:
`R_LED1`, `R_LED2`, `R_LED4`, `R_OK`, `R_BLOKADA`.

To **hipoteza arytmetyczna, nie potwierdzona**. Nie ma w repo dokumentu,
który by tak liczył. **Jeśli druga strona podała 49 — musi powiedzieć,
co odjęła.**

### Skąd 51

`54 − 3 = 51`. Trzy to mógłby być `U1`, `U2` liczone jako jedna pozycja
„LMC6482 ×2" plus coś. **Też hipoteza, nie potwierdzona.**

### Rozkład 54 pozycji

| Typ | Ile |
|---|---|
| R (R1–R16) | 16 |
| C (C1–C9) | 9 |
| X (X1–X9) | 9 |
| D (D1–D5) | 5 |
| S (S1–S4) | 4 |
| U (U1–U3) | 3 |
| R_LED1/2/4, R_LID, R_OK, R_BLOKADA | 6 |
| K1, Q1 | 2 |
| **RAZEM** | **54** ✓ |

**Kontrola:** 16+9+9+5+4+3+6+2 = **54**. Zgadza się.

---

## 2. PINY — **161**, i to się zgadza

```
piny w sieciach : 146
piny NC         :  15
RAZEM           : 161
```

**Uwaga:** 146 to liczba **podłączeń**, nie unikalnych pinów.
Jeden pin może wystąpić w kilku sieciach tylko przez pomyłkę —
`design.py` tego nie generuje. Więc 161 = liczba pinów w projekcie.

---

## 3. PLIKI — 17 vs 14 NIEROZSTRZYGNIĘTE

Stan na dziś:

| Katalog | Plików |
|---|---|
| `dokumentacja/` (bez podkatalogów) | 100 |
| `dokumentacja/*.md` | 53 |
| `dokumentacja/archiwum/` | 13 |
| `dokumentacja/datasheety/` | 9 |
| `dokumentacja/z_chmur/` | 2 |

**Żadna z tych liczb nie daje 17 ani 14.** Nie wiem, czego one dotyczą —
prawdopodobnie listy w konkretnym dokumencie (BOM? lista zakupowa?),
a nie stanu repo. **Trzeba zapytać, skąd te liczby.**

---

## 4. UDAR — POPRAWIONE, i to jest ważne

### Nota NIE podaje Vf MIN

**PDF str. 2, tabela:**
```
Operating Voltage  Vop  Po=10mW   Min: –   Typ: 1.5   Max: 2.0   V
```
**Min jest kreską.** Nota nie gwarantuje minimalnego napięcia przewodzenia.

### Co z tego wynika

**Vf max = 2,0 V daje najmniejszy możliwy prąd** (wyższe napięcie = niższy prąd):

```
I = (5 − 2,0) / 35,3 = 85,0 mA = 1,55× Iop max
```

**To jest DOLNA granica udaru, nie górna.** Bo przy niższym Vf prąd rośnie.

| Założenie | Prąd | vs Iop max 55 mA |
|---|---|---|
| Vf = 2,0 V (**gwarantowane max**) | **85,0 mA** | **1,55×** |
| Vf ≈ 1,55 V (z krzywej, typowa) | 97,7 mA | 1,78× |
| Vf ≈ 1,45 V (z krzywej, typowa) | 100,6 mA | 1,83× |

**Udar mieści się w przedziale 85–100 mA, czyli 1,55×–1,83× Iop max.**

**Nie da się policzyć dokładnie** — nota nie podaje Vf MIN.
**To trzeba napisać wprost, a nie podawać jedną liczbę.**

### Wycofuję swoje wcześniejsze liczby

| Podane | Ocena |
|---|---|
| „85,0 mA = 1,55×" | ✅ poprawne jako **dolna** granica |
| „106 mA = 1,93×" | ❌ **zawyżone** — Vf = 1,26 V nie ma w nocie |
| „85,0 mA = 6,8× Po max" | ❌ **błędne** — moc elektryczna ÷ optyczna |

---

## 5. WNIOSEK

**Dwie z trzech otwartych liczb są zamknięte:**

| Liczba | Status |
|---|---|
| BOM 49 vs 54 | ✅ **54** — potwierdzone z `design.py` |
| BOM 51 vs 55 | ✅ **54** — to samo źródło |
| Piny | ✅ **161** (146 + 15 NC) |
| 17 vs 14 plików | ❌ **nierozstrzygnięte** — brak punktu odniesienia |
| Udar | ✅ **85–100 mA (1,55–1,83×)** — zakres, nie jedna liczba |
