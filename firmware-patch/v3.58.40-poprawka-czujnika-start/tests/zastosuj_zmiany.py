#!/usr/bin/env python3
# Zmiany v3.58.39 -> v3.58.40 (POPRAWKA CZUJNIKA PO RESTARCIE: start 1,0 °C, nauka 0,25; Telegram w °C)
"""Generator 3.58.39 -> 3.58.40. Uzycie: zastosuj_zmiany.py <main_centrala.cpp 3.58.39> <wyjscie.cpp>
Kazda zamiana musi trafic DOKLADNIE raz."""
import sys, pathlib
src, dst = sys.argv[1], sys.argv[2]
s = pathlib.Path(src).read_text(encoding="utf-8")
if 'static const char* FIRMWARE_VERSION = "v3.58.39";' not in s: sys.exit('to nie jest 3.58.39')

def rep(old, new, count=1):
    global s
    c = s.count(old)
    assert c == count, f"oczekiwano {count} wystapien, jest {c}: {old[:70]!r}"
    s = s.replace(old, new)

HDR = """// FIRMWARE_VERSION v3.58.39 -> v3.58.40 (2026-12-03) — REGULATOR: poprawka czujnika po restarcie startuje z 1,0 °C (bylo 3,0) i uczy sie 0,25/impuls (bylo 0,1); Telegram /status w °C.
//
// [v3.58.40 POPRAWKA-CZUJNIKA-START] — 2026-12-03
// Dane po wgraniu 3.58.39 (06:25–07:20): kociol 55,0–55,8 °C, a „wg regulatora” 55,8 -> 57,9 °C w 18 min przy stojacej pompie —
// regulator zamknal powietrze do minimum (u 12 -> 4 %), woda realnie spadla do 52,8 °C, po impulsie pompy poprawka „zresetowala sie”
// i regulator otworzyl (syberek 0 -> 90). Przyczyna: ZD_D_START = 3,0 °C, a realny skok odczytu przy starcie pompy to z 155 impulsow
// (30.11–03.12) mediana 0,8 °C (p25–p75 0,5–1,3); wczoraj nauczona poprawka 0,5–1,1 °C. Z ZD_UCZ 0,1 dojscie z 3,0 do ~1,0 trwa
// ~10 impulsow (~3,5 h) — po KAZDYM restarcie/OTA regulator przez ~3 h widzial kociol o ~2 °C cieplejszy niz byl (to samo 02.12 po
// restarcie 20:22 — wtedy przypisane tylko trendowi z 3 probek).
//   - ZD_D_START 3,0 -> 1,0 °C; ZD_UCZ 0,1 -> 0,25 (zbieznosc po ~4 impulsach, ~1,5 h; nadal filtr — pojedynczy dziwny impuls
//     przesuwa D najwyzej o 25 % roznicy).
//   - Telegram /status: „trend +x,x °C/h”, „poprawka x,x °C” (bylo K/h, K). JSON i log bez zmian (liczby).
// Bez zmian: reszta 3.58.39 (horyzont ~ powietrze, trend od 10 probek, EMA 0,4, OTA zapasowe /releases/latest), serwa, pompa, alarmy,
// WWW, Firebase, dziennik nastaw, telemetria.
//
"""
assert s.startswith('// FIRMWARE_VERSION v3.58.38 -> v3.58.39')
s = HDR + s
rep('static const char* FIRMWARE_VERSION = "v3.58.39";', 'static const char* FIRMWARE_VERSION = "v3.58.40";')
rep('''static const float   ZD_UCZ        = 0.1f;  // tempo uczenia D
static const float   ZD_D_START    = 3.0f;  // K, poprawka startowa (obserwacja: 2-5 K)''',
    '''static const float   ZD_UCZ        = 0.25f; // tempo uczenia D ([v3.58.40] 0,1 -> 0,25: zbieznosc po ~4 impulsach pompy)
static const float   ZD_D_START    = 1.0f;  // °C, poprawka startowa ([v3.58.40] 3,0 -> 1,0: mediana skoku przy pompie z 155 impulsow 30.11–03.12 = 0,8)''')
rep('''  s += F(" K/h, za "); s += String((int)lroundf(zd.wyprzEff)); s += F(" min "); s += String(zd.Tpred, 1);   // [v3.58.39] skuteczny horyzont
  s += F("°C, poprawka "); s += String(zd.D, 1); s += F(" K, ruchów "); s += String(zd.ruchy); s += F("\\n");''',
    '''  s += F(" °C/h, za "); s += String((int)lroundf(zd.wyprzEff)); s += F(" min "); s += String(zd.Tpred, 1);   // [v3.58.39] skuteczny horyzont [v3.58.40] °C/h
  s += F("°C, poprawka "); s += String(zd.D, 1); s += F(" °C, ruchów "); s += String(zd.ruchy); s += F("\\n");   // [v3.58.40] °C''')

pathlib.Path(dst).write_text(s, encoding="utf-8")
print("OK: 3.58.39 -> 3.58.40, 3 zamiany + naglowek, %d B" % len(s.encode('utf-8')))
