# Narzędzia arkuszy pomiarowych

- `make_template.py` — generuje `dokumentacja/PRZYMIARKA_modul_1do1.pdf/png`.
  Po narysowaniu **sam się sprawdza**; bez zgodności nie zapisuje PDF (kod wyjścia 1).
- `sheet_check.py` — detektor kółek: metoda pierścieniowa (gdzie są kółka)
  i metoda plam (ile kółek jest czystych), plus kontrola rastra i paska skali.

Zasada, która wyszła z błędu z 486220b:
**liczba wywołań `d.ellipse()` nie jest dowodem, że na obrazie jest n kółek.**
Każdy arkusz 1:1 przechodzi kontrolę na wygenerowanym pliku, nie na deklaracji.
