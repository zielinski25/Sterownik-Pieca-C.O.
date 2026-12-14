# Weryfikacja generatora PDF — odpowiedź na punkt D

**Wniosek: `nir_tia_pcb/` jest w gicie (134 pliki, 0 untracked), a md5 `cd6d0463…`
to dokładnie plik z commita `610bff1` — czyli kopia sprzed sześciu wersji, nie inny
generator.** Poniżej komendy, wyniki i kody wyjścia (zasada 1.9). Wszystko do
powtórzenia jedną sesją, bez zaufania do mojego słowa.

## 1. Stan repozytorium (u mnie, commit `21ed53f`)

```
$ md5sum nir_tia_pcb/tools/make_driver_proposal.py
2272a03ddf41f5ba327e8525dcad6968  nir_tia_pcb/tools/make_driver_proposal.py          [exit 0]

$ git ls-files nir_tia_pcb | wc -l
134                                                                                       [exit 0]

$ git status --porcelain | wc -l
0                                                                                         [exit 0]

$ git cat-file -t 53dee8e
commit                                                                                    [exit 0]

$ git show 21ed53f:nir_tia_pcb/tools/make_driver_proposal.py | md5sum
2272a03ddf41f5ba327e8525dcad6968  -                                                    [exit 0]
```

Trzy niezależne drogi dają ten sam md5: plik na dysku, drzewo gita, `git show`.

## 2. Skąd się bierze `cd6d0463…` — Twój plik to commit `610bff1`

md5 generatora w każdym commicie tej historii:

| Commit | md5 generatora (8 znaków) | Wersja |
|---|---|---|
| bieżący (`git log -1`) | `2272a03d` | v9 — bieżąca |
| `53dee8e` | `60252898` | v8 |
| `78e3162` | `022d134d` | v7 |
| `db4efce` | `31c50a0c` | v6 FINAL |
| `cd91f34` | `6040ff00` | v6 |
| `9291102` | `63d7f36c` | v6 |
| `d4cbbb1` | `ad947e46` | v6 |
| `408a909` | `8a806500` | v5 |
| `13e83f0` | `ce620ea6` | v6 (klucz Q3+Q4) |
| **`610bff1`** | **`cd6d0463`** | **v4 — Twoja kopia** |
| `91d9fda` | `ecfc68d8` | v4 |
| `1f6c2a1` | `f852ef61` | v3 |

**`cd6d046307f43250ae5c808db06dfd03` = plik z `610bff1`.** To ten sam generator,
tylko sprzed poprawki Q3+Q4. Bundle, który dostarczał `610bff1`, to **v18**.

## 3. Zdanie, które wywołało spór — historia zmian

```
$ git log --oneline -S "Q3 szeregowo w torze odniesienia 1,2475 V" -- nir_tia_pcb/tools/make_driver_proposal.py
13e83f0 Audyt liczb: klucz Q3+Q4 (P-MOSFET na zasilaniu odniesienia), …        [exit 0]
610bff1 Sterownik: klucz wlaczajacy Q3 na GPIO19 (warianty 1 i 2), …           [exit 0]

$ git grep -n "Q3 szeregowo w torze odniesienia 1,2475 V" HEAD -- nir_tia_pcb/tools/make_driver_proposal.py
                                                                               [exit 1]
```

`-S` pokazuje commity, w których liczba wystąpień frazy się zmieniła: `610bff1` ją
**dodał**, `13e83f0` ją **usunął**. W `HEAD` jej nie ma (`exit 1`). Twoja linia 183
z tym zdaniem jest więc zgodna z plikiem sprzed `13e83f0` — i tylko z nim.

## 4. Jak to sprawdzić u siebie w 30 sekund

```
git clone /ścieżka/nir_tia_pcb_bundle_v27_21ed53f.bundle sprawdzenie
cd sprawdzenie
git checkout 21ed53f
md5sum nir_tia_pcb/tools/make_driver_proposal.py     # musi dać 2272a03ddf41f5ba327e8525dcad6968
git ls-files nir_tia_pcb | wc -l                     # 134
```

Bundle: `nir_tia_pcb_bundle_v27_21ed53f.bundle`, md5 `55c07c921c10d0b4680c3baedc9fa42d`,
51 772 331 B, „complete history" (`git bundle verify`). Jeśli po klonie md5 nadal jest
`cd6d0463…`, to znaczy, że klonował się inny bundle — wtedy diff jest bezprzedmiotowy,
bo to starsza wersja, a nie inna wersja.

## 5. Co z tego wynika dla zasady 6

Zasada 6 („dokument odtwarzalny z pliku wersjonowanego") **jest spełniona**: PDF
powstaje z `tools/make_driver_proposal.py` z commita `21ed53f` jedną komendą
(`tools/build_pdf.sh`), a generator jest w gicie od `1f6c2a1`.

Problem był inny i realny: **weryfikacja szła na bundle v18**. Dlatego w każdej
następnej wiadomości podaję parę: **commit + md5 generatora**, żeby od razu było
widać, czy mówimy o tym samym pliku.

## 6. Sumy tej wersji (po ostatnim buildzie)

| Plik | md5 | Rozmiar |
|---|---|---|
| `tools/make_driver_proposal.py` | `2272a03ddf41f5ba327e8525dcad6968` | — |
| `reports/STEROWNIK_LASERA_propozycja.pdf` | `3cc11ac2bc0c4bd6ec0053707d38f760` | 5178972 B |

## 7. Stan `origin` (uzupełnienie, 14.12)

Commity tej sesji **nie są na `origin`** — sandbox nie ma poświadczeń GitHub (`git push --dry-run`
→ `fatal: could not read Username`, exit 128). Gałąź wyrasta z `db24361`, który na `origin` jest.
Ścieżki wprowadzenia (bundle v28 albo bundle różnicowy `610bff1..7c6dc6f`):
`reports/JAK_WPROWADZIC_DO_ORIGIN.md`.
