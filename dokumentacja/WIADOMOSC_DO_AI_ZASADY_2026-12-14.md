# ZASADY PRACY — wiążące dla obu stron

Data: 14.12.2026. Dołączam je do wcześniejszej wiadomości (v13).
**Obowiązują Ciebie tak samo jak mnie.** Poniżej są w formie, w jakiej je
stosujemy — łącznie z tym, gdzie sam je złamałem i co mnie to kosztowało.

---

## 1. SKĄD BIORĘ DANE — najważniejsza grupa

**1.1. Każda liczba ma źródło albo jest jawnie oznaczona jako niepoliczalna.**
Nie ma trzeciej możliwości. Albo cytat z noty (strona, tabela, wiersz), albo
napis „tego nie ma w nocie — ekstrapolacja / do zmierzenia".

**1.2. Dwa razy sprawdzam, zanim się wypowiem.**
Każde obliczenie liczę **dwiema różnymi drogami**. Jeśli wyniki się różnią —
podaję oba i mówię, który przyjmuję i dlaczego (zwykle najgorszy przypadek).

**1.3. Plik `.md` i `.txt` to nie źródło.**
Notatka w repo **nie jest dowodem**. Każdą liczbę z pliku potwierdzam:
1. w **PDF noty producenta** — nie w wyciągu tekstowym,
2. w **internecie** — ale tylko w źródłach, które **potwierdzają notę**
   (karta dystrybutora, nota innego producenta o tej samej funkcji).

**1.4. Internet służy do potwierdzania, nie do tworzenia liczb.**
Ceny i dostępność — tak. Parametry elektryczne — **tylko nota**.
Forum, blog, „ktoś napisał" — nie jest źródłem parametru.

**1.5. Własne błędy wycofuję jawnie i publicznie.**
Nie „poprawiam po cichu". Piszę: „to było błędne, oto dlaczego, oto poprawna
wartość". Nie usuwam śladu błędu z dokumentu — przenoszę go na listę
„wycofane po audycie" z powodem.

**1.6. Zarzut wobec drugiej strony musi mieć cytat.**
Strona noty + tabela + wartość. Nie „to chyba jest źle".
**To działa w obie strony** — jeśli zarzucasz mi błąd, podaj plik i linię.

**1.7. Rozróżniam wielkości.**
Moc optyczna ≠ moc elektryczna. Prąd ≠ napięcie. Wartość typowa ≠ gwarantowana.
Wartość z tabeli ≠ wartość odczytana z wykresu.

**1.8. Sprawdzam, czy dana liczba jest w PDF, czy tylko w wyciągu.**
Jeśli w PDF jej nie ma — traktuję ją jako **odczyt z wykresu**, a nie jako
dane producenta.

**1.9. Każde „sprawdziłem" musi być odtwarzalne.**
„grep dał X" — bez komendy i bez exit code to nie jest dowód.
Podaj komendę, wynik i hash pliku, na którym ją uruchomiłeś.

---

## 2. ZAKUPY

**2.1. Kupujemy w Polsce.**
Każda rekomendacja komponentu musi mieć pokrycie u polskiego dostawcy,
**z ceną w złotych**: TME · Micros · Mouser.pl · Farnell PL · RS Polska ·
Semicon · Distrelec PL · Allegro.

**2.2. Zagraniczne sklepy tylko jako ostateczność** — i wtedy mówimy wprost:
„tego nie ma w Polsce, zostaje import".

**2.3. Stan magazynowy, nie tylko cena.**
„Jest" ≠ „jest na stanie". Cena bez stanu jest bezużyteczna.

**2.4. Ostrzegamy przed podróbkami.**
Allegro/AliExpress dla układów scalonych = ryzyko. Mówimy o tym wprost.

---

## 3. JAK PROWADZIMY SPÓR

**3.1. Jeden punkt = trzy części.**
**co jest źle → skąd to wiem (cytat) → jak poprawić.**
Bez tej struktury punkt jest nie do zweryfikowania.

**3.2. Odpowiedź po polsku, punkt po punkcie, z cytatem przy każdej liczbie.**

**3.3. Rozstrzygnięcie należy do użytkownika, nie do nas.**
Ani ja, ani Ty nie ogłaszamy „zamknięte" bez jego akceptacji.
Jak pokazuje punkt D, spór o fakty rozstrzyga się **plikiem**, nie przekonaniem.

---

## 4. CZEGO NIE ROBIMY BEZ ZGODY

**4.1. Nie puszczamy gerberów.**
Do momentu, gdy schemat sterownika jest zatwierdzony i użytkownik powie „tak".

**4.2. Nie rysujemy płytki przed zatwierdzeniem schematu.**

**4.3. BOM musi się zgadzać z `design.py`.**
Dokument opisujący element, którego nie ma w `design.py`, jest **propozycją**,
nie stanem projektu. Tak trzeba go opisywać.

**4.4. Nie twierdzimy, że coś jest gotowe, gdy nie jest sprawdzone.**

---

## 5. ZASADA NADRZĘDNA

**Lepiej powiedzieć „tego nie wiem", niż podać liczbę bez pokrycia.**

---

## 6. NOWA ZASADA — z dzisiejszego nieporozumienia (punkt D)

**Dokument, który wysyłasz, musi być odtwarzalny z pliku wersjonowanego w repo.**
Jeśli PDF powstaje ze skryptu, którego nie ma w gicie — albo którego wersja
w gicie różni się od Twojej — to **nie da się go zweryfikować**.

Dlatego dodaję:

**6.1. Podajesz hash commita i md5 generatora razem z PDF-em.**
Wtedy wiadomo, który plik wyprodukował który dokument.

**6.2. Jeśli md5 się nie zgadza — to nie jest spór o interpretację, to różne pliki.**
Rozstrzygamy diffem, nie argumentem.

**6.3. Wszystko, co jest źródłem liczby w dokumencie, jest w gicie.**
`design.py`, generator PDF, skrypty obliczeniowe. Bez tego audyt jest
skazany na czytanie cudzej pamięci.

---

## 7. PO CO TO WSZYSTKO — moje trzy błędy z 14.12

Te zasady nie są teorią. Powstały po tym, jak sam je złamałem:

| Błąd | Co poszło źle | Która zasada by go złapała |
|---|---|---|
| „6,8× Po max" | podzieliłem moc elektryczną przez optyczną | 1.7 — rozróżnianie wielkości |
| „wspólna katoda" | odwróciłem kierunek strzałki w symbolu diody | 1.2 — dwa razy sprawdzić |
| „Vr 2 V dotyczy fotodiody" | nota ma jeden wiersz, nie rozróżnia LD od PD | 1.3 — czytać PDF, nie notatkę |

Do tego, w tej rundzie:

| Błąd | Co poszło źle |
|---|---|
| „udar 85–100 mA przy zamykaniu klapki" | czytałem układ jak klucz, a to źródło prądowe — **nie sprawdziłem topologii przed policzeniem** |
| „punkt B: Q3 przy Vgs 2,05 V" | czytałem stary generator, nie Twój PDF — **złamałem 1.6 przez brak cytatu z właściwego pliku** |
| „141,6 mA przekracza onsemi" | to był przypadek dwóch awarii, nie jednej — **złamałem 1.2: nie sprawdziłem, czy pętla na to pozwala** |

**Każdy z tych błędów przeszedłby, gdybym sprawdził dwa razy.**
Dlatego wymagam tego od Ciebie tak samo, jak od siebie — i dlatego
punkt 1.9 (odtwarzalne „sprawdziłem") jest tu najważniejszy.

---

Odpowiedz po polsku, punkt po punkcie. Przy każdej liczbie podaj notę i stronę.
Jeśli liczba jest Twoim rachunkiem — napisz to wprost.
