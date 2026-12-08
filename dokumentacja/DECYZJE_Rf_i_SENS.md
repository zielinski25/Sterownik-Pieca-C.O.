# DWIE DECYZJE — Rf Ch3 i SENS_REL

Data: 8.12.2026. Obie podjęte na podstawie policzonych liczb, nie wrażenia.

---

## DECYZJA 1: Zworki Rf 3,9 kΩ dla Ch3 **NIE wprowadzam**

### Wniosek

Zostaje **jeden wspólny Rf = 4,7 kΩ** dla wszystkich czterech kanałów.
Zworki 3,9 kΩ nie zamawiam i nie przewiduję.

### Uzasadnienie liczbowe

Sygnał Ch3 **nie jest stały** — rośnie, gdy ziarno jest suchsze, bo mniej wody
znaczy więcej odbicia:

| wilgotność | R(975) | U przy Rf 4,7 kΩ | % zakresu ±0,512 V |
|---|---|---|---|
| 20 % | 0,6067 | 391 mV | 76 % |
| 16 % (punkt pracy) | 0,6389 | 411 mV | 80 % |
| 12 % | 0,6779 | 437 mV | **85 %** |
| **10 % (suche ziarno)** | 0,7010 | **451 mV** | **88 %** |

Do tego rozrzut mocy lasera **±20 %** (nota LCU982561A: 25 mW typ., min 0,50
mW/mA slope). Suche ziarno + mocny egzemplarz:

```
451 mV × 1,20 = 542 mV = 106 % zakresu ±0,512 V
```

**Czyli przesterowanie następuje już przy 10 % m.c. z typowym laserem**
(451 mV > próg 0,85 × 512 = 435 mV). To nie jest skrajny przypadek — suchsze
ziarno to normalna próbka w żniwa.

### Dlaczego 3,9 kΩ i tak by nie pomogło

Zworka przesuwa problem, nie usuwa:

| Rf | 16 % m.c. | 10 % + laser +20 % |
|---|---|---|
| 4,7 kΩ | 80 % FS | **106 % FS** → auto-gain na ±1,024 V |
| 3,9 kΩ | 67 % FS | **88 % FS** → też na granicy |

Przy 3,9 kΩ zapas wynosi 1,14× — mniej niż rozrzut lasera (1,2×). **Nadal
trzeba by przełączać.** Nic nie zyskujemy, a tracimy 17 % sygnału, czyli SNR.

### Co robimy zamiast tego

**Auto-gain zostaje jako mechanizm docelowy, nie awaryjny.** Sprawdzone
w kodzie (`measureChannelAuto_mV`): porównuje **napięcia bezwzględne**,
a nie surowe LSB, więc R = U_ziarno / U_PTFE jest poprawne nawet gdy ziarno
i wzorzec są mierzone na różnych zakresach. To jest właściwe rozwiązanie.

**Ryzyko zapisane:** przy ±1,024 V LSB rośnie z 15,6 µV do 31,2 µV. Sygnał
na 1 pp to 4,0 mV, czyli nadal 128 LSB. Bez znaczenia.

### Czego to NIE rozstrzyga

`I_TYP_uA` w firmware służy tylko do diagnostyki (wypisuje oczekiwane mV).
Rzeczywisty pomiar jest zawsze bezwzględny. Więc nawet gdy laser jest mocniejszy
niż typowy, firmware pokaże zawyżone „oczekiwane", ale **zmierzy poprawnie**.
Warto to zostawić — przy rozrzucie ±20 % porównanie oczekiwane/zmierzone jest
tanim testem, czy laser żyje.

---

## DECYZJA 2: `SENS_REL` **zostaje 1,35 %/pkt** — ale błąd był gdzie indziej

### Co się okazało

Zarzut „sprzeczność E1b: 1,35 %/pkt nie odpowiada żadnemu kanałowi" był
**moim błędem w wywołaniu funkcji**. Policzyłem `refl(975, mc, 1.0)`, czyli
podstawiłem S = 1,0 zamiast domyślnego 2,0. Przy poprawnym S:

| kanał | λ | nachylenie dln(R)/dpkt przy 16 % |
|---|---|---|
| Ch1 | 890 | −0,499 % |
| Ch2 | 940 | −0,952 % |
| **Ch3** | **975** | **−1,377 %** |
| Ch4 | 1050 | −0,738 % |

**`SENS_REL` = 1,35 %/pkt JEST nachyleniem Ch3.** Sprzeczności nie ma.

### Ale znalazłem prawdziwy błąd — i to poważny

`licz()` liczył sygnał użytkowy jako `syg = SENS_REL * U` — **dla wszystkich
czterech kanałów**. Czyli przykładał nachylenie Ch3 do Ch1, Ch2 i Ch4.

| kanał | własne nachylenie | SNR (stary, błędny) | **SNR (poprawny)** | zawyżenie |
|---|---|---|---|---|
| Ch1 | 0,499 % | 260 | **96** | 2,7× |
| Ch2 | 0,952 % | 202 | **143** | 1,4× |
| Ch3 | 1,377 % | 278 | **283** | 1,00× |
| Ch4 | 0,738 % | 44 | **24** | 1,8× |

Błąd był **ukryty, bo dla Ch3 pokrywał się dokładnie**. To ta sama klasa błędu
co poprzednie: jedna liczba użyta w dwóch różnych rolach.

Poprawione: nachylenie liczone numerycznie z `refl()` per kanał, nie z tabeli.

### Co to znaczy dla projektu

- **Ch3 (kanał główny): bez zmian.** SNR 283, dokładnie tak jak było policzone.
  Wniosek „elektronika nie jest wąskim gardłem" **się broni** — tam, gdzie ma
  znaczenie.
- **Ch4 jest słabszy niż sądzono:** SNR 24 (27,6 dB), nie 44.
  To wciąż 24× powyżej szumu, ale **Ch4 przestał być kandydatem na kanał
  referencyjny** — po poprawce E1 (13,7 µA) i po tej poprawce (SNR 24)
  jest najsłabszym punktem toru.
- **Budżet błędu się nie zmienia** — opiera się na Ch3 (1,359 %/pkt),
  a ta wartość jest poprawna i zweryfikowana modelem (1,377 %).

### Dlaczego nie liczyć `SENS_REL` z modelu

Model daje 1,377 %/pkt, dokumenty używają 1,359 % — różnica 1,3 %, w granicach
dokładności modelu (Kubelka-Munk, S przyjęte 2,0 1/cm a nie zmierzone).
**Zmiana na 1,377 % dałaby pozorną precyzję** — trzecią cyfrę znaczącą
z modelu, który ma niepewność większą niż ta różnica. Zostawiam 1,35 %.

---

## Ślad w dokumentach

| plik | zmiana |
|---|---|
| `stale_projektu.py` | `syg` z nachylenia per kanał; komentarz o E1b sprostowany |
| `test_spojnosci.py` | bez zmian w asercjach (SNR nie był w `OCZEKIWANE`) |
| `make_pdf.py`, `make_czulosc.py`, `make_audyt.py` | SNR 260/202/278/44 → 96/143/283/24 |
| `make_audyt.py` | „Ch3 978 nm" → 975 nm (ta sama pomyłka co w dok. 00) |
| PDF 00, 02, 03 | przegenerowane |

**Kontrola:** `test_spojnosci.py` → **34/34 OK**.
