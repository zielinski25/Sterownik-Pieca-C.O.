#!/bin/bash
# Pełny przebieg: płytka -> router własny -> freerouting -> finalizacja (2 etapy) -> DRC
# KiCad 9 unieważnia wskaźniki SWIG po b.Remove(), dlatego finalizacja jest dwuetapowa.
set -e
. /home/user/kicad_env.sh
export MALLOC_ARENA_MAX=1 MALLOC_TRIM_THRESHOLD_=131072
export PCBWORK=${PCBWORK:-/tmp/pcbwork}
export KICAD_FOOTPRINT_LIB=${KICAD_FOOTPRINT_LIB:-/home/user/kicadroot/usr/share/kicad/footprints}
FR=${FR:-/tmp/fr/freerouting-2.6.0-linux-x64/bin/freerouting}
cd "$(dirname "$0")"
mkdir -p "$PCBWORK"
rm -f "$PCBWORK/NIR_TIA_DRAFT.kicad_pcb"
echo "[1/6] budowa płytki"
python3 build_board.py 2>&1 | tail -2
echo "[2/6] router własny (analogia + interlock)"
ORDER_VARIANT=${ORDER_VARIANT:-3} python3 route_pcb.py 2>&1 | grep -E "RAZEM|zapisano" || true
echo "[3/6] freerouting"
python3 - <<'EOF' 2>&1 | grep -viE "leak|assert"
import pcbnew, os
W=os.environ["PCBWORK"]
pcbnew.ExportSpecctraDSN(pcbnew.LoadBoard(W+"/NIR_TIA_DRAFT.kicad_pcb"), W+"/board.dsn")
print("DSN wyeksportowany")
EOF
HOME=/home/user/khome "$FR" -de "$PCBWORK/board.dsn" -do "$PCBWORK/board.ses" -mp ${FR_PASSES:-30} 2>&1 | grep -E "Auto-routing stage completed" | tail -1
python3 - <<'EOF' 2>&1 | grep -viE "leak|assert"
import pcbnew, os
W=os.environ["PCBWORK"]
b=pcbnew.LoadBoard(W+"/NIR_TIA_DRAFT.kicad_pcb")
pcbnew.ImportSpecctraSES(b, W+"/board.ses")
pcbnew.SaveBoard(W+"/NIR_TIA_DRAFT.kicad_pcb", b)
print("SES zaimportowany")
EOF
echo "[4/6] finalizacja etap 1 (usuwanie)"
STAGE=1 ZONE=0 python3 finalize.py 2>&1 | grep -viE "Debug:|leak|assert"
echo "[5/6] finalizacja etap 2 (strefy + wypełnienie)"
STAGE=2 STITCH=0 ZONE=1 python3 finalize.py 2>&1 | grep -viE "Debug:|leak|assert"
echo "[6/6] DRC"
cd "$PCBWORK"
kicad-cli pcb drc --severity-all --exit-code-violations -o /tmp/drc_ship.txt NIR_TIA_DRAFT.kicad_pcb; echo "EXIT=$?"
grep -E "^\*\* Found" /tmp/drc_ship.txt
