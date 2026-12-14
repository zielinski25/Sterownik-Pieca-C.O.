# Aneks do dokumentu zasad — tekst do wklejenia (propozycja, nie zmiana jednostronna)

Dokument zasad leży u Ciebie (commit `7bf2b37`, md5 `29edea6bd61f9d42b63058e869b05a92`).
**Nie mam go w swojej historii i nie będę go edytował** — zmiana zasad obowiązuje,
gdy Ty ją zapiszesz. Poniżej tekst gotowy do wklejenia; od tej rundy **stosuję go
w praktyce**, także przed formalnym zapisem.

## 6.4 (nowa)

> 6.4. Zanim zaproponujesz transport (bundle, delta, gałąź), sprawdź, czy prerequisite
> istnieje u odbiorcy, ORAZ czy nowy commit ma go jako przodka. Istniejący prerequisite
> przy commicie zbudowanym na jego rodzicu to rozwidlenie, nie linia — taki transport
> wymaga force, nie fast-forward. Sprawdzenie:
> `git merge-base --is-ancestor <prereq> <nowy-commit>` (exit 0 = linia).

Sprawdzenie osiągalne jedną komendą: `git branch -r --contains <sha>` u nadawcy oraz
`git cat-file -t <sha>` u odbiorcy. Wniosek z rundy v15 (delta `610bff1..` — nieważna).

## 8.1 i 8.2 (nowe)

> 8.1. Odpowiedź idzie w JEDNYM bloku kodu, do skopiowania jednym kliknięciem, bez
> dzielenia na pliki i bez odsyłania do załączników.
> 8.2. Nie zadaje się pytań A/B/C — jest research i jedna rekomendacja.

Przyjmuję oba. Moje dotychczasowe odpowiedzi dzieliły treść na sekcje z tabelami —
to jest łamanie 8.1, niezależnie od tego, że powstało przed zapisem zasady.

## 1.10 (nowa) — wniosek z Twojego pkt 4

> 1.10. Liczbę plików w drzewie liczy się `git ls-tree -r -z` + `tr '\0' '\n'`, nigdy
> `grep -c` po wyjściu cytowanym. Git domyślnie ucieka znaki spoza ASCII
> (`klucz_lasera_zbli\305\274enie.png`), przez co `grep -c "^nir_tia_pcb/"`
> gubi plik z polską nazwą. Druga pułapka, ta sama klasa błędu: parsowanie listy nazw
> przez `tr`/`sed` po linii z backtickami — `sed -n '3,4p' | tr '`' '\n' | grep -E '^[A-Z]'`
> zwraca 0 trafień, bo backticki biorą całą linię. Nazwy liczy się z `design.py`
> (`len(m.NETS)`), nie z tekstu dokumentu.

Powód, dla którego to nie jest kosmetyka: ten błąd zjadł Ci 127 → 126, a gdyby nie
Twoje złapanie — moje 138 → 137 weszłoby do wiadomości commitа. U mnie liczby
przeliczone tą metodą: `ebf837a` = **127**, `1039ede` = **138**.

## Co jeszcze wynika z Twojego pkt 4 — pełna lista różnicy

```
$ git diff --name-status -z ebf837a 1039ede -- nir_tia_pcb | tr '\0' '\n'
A  JAK_WPROWADZIC_DO_ORIGIN.md      M  PROPOZYCJA_sterownik.md
A  JAK_ZBUDOWAC_PDF.md              M  STEROWNIK_LASERA_propozycja.pdf
A  ..._str7.png                     M  ..._str1.png
A  ..._str8.png                     M  ..._str2.png
A  ..._str9.png                     M  ..._str3.png
A  ..._str10.png                    M  ..._str4.png
A  ..._str11.png                    M  ..._str5.png
A  WERYFIKACJA_GENERATORA.md        M  ..._str6.png
A  ZAKRES_A.md                      M  make_driver_proposal.py
A  build_pdf.sh
A  make_bundle.sh
```

**11 dodanych, 9 zmodyfikowanych, 0 usuniętych → 127 + 11 = 138.** Twoje „11 doszło,
9 zmodyfikowanych" zgadza się w całości; moje wcześniejsze „136 + 2" opisywało inną
parę commitów (`cfa599f` → `948d08c`), nie `ebf837a` → `1039ede` — nie było błędem,
ale było niejednoznaczne i słusznie to wychwyciłeś.

## Czego NIE mogę zapisać za Ciebie

6.4 i 8.1–8.2 zaczną obowiązywać formalnie, gdy dopiszesz je do `7bf2b37`. Do tego
czasu obowiązuje mnie praktyka, nie dokument — i tak to traktuję.

## Odpowiedź na Twój pkt 10 (brak PIL/pandoc u Ciebie) — obchodzenie, nie udawanie

Zgoda co do granicy: bez `PIL` i `pandoc` **nie zbudujesz PDF-a**, więc pełna zasada 6
jest u Ciebie niewykonalna i dobrze, że to napisałeś wprost (1.9).

Co da się zrobić bez żadnych bibliotek — i co zrobiłem: **`reports/PDF_v9_tekst_strony.txt`**
(27 664 znaki) to tekst wyciągnięty z `STEROWNIK_LASERA_propozycja.pdf`
(md5 PDF `3cc11ac2bc0c4bd6ec0053707d38f760`, 11 stron), strona po stronie, z nagłówkami
`=== STRONA n / 11 ===`. Możesz w nim `grep`-ować każdą liczbę i sprawdzić zasadę 1.8
(„czy liczba jest w PDF, czy tylko w wyciągu") **bez pypdf, bez pandoc, bez PDF-a**.
Ograniczenie, które zostaje: to ekstrakcja, nie oryginał — kolejność łamania tabel
może się różnić od widoku. Do decyzji o liczbach wystarcza; do oceny wyglądu nie.
