# „Jak ogarnąć ten piec” — internet + symulacje (04.12 po południu)

## 1. Diagnoza z danych: przy zamkniętym powietrzu piec i tak grzeje za mocno
65 odcinków z u = 4 % (mediana 8 min, max 24 — regulator zaraz otwiera po dołku pompowym). W 12 dłuższych (≥ 12 min)
T przy zamkniętym powietrzu **rośnie w 9 z 12** (+3…+17 °C/h przy 56–60 °C), 04.12 06:02 +16,8 °C/h przy 59–63 °C.
Czyli: ogień na samym przecieku (nieszczelności + ciąg) daje **więcej ciepła, niż dom odbiera przy pompie 1 min / 20 min**.
Tego nie naprawi żadne Kp/Ti — regulator nie ma już czego zamknąć. Są tylko dwie dźwignie: **mniej przecieku**
(szczelność, ciąg) albo **większy odbiór ciepła** (pompa).

## 2. Symulacja środków zaradczych (`sym_ograc.py` → `WYNIKI-ograc.txt`; model A, 8 nocy × 12 h, paliwo jak sym3)
Warunki „04.12 dzień”: zamknięte powietrze → równowaga 63 °C, dołek pompowy 2,5 °C.
| wariant | T śr | pasmo | max | czas > 62 °C |
|---|---|---|---|---|
| bazowy PI 0,05/50 | 64,0 | 0,95 | 69,6 | 70 % |
| bazowy 0,08/50 | 65,2 | 0,91 | 70,6 | 85 % |
| mrożenie przewidywania 15 min po pompie | 64,0 | 0,95 | 69,5 | 70 % |
| bez przewidywania | 63,9 | 0,95 | 69,5 | 70 % |
| zadana 58 | 65,4 | 0,94 | 70,6 | 89 % |
| **szczelny (przeciek ÷ 2)** | 62,4 | 0,94 | 67,6 | 49 % |
| **pompa+ (odbiór × 1,8 gdy T > zad + 2)** | **56,9** | **0,26** | 57,8 | 0 % |
Warunki „noc” (zamknięte → 50 °C, dołek 1,0): wszystkie warianty 55,5–57,5 / pasmo 0,8–1,0; pompa+ najlepsza (0,77),
zadana 58 → T śr 59,1. Mnożnik 1,8 dla pompy jest **zgadnięty** (1/10 zamiast 1/20) — kierunek pewny, liczba nie.
Wniosek: w reżimie mocnego ognia regulator powietrza jest bez znaczenia (mrożenie/przewidywanie/Kp = 0 różnicy),
liczy się tylko odbiór ciepła i szczelność.

## 3. Internet — co robią inni
* Polskie źródła o kotłach zasypowych: za silny ciąg kominowy = za szybkie spalanie, niestabilna praca, „wyrywanie”
  spalin; norma praktyczna dla kotłów do 15–25 kW to **14–20 Pa**; gdy ciąg jest większy, ogranicza się go
  **regulatorem ciągu (klapowym) na rurze dymowej** — klapa z odważnikiem wpuszcza powietrze do komina i trzyma
  podciśnienie na nastawie (np. DARCO RCO 10–35 Pa); trzeba też sprawdzić szczelność drzwiczek i sznurów —
  „fałszywe powietrze” (instalreporter.pl, warmes.pl). Nasz szacunek ciągu dla komina 7 m: ~30 Pa — powyżej 14–20.
* Poradniki miarkowników: „jeśli temperatura przelatuje ponad nastawę — łańcuszek za długi albo **ciąg kominowy
  zbyt mocny**”; po poprawnym ustawieniu klapka przy zadanej ma być uchylona 1–2 mm (dlk.net.pl).
* Kotły na drewno (Froling, hearth.com, pmmag.com): nadmiar mocy rozwiązuje się **buforem** i modulacją odbioru
  (pompa 0–10 V / zawór), nie dławieniem ognia; pompa z histerezą, nie bez.
* Smith predictor / kompensacja opóźnienia (controlglobal.com, MathWorks): dla procesów z dominującą inercją (nasz
  przypadek, τ ≫ θ) zysk w tłumieniu zakłóceń wobec dobrze nastrojonego PI jest mały — nie warto komplikować.

## 4. Co z tego wynika — konkretne kroki
1. **Dziś, bez firmware (test):** w aplikacji pompa Wybór 1 „Trociniak”: **Czas OFF 20 → 10 min** (ON 1 bez zmian)
   na kilka godzin. Jeśli T zejdzie w stronę zadanej, a huśtawka zmaleje — diagnoza potwierdzona. Dom ma 14–15 °C,
   ciepło ma gdzie iść.
2. **Firmware 3.58.43 — „hamulec pompą”:** w trybie czasowym, gdy T kotła > zadana + `hamulecDelta` (domyślnie 3 °C,
   ustawialne), pompa pracuje ciągle, aż T < zadana; poza tym cykl bez zmian. To była pozycja „hamulec T > zad + 2” z
   listy otwartych — teraz ma twarde uzasadnienie.
3. **Mechanika (do sprawdzenia przez użytkownika):** skąd ogień bierze powietrze przy zamkniętym syberku i klapie —
   pokrywa kosza na trociny (powietrze przez słup trocin?), drzwiczki, popielnik, sznury. Pomiar/ocena ciągu;
   **regulator ciągu na rurze dymowej** (10–35 Pa, ok. 100–200 zł) jako sposób na przeciek i wiatr naraz.
4. **PI:** bez zmian (0,05/50) — w tym reżimie i tak nie decyduje. Mrożenie przewidywania po pompie: w modelu zero
   zysku, w danych widać otwieranie do 40–57 % po dołku — zostawić jako opcję do sprawdzenia po hamulcu, nie przed.
