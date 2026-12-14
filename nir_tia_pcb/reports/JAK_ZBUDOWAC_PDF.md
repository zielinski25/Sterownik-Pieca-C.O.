# Jak powstaje `STEROWNIK_LASERA_propozycja.pdf` — odtwarzalność

Po co ten plik: audyt v12 zgłosił, że generatora PDF „nie ma w repo" i że nie da się
zweryfikować dokumentu. **Generator jest w repo i jest jedynym źródłem tego PDF.**
Poniżej dowody i jedna komenda, która odtwarza dokument bajt w bajt (przy tym samym
Pillow, DejaVu Sans i tej samej wersji reportlab/pypdf).

## Komenda

```
cd /home/user/repo/nir_tia_pcb/tools
python3 make_driver_proposal.py
# wypisuje: zapisano: .../reports/STEROWNIK_LASERA_propozycja.pdf stron: 11
```

Skrypt `tools/build_pdf.sh` robi dokładnie to samo i dodatkowo wypisuje md5.

## Tożsamość plików

Tę wersję dokumentu identyfikuje **md5 generatora** (poniżej) — suma nie zależy od hasha
commita, więc nie starzeje się przy amendach. Commit poprzedniej wersji: `53dee8e`.

| Plik | md5 | Rozmiar |
|---|---|---|
| `nir_tia_pcb/tools/make_driver_proposal.py` (generator) | `2272a03ddf41f5ba327e8525dcad6968` | — |
| `nir_tia_pcb/reports/STEROWNIK_LASERA_propozycja.pdf` (wynik) | `3cc11ac2bc0c4bd6ec0053707d38f760` | 5178972 B |

## Dowód, że PDF pochodzi z tego generatora

Każda strona PDF jest rysowana w `make_driver_proposal.py` funkcją `k.tekst(...)`, a warstwa
tekstowa PDF jest budowana z tej samej listy `k.teksty`. Kontrola krzyżowa:

```
grep -n "Wycofuj" nir_tia_pcb/tools/make_driver_proposal.py
# 157: k.tekst(18, 45.2, "Wycofuję to rozwiązanie.", 2.0, bold=True)   <- str. 2 PDF

grep -n "szeregowo" nir_tia_pcb/tools/make_driver_proposal.py
# 151: ... "(Q3 szeregowo w torze odniesienia) nie mogła zostać i co jest zamiast niej."
```

Linia 151 **opisuje wariant wycofany**, a nie zalecany — to podtytuł strony 2, nie rekomendacja.
Zdanie „Wariant 2 (rekomendacja): Q3 szeregowo..." nie istnieje w tym pliku; linia 183 to kod
rysujący prostokąty schematu.

## Kontrola liczby stron i warstwy tekstowej

```
python3 -c "from pypdf import PdfReader; r=PdfReader('reports/STEROWNIK_LASERA_propozycja.pdf'); print(len(r.pages))"
# 11
```

## Historia

| Wersja | Commit | Stron | Uwaga |
|---|---|---|---|
| v6 FINAL | `db4efce` | 10 | η z noty, bilans R_feed |
| v7 | `78e3162` | 10 | η 0,5/0,8, Po przy udarze 1,3–2,8× |
| v8 | `53dee8e` | 11 | audyt v11: Vds 2,26 V, K1/U4, str. 11 |
| v9 (ten) | generator `04240ec…`, commit `21ed53f` | 11 | Vf 1,49 V w wariancie 1, Q4 85 mΩ, przypadek = zwarcie Q2 |

Bundle tej wersji: `nir_tia_pcb_bundle_v27_21ed53f.bundle`, md5 `55c07c921c10d0b4680c3baedc9fa42d`.
Plik `cd6d0463…`, na którym opierał się audyt v12, to generator z commita `610bff1` (bundle v18) —
szczegóły i komendy: `reports/WERYFIKACJA_GENERATORA.md`.
