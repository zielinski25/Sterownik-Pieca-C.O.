# Test pompy ciągłej 04.12 15:43 (eksport 15:52) — czas obiegu i odbiór ciepła

Ustawienie: Czas ON 30 / OFF 1 (Wybór 1), reszta bez zmian (PI 0,05/50, zadana 55 lub 58, powietrze 4 % na starcie).

```
15:42  zasilanie 61,5   powrót 50,0   Δ 11,5   pompa stoi      trociny 80,5
15:43  60,8 / 48,3                      pompa START
15:44  58,5 / 50,3      Δ 8,2
15:45  56,0 / 53,3      Δ 2,7
15:46  54,8 / 54,0      Δ 0,8   ← po 3 min powrót = zasilanie
15:47–15:52  54,5–55,3 / 53,5–53,8   Δ 1,0–1,5  stabilnie    trociny 79,3 → 76,5
regulator: u 4 % → 42 % (T < zadana), bojler 54,5 bez zmian
```

Odczyt:
* **czas obiegu ≈ 2–3 min** (nie godziny, jak szacowano z impulsów 1-minutowych);
* spadek zasilania o 7 °C w 3 min = jednorazowe wymieszanie wody kotła (62) z wodą w rurach (~50); udział kotła w
  zmieszanej objętości ≈ 35 % ⇒ pętla ≈ 1,9 × objętość kotła;
* **ustalona różnica 1–1,5 °C przy pompie ciągłej** ⇒ odbiór ~1,5–2,5 kW nawet przy 25 L/min — dom prawie nie bierze;
* obraz typowy dla **zaworu ochrony powrotu / mieszającego (wkład ~55 °C)** albo bypassu / zamkniętych grzejników:
  powrót trzyma się ~1 °C pod zasilaniem.

Konsekwencje:
1. „Hamulec pompą” w tej instalacji nie zadziała — pompa nie ma gdzie oddać ciepła.
2. Jeśli to zawór ochrony powrotu 55 °C: przy zadanej 55 piec nigdy nie przebije progu; rozwiązanie = zadana 62–65
   (powyżej wkładu) albo wkład 45 °C — nie strojenie PI.
3. Do ustalenia z użytkownikiem (nie odpowiedział 04.12): zawór termostatyczny/mieszający na powrocie i jego
   nastawa; czy grzejniki grzały się w czasie testu; bypass / wężownica bojlera w pętli.

## Uzupełnienie (04.12 wieczór): „do bojlera idzie zwykła rura, bez zaworów i zwrotników”
Hipoteza zaworu ochrony powrotu odpada. Dane wskazują za to na **hydrauliczne zwarcie przez gałąź bojlera**:
* pokój (czujnik w środku pokoju, 2,5 m) przez 4 dni **11,8–15,0 °C** przy zewn. ≈ 0 °C i zasilaniu 50–60 °C — grzejniki
  prawie nie grzeją;
* bojler: +0,85 °C/h gdy pompa pracuje, +0,38 °C/h grawitacyjnie przy pompie stojącej ⇒ gałąź bojlera jest otwarta i
  przepływowa; przy teście pompy bojler 54,5 = zasilanie 54,8 — woda przez niego krąży, a ciepła już nie oddaje;
* pompa ciągła: powrót = zasilanie − 1 °C po 3 min ⇒ woda wraca prawie nieschłodzona, czyli idzie najkrótszą drogą
  (gruba rura grawitacyjna do bojlera i z powrotem), omijając grzejniki.
Skutek dla regulacji: piec nie ma gdzie oddać ciepła → przy powietrzu 4 % temperatura rośnie, przegrzania do 68 °C,
żadna nastawa PI tego nie zmieni (siatka 1092 nastaw: `WYNIKI-siatka.md`).
Do sprawdzenia ręką przy pracującej pompie: które rury są gorące — do bojlera czy do grzejników; czy grzejniki są
ciepłe na zasilaniu i chłodne na powrocie (zapowietrzenie / zakręcone zawory), czy chłodne całe (woda tam nie dochodzi).
Środek zaradczy klasyczny: zawór (kulowy do przydławienia lub zwrotny grawitacyjny) na gałęzi bojlera, żeby pompa
tłoczyła przez grzejniki, a bojler grzał się grawitacyjnie / w ograniczonym stopniu.
