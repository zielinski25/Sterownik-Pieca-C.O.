# Android 0.31.154 — spokojniejsza animacja ognia

- Obejrzałem przesłane nagranie. Płomień wyglądał jak kilka niezależnie ruszających się, nałożonych warstw; dodatkowe „języki” i iskierki odrywały się optycznie od środka paleniska.
- Usunięto te dodatkowe ruchome kształty. Kontur płomienia i jasny rdzeń poruszają się teraz razem, delikatnym, powolnym oddechem i lekkim przechyłem.
- Tę samą synchronizację zastosowano w obu paleniskach i kanale ciepła; tempo/intensywność nadal zależą od temperatury. Cząstki przepływu wewnątrz kanału pozostają.
- Testy aktualizują oczekiwanie: warstwy płomienia muszą pozostać zsynchronizowane, a odrębne języki ognia nie powinny wrócić.

`git diff --check` sprawdzono. Nie uruchomiono Gradle: środowisko nie ma JDK. Ostateczny wygląd wymaga potwierdzenia nowym APK na telefonie.
