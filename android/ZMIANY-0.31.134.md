# Android 0.31.134 — nastawy ostrzeżenia z centrali 3.60 / 3.61

Bazuje na 0.31.133 (pełnoekranowe „Możliwe wygasanie", 4 piknięcia, wspólne wyciszenie,
powtórka co 15 min). Nie zmienia alarmów dymu ani przegrzania, nie zmienia sterowania piecem.

## Nowe nastawy (te same pola, co w centrali)

| nastawa | pole centrali | zakres | od wersji centrali |
|---|---|---|---|
| Deficyt temperatury | `dolozDeficyt` | 1–20 °C (domyślnie 7) | 3.60.0 |
| Przypomnienie ostrzeżenia | `dolozPrzyp` | 0–240 min (0 = bez przypomnień) | 3.60.0 |
| Próg trendu | `dolozTrend` | 0–10 °C/h (domyślnie 1) | 3.61.0 |

Wiersz pojawia się **tylko wtedy, gdy centrala faktycznie raportuje to pole**. Starsza centrala
nie pokazuje zera udającego nastawę — po prostu tego wiersza nie ma.

## Ostrzeżenie mówi, co się stało

Wcześniej powiadomienie i baner głosiły tylko „sprawdź palenisko". Teraz dokładają konkret
z tych samych pól, na których centrala uzbroiła ostrzeżenie:

```
kocioł 57.4 °C, zadana 65.0 °C → deficyt 7.6 °C (próg 7 °C) · powietrze 99 % · trend -0.5 °C/h
```

Puste pola znikają z opisu — brak zadanej nie tworzy wymyślonego deficytu.
To samo zdanie trafia do powiadomienia, na ekran pełnoekranowy i na baner pulpitu.

## Zgodność nastaw — która centrala jest wgrana

W „Więcej → System" karta **ZGODNOŚĆ NASTAW** pokazuje jednym zdaniem, co raportuje centrala:

* `deficyt tak · przypomnienia tak · próg trendu tak` → centrala 3.61.0+
* `deficyt tak · przypomnienia tak · próg trendu nie` → centrala 3.60.x
* wszystkie `nie` → centrala 3.58.43–3.59.x (trzeba wgrać 3.61.0 dla deficytu 7 °C)
* `brak danych` → centrala nie wysyła nawet progu powietrza

Wersja centrali czytana jest z pola `fw`, a nie z nazwy pliku — jeśli `fw` nie ma, aplikacja
mówi „nie wiadomo", zamiast zgadywać.

## Poprawka nazwy

Karta „APLIKACJA WEB PRO" pokazywała wersję **aplikacji Android** pod etykietą interfejsu WWW.
Teraz to „APLIKACJA (wersja aplikacji)".

## Weryfikacja

* Logika nowych funkcji skompilowana i uruchomiona poza Androidem (kotlinc 2.0.21 + org.json):
  wersjonowanie centrali 11/11, opis warunku 7/7 — bez błędów.
* Testy jednostkowe projektu: `WygasanieNastawy361Test` (8 testów) — parsowanie pól, brak pól
  w starszej centrali, wartości poza zakresem, podsumowanie warunku.
* Bilans nawiasów każdego zmienionego pliku identyczny z oryginałem (różnica 0).
* **Nie zbudowano APK** — brak Android SDK/JDK 17 w środowisku, w którym powstała zmiana.

## Czego świadomie NIE zrobiono

* Nie dodano pola „prognoza wygasania / czas do zgaśnięcia" — wymagałoby nowych danych
  z centrali, a nie tylko przepisania istniejących nastaw.
* Nie ruszano wykresów, telemetrii, OTA i widgetów.
