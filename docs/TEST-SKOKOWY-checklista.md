# Test skokowy pieca — checklista (aplikacja Android, arkusz **Serwo**)

Cel: jedna wyraźna zmiana powietrza bez regulatora → z krzywej temperatury wychodzą K, τ, θ → nastawy PI (SIMC).
Czas: ~3 h w dzień, paliwo ustabilizowane (nie tuż po rozpaleniu). Pompa, mieszadło, alarmy — bez zmian.
Używaj **aplikacji** (nie lokalnego panelu WWW — tam tryb Ręczny sam wygasa po 60 min).

Suwaki w aplikacji to % zakresu roboczego: **Klapa 0 % = 0°**, **Syberek 0 % = 45° (min), 100 % = 90°** (przy nastawach katMaxKlapy 180, katMinSyberka 45).

## 0. Przed startem
- [ ] Zadana pieca zostaje 55 — nic nie zmieniaj w nastawach regulatora.
- [ ] Zapisz, gdzie stoi teraz syberek (kafelek „klapa · syberek”, albo arkusz Serwo).

## 1. Faza spokoju (≥ 60 min) — bez ruchu serw
- [ ] Serwo → **Ręczny**.
- [ ] **Klapa 0 %.**
- [ ] **Syberek** = tyle, ile miał regulator (zaokrąglij do 10 %). Jeśli nie wiesz: **30 %** (≈ 59°).
- [ ] Czekaj. Zerkaj co 15 min. Kryterium „stabilnie”: w ostatnich **30 min T zmieniła się o mniej niż 2 °C** (fale ±1 °C co 21 min od pompy są normalne).
  - T spada > 2 °C/30 min → syberek **+20 %**, licz 30 min od nowa.
  - T rośnie > 2 °C/30 min → syberek **−20 %**, licz 30 min od nowa.
- [ ] Gdy stabilnie przez 30–60 min → zapisz: godzina, T, pozycja syberka.

## 2. Skok (100 min) — JEDEN ruch, potem nic
- [ ] Jeśli T < 52 °C: syberek **+45 %** (np. 30 → 75). Jeśli T 52–58 °C: syberek **+30 %** (np. 30 → 60). Jeśli T > 58 °C: syberek **−30 %** (skok w dół).
- [ ] **Zapisz godzinę i minutę ruchu.** Klapa zostaje 0 %.
- [ ] Przez 100 min **nie dotykaj serw, zadanej, mieszadła ręcznie**. Temperatura najpierw przez kilkanaście minut „nic nie robi”, potem rusza — to normalne, nie poprawiaj.
- [ ] Bezpiecznik: T > **68 °C** → syberek z powrotem na pozycję z fazy 1 (test i tak jest zaliczony od momentu ruchu).

## 3. Powrót (opcjonalnie, 90 min)
- [ ] Syberek z powrotem na pozycję z fazy 1, zapisz godzinę, 90 min bez ruchu.

## 4. Koniec
- [ ] Serwo → **Auto** (regulator Ciągły PI wraca sam).
- [ ] Eksport `/piec/telemetry/1m` za ten dzień → do analizy: `python3 symulacje/test_skokowy.py "2026-12-04 HH:MM" "2026-12-04 HH:MM"`
  (pierwsza data = minuta ruchu z fazy 2, druga = koniec fazy 2 lub 3).

Czego nie robić: nie zmieniaj zadanej ani trybu regulatora w trakcie; nie rób testu, gdy w ciągu ostatniej godziny był zasyp/rozpalanie; nie „pomagaj” klapą.
