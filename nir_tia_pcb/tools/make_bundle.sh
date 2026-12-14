#!/bin/sh
# Tworzy bundle + plik .verify.txt z listą prerequisite'ów (wniosek z audytu v16).
# Użycie: ./make_bundle.sh v31 arena/variant-30pin [prereq-sha ...]
set -e
VER="$1"; REF="$2"; shift 2 || true
PRE="$*"
OUTDIR=/home/user
HEAD_SHA=$(git rev-parse --short "$REF")
if [ -z "$PRE" ]; then
  PRETAG=none
else
  PRETAG=$(echo "$PRE" | tr ' ' '-')
  PRETAG="pre-$(echo "$PRETAG" | cut -c1-8)"
fi
OUT="$OUTDIR/nir_tia_pcb_bundle_${VER}_${HEAD_SHA}_${PRETAG}.bundle"
if [ -n "$PRE" ]; then
  git bundle create "$OUT" "$REF" --not $PRE
else
  git bundle create "$OUT" "$REF"
fi
{
  echo "bundle: $OUT"
  echo "ref: $REF"
  echo "head: $(git rev-parse "$REF")"
  echo "utworzono: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "rozmiar: $(stat -c%s "$OUT") B"
  echo "md5: $(md5sum "$OUT" | cut -d' ' -f1)"
  echo "--- git bundle verify ---"
  git bundle verify "$OUT" 2>&1
  echo "--- git bundle list-heads ---"
  git bundle list-heads "$OUT" 2>&1
} | tee "$OUT.verify.txt"
