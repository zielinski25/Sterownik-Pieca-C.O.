# Android 0.31.121 — poprawki opisów karty „Regulator teraz” (01.12.2026)

Tylko etykiety, bez zmian w danych i wykresie.

- **Trend: `K/min` → `K/h`.** Centrala liczy nachylenie na minutę i mnoży ×60 (`zdNachylenie()`),
  więc `v` w statusie `zd` jest w K/h. Przy `v = -0.96` kocioł stygnie ~1 K na godzinę, nie na minutę.
- **„poprawka czujnika” → „poprawka czujnika D (maks. po postoju pompy)”.** Pole `d` w statusie to
  nauczona amplituda `zd.D`, a nie bieżąca poprawka. Bieżąca = `Tkor − surowa` i rośnie od 0 (tuż po
  pracy pompy) do ~D. Dlatego `czujnik 50,8 + 2,3 ≠ wg regulatora 52,2` nie jest błędem.
- Dopisek, że „czujnik” to odczyt na żywo, a „wg regulatora”/„za N min” pochodzą z ostatniego kroku
  regulatora (co 60 s) — stąd możliwa rozbieżność do minuty.
- Nagłówek sekcji: „centrala ≥ 3.58.30”.

Budowa: `cd C:\SterownikCO-git\android; git pull; .\gradlew assembleDebug`.
