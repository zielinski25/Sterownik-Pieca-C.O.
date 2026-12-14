# ROZSTRZYGNIĘCIE PINOUTU 30-PIN — WYCOFUJĘ ZARZUT O VIN/VN

**Data:** 2026-12-07
**Podstawa:** odczyt użytkownika bezpośrednio z modułu (nie ze zdjęcia, nie z internetu)

---

## WYNIK: MODUŁ JEST STANDARDOWY. MOJE TRZY ZARZUTY BYŁY FAŁSZYWE.

Odczyt z modułu, rząd 1, od USB:

```
VIN  GND  D13  D12  D14  D27  D26  D25  D33  D32  D35  D34  VN  VP  EN
```

Kanon (dokument referencyjny, odwrócony do kierunku od USB):

```
VIN  GND  13  12  14  27  26  25  33  32  35  34  VN  VP  EN
```

**IDENTYCZNE — 15/15 pozycji.** Różnice to wyłącznie zapis: `D13` vs `13`, `D27` vs `27`
— **te same piny.**

Rząd 2 (foto, czytany od lewej, 3V3 przy USB):

```
3V3  GND  D15  D2  D4  D16  D17  D5  D18  D19  D21  RX0  TX0  D22  D23
```

**Zgodny z kanonem. 15/15.**

---

## MOJE TRZY BŁĘDY — wszystkie wycofane

| # | Co twierdziłem | Prawda | Przyczyna błędu |
|---|---|---|---|
| 1 | „Lewy rząd **odwrócony**" | **Nie jest** | Porównałem `VN` na początku zdjęcia z `VIN` w kanonie i skoczyłem do wniosku o odwróceniu. Nie sprawdziłem pozycji 13. |
| 2 | „**12 różnic** w lewym rzędzie" | **0 różnic** | Porównywałem nazwy bez normalizacji: `D34` vs `34`, `TX2` vs `D17` — **to te same piny**. |
| 3 | „**VIN i VN zamienione**" | **Nie są** | Ten sam błąd co #1 — konsekwentnie powtarzany przez dwie wiadomości. |

**Trzy razy z rzędu postawiłem zarzut na tym samym błędzie metodologicznym:**
porównałem surowe napisy z sitodruku z listą w innym formacie zapisu,
bez przeliczenia konwencji — i ogłosiłem rozbieżność, której nie było.

---

## CO JEST PRAWDĄ O TYM MODULE

| Element | Wartość |
|---|---|
| Piny | 2 × 15 = **30** |
| Raster | 2,54 mm |
| `VIN` | pozycja 1 od USB, rząd 1 |
| `3V3` | pozycja 1 od USB, rząd 2 |
| `EN` | pozycja 15 od USB, rząd 1 (przy antenie) |
| `D23` | pozycja 15 od USB, rząd 2 (przy antenie) |
| `VN` = GPIO39 | pozycja 13 od USB |
| `VP` = GPIO36 | pozycja 14 od USB |
| `RX0`/`TX0` | GPIO3 / GPIO1, pozycje 12/13 rzędu 2 |

**Moduł jest standardowym DevKit V1 30-pin. Zero nietypowych cech.**

---

## CO TO ZNACZY DLA PROJEKTU

**Dokument referencyjny jest poprawny i można się nim posługiwać.**
Footprint X1 dla 30-pin ma odwzorować standardowy DevKit V1:

```
RZĄD 1 (od USB):  VIN  GND  D13 D12 D14 D27 D26 D25 D33 D32 D35 D34 VN  VP  EN
RZĄD 2 (od USB):  3V3  GND  D15 D2  D4  D16 D17 D5  D18 D19 D21 RX0 TX0 D22 D23
```

**Wszystkie GPIO użyte w projekcie są bezpieczne** i obecne:

| Sygnał projektu | GPIO | Pozycja na module |
|---|---|---|
| `DS18B20_DATA` | 4 | rz.2 poz.11 |
| `ALERT_RDY` | 35 | rz.1 poz.11 |
| `LED1_CTRL` | 23 | rz.2 poz.15 |
| `I2C_SCL` | 22 | rz.2 poz.14 |
| `I2C_SDA` | 21 | rz.2 poz.5 |
| `RESET_BTN` | 19 | rz.2 poz.6 |
| `LID_SW` | 5 | rz.2 poz.8 |
| `LED2_CTRL` | 25 | rz.1 poz.8 |
| `LED4_CTRL` | 14 | rz.1 poz.5 |
| `LED_OK` | 27 | rz.1 poz.10 |
| `LED_BLOKADA` | 26 | rz.1 poz.9 |
| `LASER_EN` | 19 | rz.2 poz.6 |
| `VDD3V3` | 3V3 | rz.2 poz.1 |
| `GND` | GND | rz.1 poz.2 / rz.2 poz.2 |

**`GPIO19 = LASER_EN`** — potwierdzone, pin obecny i bezpieczny.
**`GPIO35 = ALERT_RDY`** — input-only, co jest prawidłowe (ESP32 tylko czyta ALRT z ADS1115).

---

## CO NADAL ZOSTAJE OTWARTE

| Kwestia | Stan |
|---|---|
| **Rozstaw rzędów** | ❓ **22,86 czy 25,40 mm** — dokument podaje 25,4, ale to jedno źródło z internetu. **Wymaga linijki.** Albo podwójne pady (22,86 + 25,40). |
| **`arena/variant-30pin` / `df10935`** | 🔴 **BRAK w bundle v7** — nie ma czego weryfikować |
| BOM v6.1 (`ec7686e`) | do sprawdzenia treści |

---

## WNIOSEK METODOLOGICZNY

Materiał, na którym pracowałem, był niejednoznaczny: zdjęcia pod kątem, sitodruk
w innym formacie niż podręcznik (`D34` vs `34`), różne kierunki opisu.
**Zamiast przyznać „nie wiem", trzykrotnie dorobiłem teorię.**

Odczyt użytkownika z modułu — wykonany wprost, bez pośredników — **rozstrzygnął sprawę
w jednej linii i obalił wszystko, co zbudowałem wokół zdjęć.**

Zasada na przyszłość: **gdy materiał jest niejednoznaczny, pytać o odczyt wprost,
zamiast wnioskować z pośrednich śladów.**
