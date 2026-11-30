# BUDUJ-ANDROID.ps1 - PiCommander (wersja czytana z app/build.gradle.kts)
# Uruchom z katalogu projektu (PowerShell):
#   powershell -NoProfile -ExecutionPolicy Bypass -File .\BUDUJ-ANDROID.ps1
# UWAGA: ten plik musi byc czystym ASCII - PowerShell 5.1 czyta UTF-8 bez BOM zle
# (pauza "-" zamienia sie w cudzyslow i lamie parsowanie).
$ErrorActionPreference = "Stop"
Set-Location -Path $PSScriptRoot

Write-Host "== PiCommander - budowanie ==" -ForegroundColor Cyan

# --- 1. Android SDK ---
$sdk = $env:ANDROID_HOME
if (-not $sdk) { $sdk = "$env:LOCALAPPDATA\Android\Sdk" }
if (-not (Test-Path "$sdk\platform-tools")) {
    throw "Nie znaleziono Android SDK (sprawdz ANDROID_HOME albo C:\Users\Rafcio\AppData\Local\Android\Sdk)"
}
$sdkUnix = $sdk -replace '\\', '/'
Set-Content -Path "local.properties" -Value "sdk.dir=$sdkUnix" -Encoding ascii
Write-Host "SDK: $sdk"

# --- 2. JDK 17 ---
if (-not $env:JAVA_HOME -or -not (Test-Path "$env:JAVA_HOME\bin\java.exe")) {
    $jbr = "C:\Program Files\Android\Android Studio\jbr"
    $adoptium = Get-ChildItem "C:\Program Files\Eclipse Adoptium\jdk-17*" -Directory -ErrorAction SilentlyContinue | Select-Object -First 1
    if (Test-Path "$jbr\bin\java.exe") {
        $env:JAVA_HOME = $jbr
    } elseif ($adoptium) {
        $env:JAVA_HOME = $adoptium.FullName
    } else {
        throw "Nie znaleziono JDK 17 (Adoptium ani JBR z Android Studio)"
    }
}
Write-Host "JAVA_HOME: $env:JAVA_HOME"

# --- 3. Testy + build ---
Write-Host "== Testy JVM + assembleDebug ==" -ForegroundColor Cyan
& ".\gradlew.bat" --no-daemon :app:testDebugUnitTest :app:assembleDebug
if ($LASTEXITCODE -ne 0) { throw "Build nie przeszedl (kod $LASTEXITCODE)" }

# --- 4. APK do Downloads + SHA256 ---
$apk = "app\build\outputs\apk\debug\app-debug.apk"
if (-not (Test-Path $apk)) { throw "Nie znaleziono APK: $apk" }
$ver = (Select-String -Path "app\build.gradle.kts" -Pattern 'versionName = "(.+)"').Matches[0].Groups[1].Value
$docel = "$env:USERPROFILE\Downloads\PiCommander-$ver-debug.apk"
Copy-Item $apk $docel -Force
Write-Host ""
Write-Host "== GOTOWE ==" -ForegroundColor Green
Write-Host "APK: $docel"
Write-Host "SHA256:"
(Get-FileHash $docel -Algorithm SHA256).Hash
