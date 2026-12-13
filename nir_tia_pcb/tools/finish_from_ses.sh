#!/bin/bash
# Skrócony przebieg: budowa płytki -> import gotowego board.ses -> finalizacja -> DRC
set -e
. /home/user/kicad_env.sh
export PCBWORK=${PCBWORK:-/tmp/pcbwork}
export KICAD_FOOTPRINT_LIB=${KICAD_FOOTPRINT_LIB:-/home/user/kicadroot/usr/share/kicad/footprints}
cd "$(dirname "$0")"
rm -f "$PCBWORK/NIR_TIA_DRAFT.kicad_pcb"
python3 build_board.py 2>&1 | tail -1
python3 - <<'EOF' 2>&1 | grep -viE "leak|assert"
import pcbnew, os
W=os.environ["PCBWORK"]
b=pcbnew.LoadBoard(W+"/NIR_TIA_DRAFT.kicad_pcb")
pcbnew.ImportSpecctraSES(b, W+"/board.ses")
pcbnew.SaveBoard(W+"/NIR_TIA_DRAFT.kicad_pcb", b)
print("SES zaimportowany")
EOF
STAGE=1 ZONE=0 python3 finalize.py 2>&1 | grep -viE "Debug:|leak|assert"
STAGE=2 STITCH=0 ZONE=1 python3 finalize.py 2>&1 | grep -viE "Debug:|leak|assert"
cd "$PCBWORK" && kicad-cli pcb drc --severity-all --exit-code-violations -o /tmp/drc_ship.txt NIR_TIA_DRAFT.kicad_pcb; echo "EXIT=$?"
grep -E "^\*\* Found" /tmp/drc_ship.txt
