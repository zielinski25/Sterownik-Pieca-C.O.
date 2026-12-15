# Android 0.31.153 — poprawka kompilacji i wykresy bez wypełnienia

- Usunięto z `Charts.kt` przekazywanie parametru `areaBand`, którego nie ma już we wspólnym `ChartCanvas`; naprawia błąd kompilacji zgłoszony przy 0.31.152.
- Usunięto też nieaktualny przełącznik wypełnienia gradientowego z ustawień wykresu. Wykresy pokazują linię serii bez poświaty pod nią.
- Ostrzeżenie `Unable to strip ... libandroidx.graphics.path.so` oznacza, że biblioteka zostaje spakowana bez stripowania; to nie było przyczyną błędu kompilacji.

Sprawdzono brak pozostałych referencji do `areaBand` i `git diff --check`. Build Androida nie został uruchomiony w tym środowisku z powodu braku JDK.
