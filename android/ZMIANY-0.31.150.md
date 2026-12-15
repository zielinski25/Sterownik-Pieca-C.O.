# Android 0.31.150 — żywsza scena kotłowni i czytelne temperatury

- Zastąpiono statyczny wzór cegieł w łączniku prostym metalowym kanałem z płynącymi, przesuniętymi fazowo smugami i żarzącymi się cząstkami w kierunku pieca C.O.
- Płomienie w obu paleniskach dostały niezależne, niesynchroniczne języki ognia, szybkie migotanie i unoszące się żary; intensywność i tempo nadal zależą od temperatury.
- Temperaturę Trociniaka przeniesiono do pomarańczowej plakietki pod jego paleniskiem, w tym samym stylu co `PIEC C.O. · temperatura`.
- Inspiracja: animowane krawędzie ognia i niezależne warstwy ruchu. Zamiast ciężkiego SVG `feTurbulence` użyto lekkich transformacji/particles, bo aplikacja renderuje SVG własnym Canvasem, który pomija filtry.
- Bez zmian sterowania, nastaw ani firmware.

Dodano asercje układu badge'y i testy niezależnego ruchu języków ognia oraz cząstek kanału. `git diff --check` przechodzi; build/testy Gradle w tym środowisku wymagają JDK.
