# Android 0.31.132 — cztery piknięcia dla „Możliwe wygasanie”

- Przy nowym ostrzeżeniu aplikacja wyświetla zwykłe powiadomienie Androida z własnym, krótkim dźwiękiem: dokładnie 4 piknięcia.
- Kanał pozostaje oddzielony od alarmów dymu i przegrzania: bez pętli alarmowej, pełnoekranowego alarmu ani zmian sterowania piecem.
- Powtórka ostrzeżenia zgłoszona przez centralę (`wygasanie_seq`, zwykle co 60 min) ponownie wyświetla powiadomienie i odtwarza cztery piknięcia.
- Każda instalacja aplikacji odbiera własne powiadomienie lokalne, gdy aplikacja odbierze nowy status i ma zezwolenie na powiadomienia. Telegram pozostaje niezależny i trafia na skonfigurowany czat właściciela centrali.
- Zmieniono identyfikator kanału Androida, aby istniejące instalacje nie zachowały starego kanału z dźwiękiem domyślnym. Użytkownik może nadal wyciszyć lub zmienić kanał w ustawieniach Androida.
- Brak zmian w firmware, regulatorze PI, serwach, pompie i logice alarmów bezpieczeństwa.

Pełny build Androida oraz odsłuch na rzeczywistych telefonach wymagają weryfikacji poza tym testem źródłowym.
