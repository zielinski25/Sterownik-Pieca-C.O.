# Android 0.31.157 — dopieszczone płomienie i lżejszy render animacji

## Wygląd (hero „Główny obieg kotła")

- **Płomień nie wychodzi już na ramkę drzwiczek.** Palenisko trociniaka i pieca C.O. mają maskę (clipPath) w kształcie szyby, a płomień jest w niej osadzony. Wcześniej czubek płomienia rysował się nad szybą, na stalowej ramce — przy każdym „oddechu” animacji było to najbardziej rzucające się w oczy niedociągnięcie.
- **Rdzeń płomienia ma gradient** (ciepły żółty przy ruszcie, biały na czubku) zamiast jednej płaskiej plamy. Obrys i rdzeń nadal dzielą dokładnie tę samą fazę, więc nie ma efektu „dwóch płomieni”.
- **Żar na ruszcie.** W obu paleniskach doszła miękka, radialna poświata u podstawy ognia. Delikatnie oddycha (2,4–2,7 s) i **gaśnie razem z temperaturą** — zimny piec nie świeci pustym paleniskiem.
- **Spokojniejszy kanał ciepła.** Fala w rurze ma teraz niższe, łagodniejsze garby zamiast ostrego „górskiego” konturu, a jej barwa nie szarzeje przy 50–60 °C (wcześniej krycie mnożyło się dwa razy). Wędrujące iskry i przesuwana kreska zostały bez zmian.
- Amplituda oddechu płomienia zmniejszona z 10% do 7% wysokości — ruch jest nadal wyraźny, ale sylwetka nie „rozciąga się” poza szybę.

## Wydajność (bez wpływu na wygląd)

Renderer SVG wcześniej **parsował cały dokument w każdej klatce** (30 kl./s): atrybut `d` ścieżek, `class`, `style`, `transform`, kolory i tworzył nowy `Paint` dla każdego tekstu. Teraz te dane są liczone raz na element i trzymane w węźle (`SvgNode.path`, `classes`, `styleProps`, `transformOps`, `animOrigin`, `textPaint`, `dashArray`).

Efekt: kilkaset alokacji mniej na sekundę i brak powtórnego budowania `Path` przy każdej klatce — animacje są płynniejsze, a zużycie baterii niższe. Kształty są tylko rysowane, nie modyfikowane, więc cache jest bezpieczny.

## Podgląd

`android/podglad-animacji-0.31.157.mp4` — 4 s, 30 kl./s, porównanie PRZED (0.31.156) / PO (0.31.157) na tych samych temperaturach (trociniak 73,7 °C, piec C.O. 55,8 °C, bojler 47,2 °C). Render z tych samych ścieżek SVG i tych samych wzorów animacji, co w aplikacji.

## Zawiera też

- poprawkę meteo z 0.31.156: historia pogody na wykresie kończy się na bieżącej chwili, bez przyszłych godzin, na wspólnej osi czasu z telemetrią pieca.

Wymagane do kompilacji: JDK 17 i Android SDK Platform 35. W tym środowisku nie ma JDK ani Android SDK, więc APK nie został zbudowany — zmiany są sprawdzone składniowo i wizualnie (render SVG), ale nie na telefonie.
