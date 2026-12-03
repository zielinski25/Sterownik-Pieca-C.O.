# 01.12 popołudnie — dlaczego piec „wolno reagował” (eksport Firebase 13:50–17:05)

Źródło: `akwarium-367be-default-rtdb-01-export (2).json` (rekordy 1‑min, pola `k`, `s`, `zd_*`, `state`).
Wykres: `2026-12-01-popoludnie-klapa-syberek.png`.

## Co pokazują surowe dane

| Czas | Ruch regulatora | Klapa (°) | Syberek (°) | Ogrz |
|---|---|---|---|---|
| 14:06 | otwórz | 0 | 66→70 | 52,8 |
| 14:21 | zamknij | 0 | 70→62 | 52,8 |
| 14:36 | zamknij | 0 | 62→54 | 53,3 |
| 14:51 | otwórz | 0 | 54→62 | 51,8 |
| 15:06 | otwórz | 0 | 62→70 | 50,3 |
| 15:21 | otwórz | 0 | 70→78 | 50,8 |
| 15:47 | otwórz | 0 | 78→82 | 51,0 |
| 16:02 | otwórz | 0 | 82→90 (max) | 50,3 |
| 16:17 | otwórz | 0→22 | 90 | 49,5 |
| 16:32 | otwórz | 22→36 (max) | 90 | 47,5 |
| 16:32–17:05 | — (wszystko na 100 %) | 36 | 90 | 46,3–48,0 |

1. **Klapa stała na 0° od 14:00 do 16:17** — przez 2 h 10 min regulator „otwierał” wyłącznie syberkiem,
   małymi krokami (8°/ruch, co 15 min). Dopiero po dojściu syberka do 90° zaczął otwierać klapę.
2. Ruchy syberka (54–90°) nie mają widocznego wpływu na czerwoną — huśtawka 49↔55 szła swoim rytmem
   niezależnie od nich.
3. **Od 16:32 klapa i syberek są na maksimum**, a temperatura przez 33 min stoi na 46–48 °C.
   Piec przy pełnym otwarciu nie dochodzi do zadanej → brak paliwa/żaru, nie nastawy.

## Wnioski

- „Duża bezwładność” z wykresu w aplikacji to w rzeczywistości **powolne przechodzenie regulatora przez
  zakres syberka** (6 ruchów × 15 min = 1,5 h), zanim w ogóle ruszył klapę.
- Prognoza przy W 30 (do 15:25) myliła się o 4–5 °C; przy W 20 trzyma się czerwonej na 1–1,5 °C.
- Poprawka czujnika D: po odświeżeniu pompą kocioł wg reg. = czujnik, potem rośnie do +1,5…+2 °C. OK.
- Bit `state` 4 (czujnik dymu włączony) zgasł o 16:43 i `dym` = 0 — czujnik dymu wyłączony.

## Do rozważenia (po dołożeniu paliwa, jedna zmiana naraz)

1. Najpierw paliwo — bez tego żadna ocena nastaw nie ma sensu.
2. Jeśli huśtawka wróci: **skokSyberka 10 → 20** (syberek przejdzie zakres w 2–3 ruchach zamiast 5–6),
   albo w firmware: przy otwieraniu ruszać klapą równolegle z syberkiem, nie dopiero po jego maksimum.

## Dopisek — wieczór 17:40–20:38 (eksport „(3)”)

- Pompa C.O. (bit 1) chodzi **regularnie co 21 min po 2 min**: 17:56, 18:17, 18:38, 18:59, 19:20, 19:41, 20:02, 20:23.
  (Wcześniejsza teza o 48‑minutowej przerwie pompy była błędna — źle odczytane kreski na zrzucie.)
- Każdy bieg pompy daje na czujniku Ogrz. „garb” +1…2 °C przez ~3 min, potem spadek — to artefakt czujnika,
  który regulator koryguje poprawką D (po biegu pompy Tkor = czujnik, potem rośnie do +1,5…2 °C). Działa.
- **18:12–18:17: skok 50,0 → 53,8 °C w 5 min** przy klapie 36/36°, syberku 90/90° i bez dokładania —
  najpewniej osunięcie się / odsłonięcie żaru. Nie pompa.
- **18:25 ▼ klapa 36 → 25°** (prognoza 56,1 > 56; realny szczyt 53,8 — prognoza na stromej rampie przesadziła o 2,3 °C).
  **18:50 ▲ klapa 25 → 36°.** Między tymi ruchami czerwona spadła do 51,8 i **wróciła do 53,8 przy klapie 25°** —
  różnica 25° vs 36° nie dała widocznego efektu.
- Od 19:05 stały spadek do **44,0 °C o 20:00**, potem 46–48 i znów w dół (20:38: 46,0). Pełne powietrze od 16:32 = 4 h.
- Bit `state` 4 (czujnik dymu włączony) zgasł o 19:36 (wcześniej 16:43–~17:30).

**Otwarte pytanie (rozstrzygające):** czy klapa przy 36° serwa jest fizycznie podniesiona do końca?
Mechanizm to szpula + sznurek, dawniej pełny skok = 180° serwa. Jeśli 36° to ~1/5 skoku, „100 %” regulatora
oznacza klapę ledwo uchyloną i cały wieczór piec nie dostawał powietrza, o które regulator prosił.
