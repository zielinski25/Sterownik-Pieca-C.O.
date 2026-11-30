# PiCommander

Menedżer urządzeń w sieci domowej dla Androida: **wyszukiwanie i dodawanie urządzeń**,
**explorer plików (SFTP)**, **komendy SSH**, **Wake-on-LAN**. Połączenia wprost w LAN —
bez chmury. Obsługuje Raspberry Pi, serwery Linux, ESP, dekodery, drukarki i inne sprzęty.

## Struktura
- `app/` — aplikacja (Kotlin + Compose), pakiet `com.picommander.app`
- `BUDUJ-ANDROID.ps1` — skrypt budujący dla PC (testy + APK + SHA256), czysty ASCII
- `ZMIANY-0.2.1.md` — historia zmian i plan
- `KOMPLET.md` — tabela „co / wersja / gdzie / stan" (kopiowana do ZIP jako CZYTAJ-MNIE.md)

## Budowanie
```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\BUDUJ-ANDROID.ps1
```
Wymagania: Android SDK 35, JDK 17 (Adoptium lub JBR Android Studio).
