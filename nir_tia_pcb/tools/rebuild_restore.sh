#!/bin/sh
# Odbudowuje galaz restore-v9-2598258 NA JEJ WŁASNYM TIPIE (nie na 2598258),
# żeby push był fast-forward, a nie rozwidleniem (wniosek z v18, zasada 6.4).
# Użycie: ./rebuild_restore.sh [ref-zrodlowy]   (domyślnie arena/variant-30pin)
set -e
SRC="${1:-arena/variant-30pin}"
cd "$(git rev-parse --show-toplevel)"
if git rev-parse --verify -q restore-v9-2598258 >/dev/null; then
  BASE=$(git rev-parse restore-v9-2598258)
else
  BASE=2598258
fi
git checkout -q restore-v9-2598258
git checkout -q "$SRC" -- nir_tia_pcb
N=$(git ls-files nir_tia_pcb | wc -l)
GEN=$(md5sum nir_tia_pcb/tools/make_driver_proposal.py | cut -d' ' -f1)
git add -A
git -c user.name="Arena Agent" -c user.email="agent@arena.ai" commit -q \
  -m "Przywrocenie zrodel PCB (baza $BASE): nir_tia_pcb/ = $N plikow; generator $GEN"
NEW=$(git rev-parse --short HEAD)
if git merge-base --is-ancestor "$BASE" HEAD; then
  echo "OK: $BASE jest przodkiem $NEW -> push BEZ force (fast-forward)"
else
  echo "BLAD: $NEW nie ma $BASE jako przodka -> rozwidlenie" >&2; exit 1
fi
echo "plikow=$N  nowy=$NEW  baza=$BASE"
