#!/bin/bash
# Pełny, powtarzalny przebieg: płytka -> routing własny -> freerouting -> finalizacja -> DRC
set -e
export MALLOC_ARENA_MAX=1 MALLOC_TRIM_THRESHOLD_=131072
. /home/user/kicad_env.sh
T=$(dirname "$0")
W=${PCBWORK:-/tmp/pcbwork}
export PCBWORK=$W
mkdir -p "$W"
cd "$T"
rm -f "$W/NIR_TIA_DRAFT.kicad_pcb"
python3 build_board.py >/dev/null 2>&1
echo "[1/5] płytka zbudowana"
ORDER_VARIANT=${ORDER_VARIANT:-3} python3 route_pcb.py 2>&1 | grep -E "RAZEM|zapisano"
echo "[2/5] routing własny (analog + interlock)"
python3 - <<'EOF' 2>&1 | grep -viE "leak|assert|outline"
import pcbnew, os
W = os.environ["PCBWORK"]
b = pcbnew.LoadBoard(W + "/NIR_TIA_DRAFT.kicad_pcb")
pcbnew.ExportSpecctraDSN(b, W + "/board.dsn")
EOF
echo "[3/5] DSN wyeksportowany"
/tmp/fr/freerouting-2.6.0-linux-x64/bin/freerouting -de "$W/board.dsn" -do "$W/board.ses" -mp 20 2>&1 | grep -E "Auto-routing stage completed|Job .* finished"
python3 - <<'EOF' 2>&1 | grep -viE "leak|assert|outline"
import pcbnew, os
W = os.environ["PCBWORK"]
b = pcbnew.LoadBoard(W + "/NIR_TIA_DRAFT.kicad_pcb")
pcbnew.ImportSpecctraSES(b, W + "/board.ses")
pcbnew.SaveBoard(W + "/NIR_TIA_DRAFT.kicad_pcb", b)
print("SES zaimportowany")
EOF
echo "[4/5] finalizacja"
python3 finalize.py 2>&1 | grep -viE "leak|assert|outline"
echo "[5/5] DRC"
cd "$W" && kicad-cli pcb drc --severity-all -o /tmp/drc_final.txt NIR_TIA_DRAFT.kicad_pcb 2>&1 | grep Found
grep -oE "^\[[a-z_]+\]" /tmp/drc_final.txt | sort | uniq -c | sort -rn
