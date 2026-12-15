# Android 0.31.146 — próg sceny Trociniaka uwzględnia upał

- Scena dodatkowego kotła i kanału pojawia się dopiero, gdy czujnik zasobnika/trocin pokazuje ponad 35°C oraz — przy dostępnym odczycie zewnętrznym — ponad 5°C więcej niż temperatura na zewnątrz.
- Przykład: przy 32°C na zewnątrz odczyt trocin 32°C ani 37°C nie pokaże sceny; pojawi się ona dopiero powyżej 37°C.
- Gdy czujnik zewnętrzny nie ma odczytu, obowiązuje próg ponad 35°C. Brak poprawnego odczytu temperatury trocin ukrywa scenę.
- Zmiana dotyczy wyłącznie prezentacji grafiki; nie zmienia sterowania, nastaw ani firmware.

Dodano testy dla upału 32°C i progu względem temperatury zewnętrznej. Testów i APK nie zweryfikowano buildem w środowisku bez JDK.
