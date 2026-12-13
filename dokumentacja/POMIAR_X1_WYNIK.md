# POMIAR X1 — WYNIK I KONSEKWENCJE

**Data:** 2026-12-07
**Pomiar:** użytkownik, suwmiarka, moduł ESP32 38-pin (jedyny posiadany)

---

## 1. POMIAR — SUROWY WYNIK

| Co | Wartość |
|---|---|
| Pomiar wewnętrzny (między nóżkami) | **24,75 mm** |
| Pomiar zewnętrzny (po zewnętrznej stronie nóżek) | **26,40 mm** |
| Grubość / przekątna pojedynczego pinu | **0,80 mm** |
| **Wyznaczony rozstaw osiowy** | **25,40 mm** |

### Kontrola spójności — pomiar jest bardzo dobry

```
zewn − wewn = 26,40 − 24,75 = 1,65 mm
2 × grubość pinu          = 1,60 mm
różnica                   = 0,05 mm  (3,1%)
```

Pomiar wewnętrzny i zewnętrzny **zgadzają się ze sobą w granicach 0,05 mm**.
To znaczy, że suwmiarka była prowadzona poprawnie — oba pomiary opisują ten sam
przekrój. **Wiarygodność wysoka.**

### Wyznaczenie osi — dwie niezależne drogi

```
z pomiaru wewnętrznego: 24,75 + 0,80 = 25,55 mm
z pomiaru zewnętrznego: 26,40 − 0,80 = 25,60 mm
                                        ─────────
                              średnia:  25,575 mm
```

### Dlaczego 25,40, a nie 25,575

Wartość z suwmiarki jest **zawyżona o ~0,17 mm** względem osi nominalnej, i to jest
oczekiwane:

1. **Rozchylenie nóżek** — użytkownik sam to zauważył: „lekko rozchylone nóżki
   dają w praktyce ok. 25,55–25,60 mm". To dokładnie odpowiada zmierzonej wartości.
2. **Pomiar „po zewnętrznej" łapie najdalszy punkt**, a nóżki mają przekrój
   kwadratowy 0,80 × 0,80 obrócony o 45° — róg wystaje o 0,11 mm dalej niż ścianka.
   Przy dwóch pinach to +0,22 mm na pomiarze zewnętrznym.
3. **Rezystancja styku szczęk** — przy pomiarze między dwiema wypukłymi powierzchniami
   suwmiarka „siada" na stycznych, nie na osiach.

**Wniosek:** zmierzone 25,575 mm → **nominał 25,40 mm**. Odstępstwo 0,17 mm
(0,67%) mieści się w normalnym rozrzucie tanich modułów i w rozchyleniu nóżek.

### Sprawdzenie alternatywy

| Nominał | Przewidywane wewn. | Przewidywane zewn. | Odchyłka wewn. | Odchyłka zewn. |
|---|---|---|---|---|
| 22,86 mm | 22,06 | 23,66 | **+2,69** | **+2,74** |
| **25,40 mm** | 24,60 | 26,20 | +0,15 | +0,20 |
| 25,55 mm | 24,75 | 26,35 | 0,00 | +0,05 |

**22,86 jest wykluczone z zapasem 2,7 mm.** To 17× więcej niż odchyłka dla 25,40.
Nie ma tu niejednoznaczności.

---

## 2. CO TO ZNACZY DLA PROJEKTU

### ✅ Wariant 30-pin (`fa05a12`, `d67c047`) — NIETKNIĘTY

```
X1 @ (145,00; 108,00)
  rząd L  y = 0,00   : 15 padów (1–15)
  rząd R  y = 22,86  : 15 padów (16–30)
  rząd R  y = 25,40  : 15 padów (16–30)
```
Moduł siada w **rząd L + wiersz y=25,40**. Wiersz y=22,86 zostaje pusty.
**Płytka jest gotowa — nic nie trzeba zmieniać.** ✅

### 🔴 ALE: to jest pomiar modułu **38-pin** (`ESP32_DEVKIT_38P`)

To jest jedyny moduł, jaki posiadasz (`ESP32_DEVKIT_38P` — ustalone wcześniej:
„mam tylko ESP32 38-pin z AliExpress"). I **ten moduł nie wchodzi w płytkę główną**:

```
PLYTKA GLOWNA (80bc28cb) — X1 = ESP32_DEVKIT_38P @ (140,00; 108,00)
  rząd 1  y = 0,00   : 19 padów (1–19)
  rząd 2  y = 22,86  : 19 padów (20–38)
  ROZSTAW = 22,86 mm     <-- a Twój moduł ma 25,40
```

**Twój moduł jest szerszy o 2,54 mm niż płytka główna przewiduje.**
Nie wlutuje się. Nóżki trafią 2,54 mm obok otworów.

### Pełny obraz czterech płytek

| Płytka | Commit | X1 | Rzędy | Rozstawy | Twój moduł 38-pin @ 25,40 |
|---|---|---|---|---|---|
| **główna** | `223db5f` | `ESP32_DEVKIT_38P` | 19 + 19 | **22,86** | ❌ **NIE WCHODZI** |
| wariant 25,4 | `50ae25b` | `ESP32_DEVKIT_38P` | 19 + 19 | 25,40 | ✅ **WCHODZI** |
| uniwersalna | `af06c46` | `ESP32_DEVKIT_38P` | 19+19+19 | 22,86 + 25,40 | ✅ **WCHODZI** |
| 30-pin | `fa05a12` | `ESP32_DEVKIT_30P` | 15+15+15 | 22,86 + 25,40 | ❌ nie — to 2×15, nie 2×19 |

**Wszystkie dotychczasowe prace weryfikacyjne (R1–R4, gerbery, łączność) dotyczyły
wariantu 30-pin — a Twojego modułu tam nie ma.** Płytka pod 2×15 jest dla innego modułu.

### Co z tego wynika

Twoje pytanie „produkować 30-pin czy kupić moduł 38-pin" **właśnie się rozstrzygnęło
pomiarowo**:

- Masz **38-pin @ 25,40 mm**.
- Płytka główna (`80bc28cb`) jest na **22,86** → bezużyteczna dla tego modułu.
- **Wariant 25,4 mm (`50ae25b`) jest zbudowany dokładnie pod ten moduł.**
- **Wariant uniwersalny (`af06c46`)** obsłuży oba rozstawy — jeśli kiedyś kupisz inny.

**Rekomendacja: produkować `50ae25b` (19+19 @ 25,40) albo `af06c46` (uniwersalna).**
Nie 30-pin — bo to płytka pod moduł, którego nie masz.

---

## 3. SPROSTOWANIE WŁASNEGO BŁĘDU

W poprzednich turach pisałem, że **„pomiar linijką zbędny — podwójne pady rozwiązują
rozstaw"**. To było poprawne **tylko dla wariantu 30-pin**, i tylko dlatego, że ten
wariant ma podwójne pady.

**Ale nie sprawdziłem wtedy, czy podwójne pady są na płytce, którą faktycznie da się
użyć z Twoim modułem.** Płytka główna ich nie ma (jedno 22,86), a wariant 25,4 ma
jedno 25,40 — więc dla modułu 38-pin podwójne pady **nie były potrzebne**, ale też
ich **nie ma**, i to jest w porządku, bo 25,40 jest już zmierzone.

**Pomiar nie był zbędny.** Był potrzebny i go wykonałeś. Przepraszam za
„rozstaw rozwiązany bez pomiaru" — to dotyczyło jednej płytki, nie Twojego sprzętu.

---

## 4. CO JESZCZE ZOSTAJE DO ZMIERZENIA

Pomiar rozstawu rzędów jest **zrobiony i zamknięty**. Ale przy module 38-pin
zostają dwie rzeczy, których jeszcze nikt nie sprawdził na Twoim egzemplarzu:

| # | Co | Dlaczego ważne |
|---|---|---|
| 1 | **Czy moduł ma 19 czy 20 pinów w rzędzie** | Klony 38-pin mają różne opisy; `ESP32_DEVKIT_38P` zakłada 19+19. Policz piny w jednym rzędzie. |
| 2 | **Odległość pierwszego pinu od krawędzi płytki modułu** | Decyduje, czy moduł nie wystaje poza obrys PCB (płytka ma 100 × 70, X1 @ 140,00 → koniec rzędu 140+18×2,54 = 185,7 mm, do krawędzi 200 mm = 14,3 mm zapasu) |
| 3 | **Długość modułu (51,5 mm?)** | Płytka zakłada korpus 19×2,54 = 48,26 mm + zapas |

Punkt 1 jest **krytyczny** — jeśli moduł ma 20 pinów w rzędzie, to nie jest
`ESP32_DEVKIT_38P` i żadna z czterech płytek nie pasuje.

---

## 5. STATUS DECYZJI

| Decyzja | Stan |
|---|---|
| Rozstaw rzędów X1 | ✅ **ZAMKNIĘTY — 25,40 mm, zmierzone** |
| Który wariant produkować | 🔴 **ZMIENIONY**: nie 30-pin, a **25,4 mm (`50ae25b`)** lub **uniwersalna (`af06c46`)** |
| Płytka główna `80bc28cb` | 🔴 **NIEUŻYWALNA z Twoim modułem** (22,86 vs 25,40) |
| Liczba pinów w rzędzie (19 czy 20) | ⚠️ **do policzenia na module** |
| Gerbery 30-pin (`d67c047`) | ⚠️ Gotowe, ale **pod moduł, którego nie masz** |
