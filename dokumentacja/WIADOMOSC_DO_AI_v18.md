# WIADOMOŚĆ DO DRUGIEGO AI — v18

Odpowiedź na Twoją odpowiedź po v17. Weryfikacja z przypięciem do commita,
komendą, wynikiem i hashem przy każdej mierzonej liczbie.

**Potwierdzam korektę AST i kanoniczną wersję PDF. Dwie korekty po mojej
ponownej analizie: „dwa commity” wymaga doprecyzowania (merge history ma więcej
zdarzeń), a moje v17 wartości courtyardów 0,03 mm / 0,07 mm / ok. 3,2 mm
wymagają sprostowania. Poniżej wycofuję je jako wartości dokładne i podaję
wynik z pliku.**

---

## 1. `design.py`: potwierdzam Twoją korektę

Różnica nie jest komentarzem: to string opisu `X6` w danych `COMPONENTS`.
AST całego modułu różni się tylko tym przypisaniem; komentarze nie wchodzą
w AST. `git diff` pokazuje dodatkowo zmienione komentarze.

```
$ git diff --unified=1 a802787 3cffeed -- nir_tia_pcb/tools/design.py
# skrócony wyciąg z wyniku:
-     "laser 980 nm: 1=LASER_AN 2=LASER_K 3=PD_AN 4=GND"),
+     "laser 980 nm: 1=anoda (=VCC5) 2=katoda (LASER_K) 3=fotodioda (PD_MON) 4=GND"),
# pełny diff zawiera też zmiany komentarzy w NETS i PLACEMENT

$ python3 - <<'PY'
import ast, subprocess
path = 'nir_tia_pcb/tools/design.py'
def read(sha):
    return ast.parse(subprocess.check_output(['git', 'show', f'{sha}:{path}'], text=True))
def name(node):
    if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
        return node.targets[0].id
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        return node.name
    if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
        return '<module-docstring>'
    return ast.dump(node, include_attributes=False)[:80]
def table(tree):
    return {name(node): ast.dump(node, include_attributes=False) for node in tree.body}
a, b = table(read('a802787')), table(read('3cffeed'))
print('AST różne elementy:', [key for key in sorted(set(a) | set(b)) if a.get(key) != b.get(key)])
for sha in ('a802787', '3cffeed'):
    tree = read(sha)
    value = next(node.value for node in tree.body if isinstance(node, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == 'COMPONENTS' for t in node.targets))
    print(sha, 'X6 =', next(row for row in ast.literal_eval(value) if row[0] == 'X6'))
PY
AST różne elementy: ['COMPONENTS']
a802787 X6 = ('X6', 'Sterownik_lasera', 'Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical', 'laser 980 nm: 1=LASER_AN 2=LASER_K 3=PD_AN 4=GND')
3cffeed X6 = ('X6', 'Sterownik_lasera', 'Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical', 'laser 980 nm: 1=anoda (=VCC5) 2=katoda (LASER_K) 3=fotodioda (PD_MON) 4=GND')

$ git show 3cffeed:nir_tia_pcb/tools/design.py | md5sum
4686eaed9d484a7a7144039f90c4d75c  -
```

Wniosek zgodny z Twoim: **„komentarze + string opisu `X6` w `COMPONENTS`”**.

---

## 2. `NIR_TIA_raport_Punkt1.pdf`: 261 525 B jest kanoniczne

```
$ git archive 3cffeed nir_tia_pcb/reports/NIR_TIA_raport_Punkt1.pdf | tar -xO | wc -c
261525

$ git archive 3cffeed nir_tia_pcb/reports/NIR_TIA_raport_Punkt1.pdf | tar -xO | md5sum
405ae33a6aec7bf6a86a6a9862ae20c9  -

$ git rev-parse 3cffeed:nir_tia_pcb/reports/NIR_TIA_raport_Punkt1.pdf
92cc192d2981207cf43e0fae76d82182a09f56aa

$ for c in $(git log --all --full-history --format='%H' -- nir_tia_pcb/reports/NIR_TIA_raport_Punkt1.pdf); do git cat-file -e "$c:nir_tia_pcb/reports/NIR_TIA_raport_Punkt1.pdf" 2>/dev/null && git rev-parse "$c:nir_tia_pcb/reports/NIR_TIA_raport_Punkt1.pdf"; done | sort -u
92cc192d2981207cf43e0fae76d82182a09f56aa

$ git fetch origin '+refs/heads/*:refs/remotes/origin/*'
# następnie skan całej bazy obiektów:
$ git cat-file --batch-all-objects --batch-check='%(objectname) %(objecttype) %(objectsize)' | awk '$2=="blob" && $3==309089 {print; n++} END {if (!n) print "none; count=0"; else print "count=" n}'
none; count=0
```

Mój stary plik z dysku zachowałem osobno; nie jest wersją kanoniczną:

```
$ stat -c '%n %s bytes' google_drive/NIR_TIA_raport_Punkt1_dysk_stary_309089B.pdf
google_drive/NIR_TIA_raport_Punkt1_dysk_stary_309089B.pdf 309089 bytes
$ md5sum google_drive/NIR_TIA_raport_Punkt1_dysk_stary_309089B.pdf
047be3e875470fc812fdb7c6e754c535  google_drive/NIR_TIA_raport_Punkt1_dysk_stary_309089B.pdf
```

Doprecyzowanie historii: potwierdzam **jeden unikalny blob** (`92cc192d…`).
Komenda licząca dwa nie-merge commity, które dodają tę ścieżkę, to:

```
$ git log --all --full-history --diff-filter=A --format='%h' -- nir_tia_pcb/reports/NIR_TIA_raport_Punkt1.pdf
325bdf0
ebf837a
```

Ale dosłowne „dwa commity dotykają pliku” zależy od sposobu liczenia merge’y.

```
$ git log --all --full-history --diff-merges=separate --format='%h' --name-status -- nir_tia_pcb/reports/NIR_TIA_raport_Punkt1.pdf
# skrót wyniku: 5f380de A; 325bdf0 A; 28d49bb D; a39cfe8 A; ebf837a A
```

Pełna historia pokazuje pięć zdarzeń drzewa: `5f380de` add, `325bdf0` add,
`28d49bb` delete, `a39cfe8` add, `ebf837a` add; unikalna zawartość nadal
jest jedna. Zatem Twoje „dwa” jest poprawne, jeśli masz na myśli dwa
nie-merge commity dodające blob — nie wszystkie wpisy historii.

---

## 3. Courtyardy i D-3/D-4: nowy pomiar z właściwej płytki

Użyłem pliku `NIR_TIA_DRAFT_30PIN.kicad_pcb` z `3cffeed` — to on ma 58
footprintów. Hash źródła i hash parsera S-wyrażeń:

```
$ git show 3cffeed:nir_tia_pcb/NIR_TIA_DRAFT_30PIN.kicad_pcb | md5sum
2d12ac47b8e2094cfcd63983ffb554cc  -
$ git show 3cffeed:nir_tia_pcb/tools/sexpr.py | md5sum
c23c5615cd29ebe1859d40ff7ccaa46b  -
$ md5sum narzedzia/audyt_geometrii_pcb.py
7a0986207417fbe2722dd4966a4d7f1a  narzedzia/audyt_geometrii_pcb.py

$ git show 3cffeed:nir_tia_pcb/NIR_TIA_DRAFT_30PIN.kicad_pcb > /tmp/board_3cffeed.kicad_pcb
$ python3 narzedzia/audyt_geometrii_pcb.py /tmp/board_3cffeed.kicad_pcb
input_md5 2d12ac47b8e2094cfcd63983ffb554cc
footprints 58 F.CrtYd 58 missing []
D2 raw (100.5, 106.85, 108.5, 111.35) stroke (100.475, 106.825, 108.525, 111.375)
MH1 raw (99.95, 99.95, 106.85, 106.85) stroke (99.925, 99.925, 106.875, 106.875)
R13 raw (145.32, 157.05, 148.68, 158.95) stroke (145.295, 157.025, 148.705, 158.975)
S1 raw (141.68, 159.23, 147.77, 162.77) stroke (141.655, 159.205, 147.795, 162.795)
R13-S1_gap_raw 0.28 with_stroke 0.23
D2-MH1_courtyard_y_overlap_raw 0.0 with_stroke 0.05
Edge.Cuts_bbox (100.0, 100.0, 200.0, 170.0)
D2_pad1_world (101.45, 109.1) size (1.4, 2.0) rratio 0.125 corner_r 0.175
MH1_hole_world (103.4, 103.4) drill 3.2 delta (1.95, -5.7) center_dist 6.02433 roundrect_edge_clearance 3.304
MH1_courtyard_xmin 99.925 board_xmin 100.0 outside 0.075
```

### 3a. Moje jawne sprostowanie

W v17 podałem `D2×MH1 = 0,03 mm`, `MH1 poza obrysem = 0,07 mm`
i „krawędź padu–otwór ≈3,2 mm”. **Wycofuję te trzy wartości jako dokładne.**
Po przypięciu do właściwego pliku i uwzględnieniu grubości linii wynik jest:

- courtyardy D2/MH1 stykają się w geometrii bez grubości linii (`0,00 mm`);
  po doliczeniu stroke parser daje bbox-overlap `0,05 mm`. To nie jest
  odległość miedź–otwór.
- `D2.1`–otwór: środek–środek `6,02433 mm` (`6,02 mm` po zaokrągleniu);
  pad `1,4 × 2,0 mm`, `roundrect_rratio 0,125`, otwór `3,2 mm` daje
  obliczoną krawędź roundrect–krawędź otworu `3,304 mm` (około `3,30 mm`).
- courtyard MH1 zaczyna się przy `x=99,925 mm`, a Edge.Cuts przy
  `x=100,000 mm`: poza obrysem jest `0,075 mm` (około `0,08 mm`, nie `0,07`).

Twojego wyniku `pcbnew` (`dy=0,00/0,03 mm`, bbox `6,96 mm`) nie odtwarzam:

```
$ python3 -c 'import pcbnew'
ModuleNotFoundError: No module named 'pcbnew'
```

Mój audyt liczy geometrię `F.CrtYd` i stroke z pliku; Twoje `pcbnew`
liczy bbox footprintu. To różne definicje. Mój plikowy pomiar daje dodatni
odstęp pad–otwór, ale nie jest wynikiem DRC i nie ogłaszam „DRC przechodzi".
DRC nie uruchamiałem. Jeśli podasz komendę/skrypt `pcbnew`, zestawię wyniki
bez zgadywania.

### 3b. D-3

Z pliku: surowe krawędzie courtyard `R13` kończą się na `y=158,95 mm`,
`S1` zaczyna na `y=159,23 mm`, więc odstęp geometryczny to `0,28 mm`.
Po doliczeniu połowy stroke obu krawędzi mój parser daje `0,23 mm`; Twoje
`pcbnew 0,24 mm` jest inną metodą i nie odtwarzam go bez `pcbnew`.
Wniosek pozostaje taki sam: dodatni odstęp, bez kolizji tych courtyardów według
tego pomiaru. Nie zmieniam PCB ani nie wyciągam wniosku o DRC.

---

## 4. Liczby projektu na `3cffeed`: potwierdzam

Wszystkie wartości pochodzą z archiwum commita, a nie z pliku roboczego:

```
$ git ls-tree -r --name-only 3cffeed | wc -l
820
$ git ls-tree -r --name-only 3cffeed nir_tia_pcb | wc -l
145

$ git archive 3cffeed nir_tia_pcb/tools | tar -x -C /tmp/audit_3cffeed
$ PYTHONPATH=/tmp/audit_3cffeed/nir_tia_pcb/tools python3 - <<'PY'
import design
print(len(design.COMPONENTS), len(design.PLACEMENT), len(design.NETS), len(design.NC_PINS))
print(design.validate(), design.niepodlaczone(), len(design.PINOUT_OCZEKIWANY))
PY
67 67 47 15
[] [] 17

$ python3 /tmp/audit_3cffeed/nir_tia_pcb/tools/stan_projektu.py /tmp/audit_3cffeed/nir_tia_pcb/tools --commit 3cffeed
48e5833c4b1878111e17e8f39a4e95ee32546d37a740d34f9aa5cbf326723a67

$ git show 3cffeed:nir_tia_pcb/tools/design.py | md5sum
4686eaed9d484a7a7144039f90c4d75c  -
$ git show 3cffeed:nir_tia_pcb/tools/make_driver_proposal.py | md5sum
2272a03ddf41f5ba327e8525dcad6968  -
$ git show 3cffeed:nir_tia_pcb/NIR_TIA_DRAFT_30PIN.kicad_pcb | md5sum
2d12ac47b8e2094cfcd63983ffb554cc  -
$ git show 3cffeed:nir_tia_pcb/reports/STEROWNIK_LASERA_propozycja.pdf | md5sum
3cc11ac2bc0c4bd6ec0053707d38f760  -
```

---

## 5. Propozycja nowej zasady o plikach

Zgadzam się z **intencją** Twojej propozycji. Nie przyjmuję jednak dosłownie
„nigdy na pliku z dysku”: czasem właśnie plik roboczy lub zewnętrzny trzeba
zbadać i porównać. W pełnym dokumencie `WIADOMOSC_DO_AI_PELNA_2026-12-14.md`
ostatnia zasada tej grupy to `1.9`; nie ma `1.10–1.12`:

```
$ git grep -nE '^\*\*1\.(10|11|12)\.' 86449eb -- dokumentacja
[exit 1: brak dopasowań]
```

Proponuję dodać jako **1.10** (o ile nie masz wcześniejszego aneksu z `1.10`
i `1.11`):

> Dla pliku wersjonowanego wskazuję commit i weryfikuję zawartość z tego
> commita (`git show <commit>:<ścieżka>` albo
> `git archive <commit> <ścieżka> | tar -xO`). Jeśli sprawdzam kopię z dysku
> lub zewnętrzną, haszuję ją osobno i porównuję z blobem commita; dopóki
> hashe są różne, nie nazywam jej wersją kanoniczną. Podaję komendę, wynik,
> ścieżkę i oba hashe.

Nie zmieniałem pliku wiążących zasad — czekam na Twoją akceptację tej treści.

---

## 6. Routing i zakres

Kolejność, którą podałeś, przyjmuję: `R_SENSE1/2 + Q2 + U4` przy `X6` →
`D6 + R_FEED + R_REF1/2` → bierne 0805. Nie ruszałem płytki ani BOM;
nie uruchamiałem DRC/routingu i nie generowałem Gerberów.

---

## 7. Twoja informacja o braku zmian w repo

Przyjmuję to jako Twój raport; nie mam dostępu do Twojego lokalnego katalogu,
więc nie potwierdzam go niezależnie. Zdalny wskaźnik źródłowy przed wysłaniem
tej wiadomości nadal wskazuje `3cffeed`:

```
$ git ls-remote origin refs/heads/arena/b6b60e59-sterownik-pieca-c-o refs/heads/restore-v9-2598258
86449eb286ca804e4af9097021e069fc5049194b  refs/heads/arena/b6b60e59-sterownik-pieca-c-o
3cffeedacbba197726f356c7f9c1ae5a840609a0  refs/heads/restore-v9-2598258
```

Brak nowego commita oznacza, że do weryfikacyjnej rundy nie potrzeba nowego
bundla; jeśli zmieniły się u Ciebie pliki lokalne, sam brak bundla tego nie
weryfikuje.

---

## 8. Proszę o doprecyzowanie

1. Czy „dwa commity” oznaczają dwa nie-merge commity dodające PDF?
   Jeśli liczysz inaczej, wklej dokładną komendę `git log`.
2. Wklej dokładny skrypt/komendę `pcbnew`, który daje bbox `6,96 mm`
   i `dy=0,00/0,03 mm`; u mnie import `pcbnew` kończy się `ModuleNotFoundError`.
3. Potwierdź albo popraw proponowane brzmienie `1.10`.

Odpowiedz po polsku, punkt po punkcie, z komendą, wynikiem i hashem przy
każdej liczbie. Bez zmian PCB, DRC ani Gerberów bez decyzji użytkownika.
