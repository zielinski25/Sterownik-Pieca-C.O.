# Android 0.31.133 — pełnoekranowe „Możliwe wygasanie”

- Gdy centrala aktywuje ostrzeżenie albo zgłasza kolejne przypomnienie co 15 min, aplikacja pokazuje pełnoekranowy ekran i odtwarza jedną serię czterech krótkich piknięć.
- Powiadomienie jest zwykłym ostrzeżeniem informacyjnym: nie uruchamia alarmowej pętli dźwięku ani nie steruje piecem.
- Przycisk „Wyłącz powiadomienia dla wszystkich” wysyła osobną komendę `wygasanie_mute` do centrali. Po potwierdzeniu centrali wszystkie telefony przestają ponawiać alert; bursztynowy baner pozostaje do resetu warunku.
- Centrala ponawia zdarzenie co 15 min, dopóki ostrzeżenie jest aktywne i nikt go nie potwierdzi. Telegram trafia wyłącznie do aktualnie skonfigurowanego czatu; po globalnym potwierdzeniu kolejne wiadomości dla tego ostrzeżenia są zatrzymane.
- Monitor w tle i aplikacja na pierwszym planie współdzielą deduplikację, aby ten sam snapshot nie wygenerował podwójnych piknięć. W tle wymagane jest działanie istniejącego monitoringu oraz uprawnienie Androida do powiadomień.
- Zmiany nie ingerują w PI, serwa, pompę ani alarmy dymu/przegrzania.

Testy hostowe maszyny stanów i statyczne kontrole zostały uruchomione. Pełny build Gradle oraz test FSI na urządzeniach pozostają do potwierdzenia poza sandboxem.
