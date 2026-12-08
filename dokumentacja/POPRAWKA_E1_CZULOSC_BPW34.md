# POPRAWKA E1 — CZUŁOŚĆ WIDMOWA BPW34 Z NOTY

Data: 8.12.2026. Poprzednio: błąd zapisany i **nie naprawiony** (PROWENIENCJA
LICZB, sekcja 2). Teraz naprawiony, z pełnym łańcuchem przeliczeń.

---

## 1. Co było źle

`symulacja_czujnik.py` miała tabelę `SREL` **moją, nie z noty**. Porównanie
z Vishay 81521 Rev. 2.1, Fig. 7 „Relative Spectral Sensitivity":

| λ | moja tabela | NOTA Fig. 7 | błąd |
|---|---|---|---|
| 890 nm | 0,996 | 0,984 | +1 % |
| 940 nm | 0,952 | 0,884 | +8 % |
| 975 nm | 0,800 | 0,695 | +15 % |
| **1050 nm** | **0,422** | **0,140** | **+201 %** |

Błąd był w **kształcie krzywej**, nie w poziomie. Zakotwiczenie jest twarde:
nota podaje `I_ra = 50 µA` przy 1 mW/cm² i 950 nm, pole 7,5 mm²
→ **R(950) = 0,667 A/W**. Z tego `R_MAX = 0,667/0,86 = 0,775 A/W`.

### Błąd drugi, ukryty w pierwszym

`stale_projektu.py` trzymał w `KANALY` piąty element opisany jako
„czułość S [A/W]" o wartościach **0,647 / 0,619 / 0,504 / 0,275**.
To były **zamrożone `resp(λ)` ze starej tabeli**. Gdybym poprawił tylko
`SREL`, fotoprądy **nie zmieniłyby się wcale** — poprawka byłaby pozorna.
Dlatego piąty element to teraz **długość fali**, a czułość liczy `resp()`
w jednym miejscu.

---

## 2. Nowe fotoprądy (policzone, nie przepisane)

| kanał | λ | R | resp(λ) | I | U @4,7 kΩ | % FS | SNR | zapas FS |
|---|---|---|---|---|---|---|---|---|
| Ch1 | 890 | 0,8520 | 0,984 | **82,1 µA** | **386 mV** | 75 % | 260 | 1,33× |
| Ch2 | 940 | 0,7356 | 0,884 | **63,8 µA** | **300 mV** | 59 % | 202 | 1,71× |
| Ch3 | 975 | 0,6389 | 0,695 | **87,5 µA** | **411 mV** | 80 % | 278 | 1,24× |
| Ch4 | 1050 | 0,7887 | 0,140 | **13,7 µA** | **65 mV** | 13 % | 44 | 7,9× |

Względem stanu sprzed poprawki: Ch1 −1,2 %, Ch2 −7,1 %, Ch3 **−13,1 %**,
Ch4 **−66,8 %**. To nie jest jedna liczba — E1 działa **niejednakowo**.

---

## 3. Co to zmienia w projekcie

### Ch3 jest teraz na 80 % zakresu — i to jest problem

411 mV przy zakresie ±0,512 V to zapas **1,24×**. Przy rozrzucie mocy diod
±20 % najgorszy egzemplarz da 493 mV = 96 % zakresu, plus wzorzec PTFE
(1,4× jaśniejszy) **przekracza zakres**. Firmware przelicza na ±1,024 V —
sprawdziłem: `measureChannelAuto_mV` porównuje **napięcia bezwzględne**,
więc R = U_ziarno/U_PTFE jest poprawne mimo różnych zakresów.

**Do decyzji:** zworka Rf **3,9 kΩ** dla Ch3 zamiast 4,7 kΩ daje 341 mV
(67 % zakresu). Koszt 0,10 zł. Nie wprowadzam bez zgody.

### Ch4 przestał być mocnym kanałem

Spada z 34,8 na 13,7 µA. SNR 110 → **44** (38 → 33 dB). Wciąż 44× powyżej
progu, ale to już nie „kanal referencyjny z zapasem". Dokument 00 mówił
o Ch4 jako kanale do korekcji dryfu mocy źródeł — przy 13 % zakresu
i SNR 44 ta rola jest **słabsza niż zakładano**. To trzeba dopisać do ryzyk.

---

## 4. Czego E1 NIE zmienia (sprawdzone, nie założone)

**`SENS_REL` = 1,35 %/pkt zostaje.** W obrębie jednego kanału `resp(λ)`
jest stała wobec wilgotności, więc `dln(U)/dpkt = dln(R_λ)/dpkt` —
czułość widmowa się skraca. Zmieniłem ją wcześniej „na oko" na 1,21 %
i **cofnąłem** — to byłby dokładnie ten błąd, którego projekt ma nie
powtarzać.

**Osobna sprzeczność, nadal otwarta (E1b):** model daje
`dln(R₉₇₅)/dpkt = −1,89 %` przy 16 %, a `dln(R₈₉₀)/dpkt = −0,70 %`.
Stała 1,35 %/pkt **nie odpowiada żadnemu z tych kanałów**. Budżet błędu
korzysta z 1,359 %/pkt (Ch3) i to jest spójne, ale pochodzenie samej
stałej w `SENS_REL` nie jest udokumentowane. Do rozstrzygnięcia.

---

## 5. Zasięg zmian

| miejsce | co |
|---|---|
| `symulacja_czujnik.py` | tabela `SREL` z noty + `R_MAX` 0,65 → 0,775 |
| `stale_projektu.py` | `KANALY` ma długość fali zamiast zamrożonego `resp()`; `resp()` wchodzi do `I` |
| `test_spojnosci.py` | `OCZEKIWANE` na nowe wartości; +2 kontrole krzyżowe z PDF |
| `firmware_nir_wer4.ino` | `I_TYP_uA` + progi PGA + komentarze; wer. 7 |
| `_fwstub/fw.cpp` | to samo (kopia robocza firmware) |
| 6 generatorów | 49 liczb: fotoprądy, napięcia, % FS, SNR, sprawności zbioru |
| 6 PDF-ów | przegenerowane |

**Kontrola:** `test_spojnosci.py` → **34/34 OK**. Sabotaż sprawdzony:
podmiana `I_TYP_uA` na stare wartości daje natychmiast BLAD.
W żadnym z 6 PDF-ów nie występuje już ani jedna stara liczba.

---

## 6. Czego nadal nie wiem

1. **Czy `R_MAX = 0,775 A/W` jest właściwe.** Wynika z jednego punktu
   (I_ra 50 µA @ 950 nm). Nota nie podaje A/W wprost.
2. **Ch4: 55 mW i kąt 60° to nadal założenia bez noty** (LED 3535 od
   sprzedawcy Allegro). Fotoprądy Ch4 obarczone tym błędem bardziej niż
   pozostałe kanały.
3. **Pochodzenie `SENS_REL`** — patrz sekcja 4.
4. Wszystko powyżej to **model**. Żadna z tych liczb nie została zmierzona
   na zmontowanym układzie.
