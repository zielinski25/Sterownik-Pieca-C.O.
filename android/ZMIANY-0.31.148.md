# Android 0.31.148 — stabilna kolorowa ikona aplikacji

- Usunięto warstwę `monochrome` z adaptacyjnej ikony launchera. Android nie powinien już zastępować kolorowej grafiki ikoną tematyczną (tintowaną przez motyw systemu/launchera).
- Zachowano standardową kolorową ikonę foreground/background.
- Bez zmian w ekranie dashboardu, sterowaniu, nastawach ani firmware.

Powód: poprzednie zasoby deklarowały tę samą kolorową warstwę jako monochromatyczną; Android 13+ launchery z włączonymi ikonami tematycznymi mogą wyświetlać ją w zmienionej stylistyce. Zmiana została zweryfikowana statycznie oraz `git diff --check`; build APK nie był uruchomiony w tym środowisku (brak JDK).
