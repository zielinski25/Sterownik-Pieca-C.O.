# Android 0.31.143 — pełnoszeroka ilustracja Trociniak–piec

- Przeniesiono kompozycję SVG z `propozycja-trociniak.html` do hero Androida i dopasowano ją do dostępnej szerokości, zachowując proporcje 420:270.
- Trociniak, murowany kanał, piec C.O. i bojler są jedną sceną; podpis Trociniaka znajduje się pod urządzeniem, nie na palenisku.
- Temperatury Trociniaka, pieca i bojlera są wstawiane z `ArtState`/telemetrii; nie ma wartości przykładowych.
- Dotknięcie pieca nadal wywołuje istniejące ustawienie temperatury zadanej. Bez zmian nastaw, sterowania ani firmware.

Kontrola statyczna/ZIP nie potwierdza builda APK ani renderu w aplikacji Android.
