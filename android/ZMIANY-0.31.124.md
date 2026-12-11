# Android 0.31.124 — tryb regulatora „PI na powietrzu” (02.12, rano)

Do pary z centralą **3.58.34** (`trybRegSerw = 2`). Starsza centrala nic nie traci: pole przychodzi jako 0/1,
nowy kafelek po prostu pokazuje „Jak dawniej” / „Zdarzeniowy”.

## Zmiany
- **Serwa → Regulator**: zamiast kwadracika WŁ/WYŁ jest wybór trzech trybów: **Jak dawniej / Zdarzeniowy /
  PI powietrze** (wysyła `ustaw trybRegSerw 0|1|2`). Opis pod nagłówkiem tłumaczy, co dany tryb robi.
- **Karta „REGULATOR TERAZ”**: działa też przy PI (dotąd „WYŁ — tylko podgląd”, gdy tryb ≠ 1); przy PI
  dochodzi „**powietrze NN %**” — wielkość, którą regulator prowadzi płynnie (0 % = klapa 0 i syberek na
  podłodze, 100 % = klapa na suficie, syberek 90).
- Wykres: punkt „na żywo” regulatora i znaczniki ruchów rysowane także w trybie 2.
- `PiecState`: `trybRegSerw` 0–2, nowe pole `zdU` z `zd.u` statusu.

## Build
`cd C:\SterownikCO-git\android; git pull; .\gradlew assembleDebug` →
`copy .\app\build\outputs\apk\debug\app-debug.apk "$env:USERPROFILE\Desktop\SterownikCO-0.31.124-debug.apk"`.
