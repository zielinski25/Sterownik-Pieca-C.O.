#!/bin/bash
# Pełny przebieg produkcyjny: płytka -> routing własny -> freerouting -> finalizacja -> DRC
set -e
. /home/user/kicad_env.sh
export MALLOC_ARENA_MAX=1 MALLOC_TRIM_THRESHOLD_=131072
export PCBWORK=${PCBWORK:-/tmp/pcbwork}
export KICAD_FOOTPRINT_LIB=${KICAD_FOOTPRINT_LIB:-/home/user/kicadroot/usr/share/kicad/footprints}
LOG=/tmp/run_all.log
: > $LOG
cd "$(dirname "$0")"
rm -f "$PCBWORK/NIR_TIA_DRAFT.kicad_pcb"
echo "[1/5] budowa płytki"            >> $LOG
python3 build_board.py             >> $LOG 2>&1
echo "[2/5] routing własny"           >> $LOG
ORDER_VARIANT=${ORDER_VARIANT:-3} python3 route_pcb.py >> $LOG 2>&1 || true
grep -E "RAZEM" $LOG | tail -1
echo "[3/5] freerouting"              >> $LOG
python3 - <<'EOF' >> $LOG 2>&1
import pcbnew, os
W=os.environ["PCBWORK"]
pcbnew.ExportSpecctraDSN(pcbnew.LoadBoard(W+"/NIR_TIA_DRAFT.kicad_pcb"), W+"/board.dsn")
EOF
HOME=/home/user/khome /tmp/fr/freerouting-2.6.0-linux-x64/bin/freerouting \
    -de "$PCBWORK/board.dsn" -do "$PCBWORK/board.ses" -mp ${FR_PASSES:-20} \
    >> $LOG 2>&1 || true
grep -E "Auto-routing stage completed" $LOG | tail -1
python3 - <<'EOF' >> $LOG 2>&1
import pcbnew, os
W=os.environ["PCBWORK"]
b=pcbnew.LoadBoard(W+"/NIR_TIA_DRAFT.kicad_pcb")
pcbnew.ImportSpecctraSES(b, W+"/board.ses")
pcbnew.SaveBoard(W+"/NIR_TIA_DRAFT.kicad_pcb", b)
EOF
echo "[4/5] finalizacja"              >> $LOG
STITCH=${STITCH:-1} ZONE=${ZONE:-1} python3 finalize.py >> $LOG 2>&1
tail -8 $LOG | grep -E "^[1-4]\)" || true
echo "[5/5] DRC"                      >> $LOG
cd "$PCBWORK"
kicad-cli pcb drc --severity-all -o /tmp/drc_final.txt NIR_TIA_DRAFT.kicad_pcb >> $LOG 2>&1
grep -E "^Found" /tmp/drc_final.txt
grep -oE "^\[[a-z_]+\]" /tmp/drc_final.txt | sort | uniq -c | sort -rn
