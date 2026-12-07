# Android 0.31.127 — nastawy wybierane z listy, bez „Ustaw”, natychmiastowa wysyłka i echo (02.12)

Powód (zgłoszenie): „wpisuję wartość i nie zawsze się odświeża — muszę kartę zamknąć i otworzyć, żeby zobaczyć zmianę”.
Stare pole tekstowe po wysłaniu wracało do starej wartości i czekało na status centrali (8–30 s) — wyglądało na niezapisane.

## Zmiany
- **Każda nastawa liczbowa** (Serwa, Pompa, Mieszadło, Dym, Przegrzanie, zadana na pulpicie, pozycja serwa w terminalu):
  wiersz **[−] [wartość] [+]** zamiast pola tekstowego i przycisku „Ustaw” (`Kit.kt`: `NumRow`, `NumPickerDialog`).
  - „−” / „+” wysyłają od razu `ustaw <pole> <wartość>` (krok 1; 5 dla zakresów do 1000; 10 dla progu ADC 0–4095).
  - Dotknięcie wartości otwiera **listę do wyboru** w zakresie pola (przewinięta do bieżącej); dotknięcie pozycji = wysyłka
    i zamknięcie. Żadnej klawiatury, żadnego „Ustaw”.
  - **Echo**: po wysłaniu wiersz od razu pokazuje wartość docelową (na niebiesko, podpis „Wysyłanie… czekam na
    potwierdzenie centrali”), a gdy przyjdzie świeży status z tą wartością — zostaje normalny widok. Jeśli w 15 s centrala
    nie potwierdzi (odrzuciła / brak sieci), echo znika i wraca prawdziwa wartość — widać, że się nie udało.
  - Jednostki przy wartości (°C, min, °, %, s, dni).
- **Tryb regulatora** (Serwa): po potwierdzeniu w dialogu segment od razu pokazuje nowy tryb (echo, do 15 s) z podpisem
  „Wysyłanie trybu…”. Tryb serw (Auto/Ręczny/Bezpieczna) i strategia pompy już wcześniej pokazywały stan po ACK.
- Pulpit → „Temperatura pieca” i Terminal → „Pozycja klapy/syberka”: ta sama lista zamiast wpisywania.

## Build
`cd C:\SterownikCO-git\android; git pull; .\gradlew assembleDebug` →
`copy .\app\build\outputs\apk\debug\app-debug.apk "$env:USERPROFILE\Desktop\SterownikCO-0.31.127-debug.apk"`.

## Nazwy trybów regulatora (zmiana po uwadze „nie pasuje mi «jak dawniej»”)
| nr | było | jest | co robi | kiedy przełączyć |
|---|---|---|---|---|
| 0 | Jak dawniej | **Podstawowy** | serwa ruszają tylko przy włączeniu/wyłączeniu pompy | awaryjnie / testy; regulator nie pilnuje temperatury |
| 1 | Zdarzeniowy | **Trend** | co minutę trend + przewidywanie, jeden skok, przerwa | gdy temperatura ucieka między cyklami pompy; domyślny do codziennego palenia |
| 2 | PI powietrze | **Ciągły PI** | co minutę PI dokręca „ile powietrza” o kilka %, serwa dopiero przy ≥ 10° | długie, spokojne palenie (po rozpaleniu); gdy „Trend” za bardzo buja |
Numery `trybRegSerw 0|1|2` bez zmian — centrala i Telegram nic nie muszą wiedzieć o nowych nazwach.

- Wykresy → lista przebiegów: opisy serii regulatora mówią „Regulator (Trend / Ciągły PI)” zamiast „zdarzeniowy”; chipy są stałe, w trybie Podstawowy linie regulatora są puste.
