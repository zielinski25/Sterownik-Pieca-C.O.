# KOMPLET — PiCommander

Stan na **2026-11-30**. Ten plik jest kopiowany do ZIP-a jako `CZYTAJ-MNIE.md`.

| co | wersja | gdzie | stan na sprzęcie |
|---|---|---|---|
| Aplikacja Android PiCommander (`com.picommander.app`, Compose, 1 Activity) | **0.1.1** (versionCode 101) | repo `PiCommander/`, Drive `03-Android` | nie wgrana — pierwszy build na PC |
| Skrypt budujący `BUDUJ-ANDROID.ps1` | 0.1.1 (czysty ASCII — naprawiony po błędzie parsowania 0.1.0) | katalog projektu | gotowy |
| Testy JVM (Device/NetTools/Format) | 0.1.1 | `app/src/test/` | uruchamiane w buildzie (`:app:testDebugUnitTest`) |

**Co robi aplikacja (zakres 0.1.x):** lista urządzeń w sieci domowej + dodawanie ręczne,
skaner sieci (CIDR /24, porty 22/80/8080/443/23/9100), terminal SSH (komendy exec),
explorer plików SFTP (przegląd, wgrywanie, pobieranie, edycja tekstu, rename, delete, mkdir),
Wake-on-LAN. Bez Firebase, bez usługi w tle, bez widżetu (decyzja użytkownika 30.11.2026).

**Urządzenia docelowe u użytkownika:** Raspberry Pi/serwery, ryby (ryby-led),
dekoder telewizyjny, drukarka Ender 3, inne urządzenia w LAN (192.168.100.x).

**Historia:** 0.1.0 — pierwsze wydanie (skrypt budujący miał błąd kodowania UTF-8);
0.1.1 — naprawiony skrypt (czysty ASCII), kod aplikacji bez zmian.

**Jak zbudować (PC, PowerShell):**
```powershell
$z="$env:USERPROFILE\Downloads\PiCommander-Android-0.1.1-PELNY-PROJEKT.zip"
$d="$env:USERPROFILE\Documents\PiCommander-0.1.1"
Remove-Item $d -Recurse -Force -ErrorAction SilentlyContinue
Expand-Archive -LiteralPath $z -DestinationPath $d -Force
powershell -NoProfile -ExecutionPolicy Bypass -File "$d\BUDUJ-ANDROID.ps1"
```
APK wyląduje w `C:\Users\Rafcio\Downloads\PiCommander-0.1.1-debug.apk` z sumą SHA256.

**Ważne zasady (z PRZEKAZANIE-NOWY-WATEK.md):** kompletne paczki (nigdy łatki), jeden
KOMPLET w `01-Aktualne` (stare do kosza), pliki publiczne + SHA256, komendy z pełnymi
ścieżkami, po polsku. Nigdy dwa różne buildy pod jednym numerem wersji.
**Pliki `.ps1` zawsze czysty ASCII lub UTF-8 z BOM** (PowerShell 5.1 + CP1250).
