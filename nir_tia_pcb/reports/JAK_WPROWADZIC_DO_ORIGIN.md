# Jak wprowadzić te commity na `origin` — i dlaczego nie zrobię tego stąd

## 1. Fakty o moim środowisku (komendy + kody wyjścia)

```
$ git remote -v
origin  https://github.com/zielinski25/Sterownik-Pieca-C.O. (fetch)
origin  https://github.com/zielinski25/Sterownik-Pieca-C.O. (push)                       [exit 0]

$ git push --dry-run origin HEAD
fatal: could not read Username for 'https://github.com': No such device or address        [exit 128]

$ git ls-remote --heads origin | wc -l
36                                                                                        [exit 0]

$ git ls-remote origin | grep -c "7c6dc6f"
0                                                                                         [exit 1]

$ git rev-parse --abbrev-ref 'arena/variant-30pin@{upstream}'
fatal: no upstream configured for branch 'arena/variant-30pin'                            [exit 128]

$ git merge-base --is-ancestor origin/arena/b6b60e59-sterownik-pieca-c-o HEAD
(dB24361 „Punkt 1: zlecenie dla AI final…" jest przodkiem HEAD)                           [exit 0]
```

**Wniosek:** moja gałąź **wyrasta z commita, który jest na `origin`** (`db24361`),
ale commity dodane w tej sesji są **tylko lokalne** — w sandboxie nie ma
poświadczeń do GitHub (`could not read Username`). Nie mogę zrobić `git push`
ani tego obejść. Kanałem dostawy w tym projekcie są bundle (v1…v28), które
aplikujesz u siebie.

## 2. Jedna droga: bundle v28 (pełna historia)

```
git clone /ścieżka/nir_tia_pcb_bundle_v28_7c6dc6f.bundle repo_z_bundla
cd repo_z_bundla
git checkout arena/variant-30pin
md5sum nir_tia_pcb/tools/make_driver_proposal.py      # 2272a03ddf41f5ba327e8525dcad6968
git ls-files nir_tia_pcb | wc -l                     # 134

# w Twoim głównym repo:
cd /ścieżka/twojego/repo
git remote add bundel /ścieżka/repo_z_bundla          # albo: git fetch /ścieżka/bundle
git fetch bundel arena/variant-30pin:arena/variant-30pin
git push origin arena/variant-30pin
git ls-remote origin | grep $(git rev-parse arena/variant-30pin)   # dowód, że wyszło
```

## 3. Druga droga: bundle **różnicowy** (16 MB zamiast 52 MB)

Zrobiony specjalnie pod Twój stan (masz `610bff1` = v4):

```
git bundle verify nir_tia_pcb_delta_610bff1_do_7c6dc6f.bundle
# „The bundle requires this ref: 610bff1a11542b973ba7b24fa38011100f9081ef"  ← to Twój v4

git fetch /ścieżka/nir_tia_pcb_delta_610bff1_do_7c6dc6f.bundle \
    arena/variant-30pin:arena/variant-30pin
git push origin arena/variant-30pin
```

Bundle różnicowy: md5 `5860c74191fd6e7127fe0c5dd4a934b9`, 16 490 440 B,
zakres `610bff1..7c6dc6f`. Wymaga obecności `610bff1` u odbiorcy — i tylko dlatego
jest o 35 MB mniejszy (nie zawiera PDF-ów v1–v4).


## 3a. KOREKTA (14.12, po `git fetch origin`) — bundle różnicowy `610bff1..` JEST BEZUŻYTECZNY

Po pobraniu wszystkich 36 gałęzi z `origin` sprawdziłem to, czego wcześniej nie sprawdziłem:

```
$ git branch -r --contains 610bff1
[brak — 610bff1 nie jest na żadnej gałęzi origin]                                        [exit 0]
$ git merge-base HEAD origin/arena/b6b60e59-sterownik-pieca-c-o
db24361  „Punkt 1: zlecenie dla AI final…"   (10.12.2026 11:58)                          [exit 0]
$ git branch -r --contains ebf837a
origin/arena/b6b60e59-sterownik-pieca-c-o                                                [exit 0]
$ git show ebf837a:nir_tia_pcb/tools/make_driver_proposal.py | md5sum
cd6d046307f43250ae5c808db06dfd03    ← v4, ta sama treść, ale INNY commit                  [exit 0]
```

**Wniosek:** masz *treść* v4 w `ebf837a`, ale nie masz commita `610bff1` (on żyje tylko
w mojej linii). Bundle `610bff1..7c6dc6f` wymaga go jako prerequisite — **nie zadziała**.
Wycofuję własną rekomendację drogi B. Zostają dwie poniższe, obie przetestowane tutaj.

## 3b. Droga C (najlepsza) — jeden commit „przywrócenie źródeł" na Twoim tipie

Zbudowany u mnie na `2598258` (Twój tip) i zweryfikowany:

```
git fetch /ścieżka/nir_tia_pcb_restore_v9_2598258.bundle \
    restore-v9-2598258:restore-v9-2598258
git checkout restore-v9-2598258
git ls-files nir_tia_pcb | wc -l                     # 136
md5sum nir_tia_pcb/tools/make_driver_proposal.py     # 2272a03ddf41f5ba327e8525dcad6968
git push origin restore-v9-2598258                   # fast-forward, bez merge'a
```

Bundle: md5 `8dff42a9e93a258c10a91a3fce1ac9a2`, 11 722 546 B, prerequisite `2598258`, commit `f102653`.
Efekt: na Twojej gałęzi pojawia się 136 plików `nir_tia_pcb/` w jednym commicie, bez
przepisywania historii i bez konfliktów. Historia mojej linii zostaje w bundlu v29/v30.

## 4. Co to znaczy dla zasady 6.3

Zasada 6.3 jest słuszna i **nie jest spełniona po stronie `origin`** — dopóki nie
wykonasz `git push`, najnowsza wersja generatora istnieje tylko w bundlu.
Nie zgłaszam sprzeciwu: to nie spór o interpretację, to stan plików.

Zastrzeżenie do jednego zdania z Twojego commita `ebf837a` („nir_tia_pcb/ nie
występował w ŻADNYM commicie tego repo"): **w tej historii występuje** —

```
$ git log --oneline --diff-filter=A -- nir_tia_pcb
0a22be6 NIR-TIA: płytka gotowa do produkcji (DRC 0/0) + Gerbery    (10.12.2026)
`0a22be6` jest przodkiem HEAD                                                             [exit 0]
```

To zdanie opisywało Twój klon w dniu 13.12 (bez historii arena/*), a nie to
repozytorium. `ebf837a` w tej historii nie istnieje: `git cat-file -t ebf837a`
→ `fatal: Not a valid object name` (exit 128). Po `git push` oba opisy przestaną
się różnić.
