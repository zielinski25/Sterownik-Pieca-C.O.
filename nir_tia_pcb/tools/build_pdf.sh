#!/bin/sh
# Buduje PDF propozycji i wypisuje sumy kontrolne (patrz reports/JAK_ZBUDOWAC_PDF.md).
set -e
cd "$(dirname "$0")"
python3 make_driver_proposal.py
cd ..
md5sum tools/make_driver_proposal.py reports/STEROWNIK_LASERA_propozycja.pdf
python3 -c "from pypdf import PdfReader; r=PdfReader('reports/STEROWNIK_LASERA_propozycja.pdf'); print('stron:', len(r.pages))"
