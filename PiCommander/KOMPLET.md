# KOMPLET — PiCommander

Stan na **2026-11-30**. Ten plik jest kopiowany do ZIP-a jako `CZYTAJ-MNIE.md`.

| co | wersja | gdzie | stan na sprzęcie |
|---|---|---|---|
| Aplikacja Android PiCommander (`com.picommander.app`, Compose, 1 Activity) | **0.2.1** (versionCode 103) | repo `PiCommander/`, Drive `03-Android` | 0.1.1 działała; 0.2.0 nie skompilowała się (duplikat Pal/PiTheme) — 0.2.1 naprawia |
| Skrypt budujący `BUDUJ-ANDROID.ps1` | 0.2.1 (czysty ASCII, wersja czytana z build.gradle.kts) | katalog projektu | sprawdzony na PC Rafała |
| Testy JVM (Device/NetTools/Format) | 0.2.1 (18 testów) | `app/src/test/` | uruchamiane w buildzie (`:app:testDebugUnitTest`) |

**Co robi aplikacja (zakres 0.2.x):** lista urządzeń w sieci domowej + dodawanie ręczne,
skaner sieci (CIDR /24 grupami po 32 hosty, porty 22/80/8080/5000/443/23/9100/8000),
terminal SSH (komendy exec), explorer plików SFTP (przegląd, wgrywanie, pobieranie,
edycja tekstu, rename, delete, mkdir), Wake-on-LAN. Grafika: gradienty, karty z ikonami
wg typu, puste stany, postęp w procentach. Bez Firebase, bez usługi w tle, bez widżetu.

**Urządzenia docelowe u użytkownika:** Raspberry Pi/serwery, ryby (ryby-led),
dekoder telewizyjny, drukarka Ender 3 (OctoPrint port 5000), inne urządzenia w LAN
(192.168.100.x).

**Historia:** 0.1.0 — start (błąd kodowania skryptu); 0.1.1 — skrypt ASCII, build OK;
0.2.0 — skaner + grafika (nie skompilowała się: duplikat deklaracji UI);
0.2.1 — usunięty stary `Theme.kt`, brak duplikatów.

**Jak zbudować (PC, PowerShell):**
```powershell
$z="$env:USERPROFILE\Downloads\PiCommander-Android-0.2.1-PELNY-PROJEKT.zip"
$d="$env:USERPROFILE\Documents\PiCommander-0.2.1"
Remove-Item $d -Recurse -Force -ErrorAction SilentlyContinue
Expand-Archive -LiteralPath $z -DestinationPath $d -Force
powershell -NoProfile -ExecutionPolicy Bypass -File "$d\BUDUJ-ANDROID.ps1"
```
APK wyląduje w `C:\Users\Rafcio\Downloads\PiCommander-0.2.1-debug.apk` z sumą SHA256.

**Ważne zasady (z PRZEKAZANIE-NOWY-WATEK.md):** kompletne paczki (nigdy łatki), jeden
KOMPLET w `01-Aktualne` (stare do kosza), pliki publiczne + SHA256, komendy z pełnymi
ścieżkami, po polsku. Nigdy dwa różne buildy pod jednym numerem wersji.
**Pliki `.ps1` zawsze czysty ASCII lub UTF-8 z BOM** (PowerShell 5.1 + CP1250).
**Po przenoszeniu deklaracji Kotlin między plikami — kasuj stary plik i grepuj duplikaty.**
