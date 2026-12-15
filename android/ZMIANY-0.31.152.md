# Android 0.31.152 — wykresy jako sama kreska

- Usunięto kolorowe wypełnienie/poświatę pod seriami wykresów.
- Zostają kolorowe linie serii oraz dotychczasowe osie, siatka, znaczniki i interakcje.
- Zmiana dotyczy wykresów telemetrycznych renderowanych przez wspólny ChartCanvas.

`git diff --check` sprawdzono. Build i testy Gradle nie zostały uruchomione w tym środowisku (brak JDK).
