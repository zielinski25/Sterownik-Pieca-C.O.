#!/usr/bin/env python3
"""Build an editable KiCad placement/netlist draft from the checked-in source netlist.

Footprint geometry is embedded and intentionally provisional. This script does not
route copper or claim DRC/manufacturing readiness.
"""
from __future__ import annotations
import math
import re
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NETLIST = ROOT / "dokumentacja/netlist_TIA.kicad_net"
OUT = ROOT / "nir_tia_pcb/NIR_TIA_DRAFT.kicad_pcb"

def uid() -> str:
    return str(uuid.uuid4())

def q(value: str) -> str:
    return '"' + value.replace('\\', '\\\\').replace('"', '\\"') + '"'

def blocks(text: str, prefix: str):
    """Yield balanced top-level blocks beginning with prefix, ignoring strings/comments."""
    for match in re.finditer(re.escape(prefix), text):
        start = match.start(); level = 0; quoted = False; escaped = False; comment = False
        for i in range(start, len(text)):
            c = text[i]
            if comment:
                if c == '\n': comment = False
                continue
            if quoted:
                if escaped: escaped = False
                elif c == '\\': escaped = True
                elif c == '"': quoted = False
                continue
            if c == ';': comment = True
            elif c == '"': quoted = True
            elif c == '(': level += 1
            elif c == ')':
                level -= 1
                if level == 0:
                    yield text[start:i+1]
                    break

def parse_sources():
    text = NETLIST.read_text(encoding="utf-8")
    comp_data = {}
    for b in blocks(text, '(comp (ref '):
        ref = re.search(r'\(comp \(ref ([^)]+)\)', b).group(1)
        value = re.search(r'\(value ([^)]+)\)', b).group(1)
        fm = re.search(r'\(footprint (?:"([^"]+)"|([^ )]+))\)', b)
        footprint = (fm.group(1) or fm.group(2)) if fm else ""
        comp_data[ref] = {"value": value, "footprint": footprint}
    net_data = {}
    for b in blocks(text, '(net (code '):
        cm = re.search(r'\(net \(code (\d+)\) \(name "([^"]*)"\)', b)
        if not cm: continue
        code, name = int(cm.group(1)), cm.group(2)
        net_data[name] = {"code": code, "nodes": re.findall(r'\(node \(ref ([^)]+)\) \(pin ([^)]+)\)\)', b)}
    return comp_data, net_data

COMPS, SOURCE_NETS = parse_sources()
# Net assignment is taken from the corrected local netlist. The previous duplicated
# assignments (R10.2 and S1.1) must remain fixed upstream in the schematic/netlist.
NODE_NET = {}
conflicts_found = {}
for net, data in SOURCE_NETS.items():
    if not net: continue
    for ref, pin in data["nodes"]:
        key = (ref, pin)
        NODE_NET.setdefault(key, set()).add(net)
for key, found in NODE_NET.items():
    if len(found) > 1:
        conflicts_found[key] = sorted(found)
NETS = [n for n in SOURCE_NETS if n]
NET_ID = {name: i + 1 for i, name in enumerate(NETS)}

# Placement: exact anchors from LAYOUT_PCB_TIA.md where practical; close placement for SUM loops.
PLACEMENT = {
    "U1": (15,45,0), "U2": (15,30,0), "U3": (45,40,0),
    "D1": (6.5,44.365,0), "D2": (20,49.5,180),
    "D3": (6.5,29.365,0), "D4": (20,34.5,180),
    "R1": (9.8,43.73,270), "C1": (11.1,43.73,270),
    "R2": (19.3,45.0,270), "C2": (21.0,45.0,270),
    "R3": (9.8,28.73,270), "C3": (11.1,28.73,270),
    "R4": (19.3,30.0,270), "C4": (21.0,30.0,270),
    "R5": (41.0,39.5,0), "R6": (41.0,40.5,0),
    "R7": (49.0,40.5,0), "R8": (49.0,39.5,0),
    "R9": (30,50,0), "R10": (30,47,0),
    "R11": (49.5,42.0,90), "R12": (49.5,38.0,90), "R13": (55,13,0),
    "R_LID": (31,14,0), "R_LED1": (5,12,0), "R_LED2": (12,12,0),
    "R_LED4": (28,12,0), "R_OK": (57,30,0), "R_BLOKADA": (69,30,0),
    "C5": (19,47,0), "C6": (19,32,0), "C7": (43,44,0),
    "C8": (35,14,0), "C9": (70,14,0),
    "K1": (60,45,0), "S1": (70,45,0), "S2": (70,40,0), "S3": (65,35,0), "S4": (75,30,0),
    "X1": (35,10,90), "X2": (55,10,0), "X3": (70,10,0),
    "X4": (5,7,0), "X5": (12,7,0), "X6": (20,7,0), "X7": (28,7,0),
    "X8": (60,30,0), "X9": (66,30,0),
}

# Return pad geometry in local coordinates: number, x, y, pad type, size, drill, shape.
def pads_for(ref):
    if ref in ("U1", "U2"):
        out=[]
        for n in range(1,5): out.append((str(n),-2.54,-1.905+(n-1)*1.27,"smd",(1.55,0.65),None,"roundrect"))
        for n in range(5,9): out.append((str(n),2.54,1.905-(n-5)*1.27,"smd",(1.55,0.65),None,"roundrect"))
        return out
    if ref == "U3":
        out=[]
        for n in range(1,6): out.append((str(n),-1.75,-1.0+(n-1)*0.5,"smd",(0.9,0.3),None,"roundrect"))
        for n in range(6,11): out.append((str(n),1.75,1.0-(n-6)*0.5,"smd",(0.9,0.3),None,"roundrect"))
        return out
    if ref.startswith(("R","C")):
        is0805 = "0805" in COMPS[ref]["footprint"]
        half = 0.95 if is0805 else 0.75
        size = (1.0,1.25) if is0805 else (0.8,1.0)
        return [("1",-half,0,"smd",size,None,"roundrect"),("2",half,0,"smd",size,None,"roundrect")]
    if ref.startswith("D"):
        # Vishay BPW34 THT, P2.54. Exact cathode/anode orientation still needs 3D/pin-1 check.
        return [("1",-1.27,0,"thru_hole",(1.8,1.8),0.9,"circle"),("2",1.27,0,"thru_hole",(1.8,1.8),0.9,"circle")]
    if ref == "K1":
        # Provisional five-pin relay layout; exact manufacturer drawing/part number required.
        return [("1",-3.75,-2.54,"thru_hole",(1.8,1.8),0.9,"circle"),
                ("2",-3.75,2.54,"thru_hole",(1.8,1.8),0.9,"circle"),
                ("3",0,-2.54,"thru_hole",(1.8,1.8),0.9,"circle"),
                ("4",3.75,-2.54,"thru_hole",(1.8,1.8),0.9,"circle"),
                ("5",3.75,2.54,"thru_hole",(1.8,1.8),0.9,"circle")]
    if ref in ("S1","S2","S3","S4"):
        return [("1",-2.54,0,"thru_hole",(1.8,1.8),0.9,"circle"),("2",2.54,0,"thru_hole",(1.8,1.8),0.9,"circle")]
    if ref == "X1":
        # 2x15 ESP32 header. Netlist uses only pins 1..13; unused header pads remain explicit NC.
        out=[]
        for row in range(15):
            y=-17.78+row*2.54
            out.append((str(2*row+1),-1.27,y,"thru_hole",(1.8,1.8),0.9,"circle"))
            out.append((str(2*row+2),1.27,y,"thru_hole",(1.8,1.8),0.9,"circle"))
        return out
    if ref == "X2":
        return [(str(n),0,-2.54+(n-1)*2.54,"thru_hole",(1.8,1.8),0.9,"circle") for n in range(1,4)]
    if ref in ("X3","X6"):
        return [("1",-1.27,0,"thru_hole",(1.8,1.8),0.9,"circle"),("2",1.27,0,"thru_hole",(1.8,1.8),0.9,"circle")]
    if ref in ("X4","X5","X7","X8","X9"):
        return [("1",-1.27,0,"thru_hole",(1.8,1.8),0.9,"circle"),("2",1.27,0,"thru_hole",(1.8,1.8),0.9,"circle")]
    raise ValueError(f"No footprint pad map for {ref}")


def footprint(ref, meta):
    x,y,rot=PLACEMENT[ref]; value=meta["value"]
    if ref in ("U1","U2"): w,h=5.6,4.2; style="smd"; lib="SOIC-8_3.9x4.9mm_P1.27mm"
    elif ref=="U3": w,h=3.3,3.4; style="smd"; lib="TSSOP-10_3x3mm_P0.5mm"
    elif ref.startswith("R"): w,h=(2.0,1.25) if "0805" in meta["footprint"] else (1.6,0.9); style="smd"; lib=meta["footprint"].split(":")[-1]
    elif ref.startswith("C"): w,h=(2.0,1.25) if "0805" in meta["footprint"] else (1.6,0.9); style="smd"; lib=meta["footprint"].split(":")[-1]
    elif ref.startswith("D"): w,h=5.4,3.2; style="through_hole"; lib="DIP-2_W5.4xH3.2mm_P2.54mm_Vertical"
    elif ref=="K1": w,h=15,10; style="through_hole"; lib="Shrl-05VDC-SL-C_PROVISIONAL"
    elif ref in ("S1","S2","S3","S4"): w,h=6,3; style="through_hole"; lib="SPST_2P_UNVERIFIED"
    elif ref=="X1": w,h=38,5; style="through_hole"; lib="ESP32_Header_2x15_UNVERIFIED"
    elif ref=="X2": w,h=3,8; style="through_hole"; lib="1-Wire_Sonda_1x3"
    elif ref in ("X3","X6"): w,h=5,3; style="through_hole"; lib="PinHeader_1x2_P2.54mm"
    else: w,h=3,5; style="through_hole"; lib="LED_DIP_3mm"
    attr="smd" if style=="smd" else "through_hole"
    lines=[f'(footprint {q("NIR_Draft:"+lib)} (layer "F.Cu") (uuid {q(uid())}) (at {x:.4f} {y:.4f} {rot}) (attr {attr})',
           f'(property "Reference" {q(ref)} (at 0 {-h/2-0.8:.2f}) (layer "F.SilkS") (uuid {q(uid())}) (effects (font (size 0.8 0.8) (thickness 0.12))))',
           f'(property "Value" {q(value)} (at 0 {h/2+0.55:.2f}) (layer "F.Fab") (uuid {q(uid())}) (effects (font (size 0.65 0.65) (thickness 0.1))))',
           f'(fp_rect (start {-w/2:.3f} {-h/2:.3f}) (end {w/2:.3f} {h/2:.3f}) (stroke (width 0.12) (type default)) (fill none) (layer "F.Fab") (uuid {q(uid())}))',
           f'(fp_rect (start {-w/2-0.15:.3f} {-h/2-0.15:.3f}) (end {w/2+0.15:.3f} {h/2+0.15:.3f}) (stroke (width 0.12) (type default)) (fill none) (layer "F.CrtYd") (uuid {q(uid())}))']
    for number,px,py,ptype,size,drill,shape in pads_for(ref):
        padnet = next(iter(NODE_NET.get((ref,number), set())), None)
        layers='"F.Cu" "F.Paste" "F.Mask"' if ptype=="smd" else '"*.Cu" "*.Mask"'
        item=f'(pad {q(number)} {ptype} {shape} (at {px:.4f} {py:.4f}) (size {size[0]:.4f} {size[1]:.4f})'
        if drill is not None: item+=f' (drill {drill:.3f})'
        item+=f' (layers {layers})'
        if ptype=="smd": item+=' (roundrect_rratio 0.2)'
        if padnet and padnet in NET_ID: item+=f' (net {NET_ID[padnet]} {q(padnet)})'
        item+=')'; lines.append(item)
    lines.append(')')
    return '\n'.join(lines)

# Board root and names, including the empty net 0.
lines=['(kicad_pcb (version 20241229) (generator "pcbnew")',
       '(general (thickness 1.6))','(paper "A4")',
       '(layers (0 "F.Cu" signal) (31 "B.Cu" signal) (32 "B.Adhes" user) (33 "F.Adhes" user) (34 "B.Paste" user) (35 "F.Paste" user) (36 "B.SilkS" user) (37 "F.SilkS" user) (38 "B.Mask" user) (39 "F.Mask" user) (40 "Dwgs.User" user) (41 "Cmts.User" user) (42 "Eco1.User" user) (43 "Eco2.User" user) (44 "Edge.Cuts" user) (45 "Margin" user) (46 "B.CrtYd" user) (47 "F.CrtYd" user) (48 "B.Fab" user) (49 "F.Fab" user))',
       '(setup (pad_to_mask_clearance 0) (allow_soldermask_bridges_in_footprints no))',
       '(net 0 "")']
for name,i in NET_ID.items(): lines.append(f'(net {i} {q(name)})')
# 80 x 60 outline; KiCad's normal board coordinate system is used.
for a,b in [((0,0),(80,0)),((80,0),(80,60)),((80,60),(0,60)),((0,60),(0,0))]:
    lines.append(f'(gr_line (start {a[0]} {a[1]}) (end {b[0]} {b[1]}) (stroke (width 0.05) (type default)) (layer "Edge.Cuts") (uuid {q(uid())}))')
lines.append(f'(gr_text "NETLIST-BASED PLACEMENT DRAFT - NO ROUTING / VERIFY" (at 4 57) (layer "F.SilkS") (uuid {q(uid())}) (effects (font (size 1.0 1.0) (thickness 0.16))))')
# B.Cu GND plane outline; refill in KiCad. Cutouts are explicit copper keepouts around SUM pads.
gnd=NET_ID['GND']
lines.append(f'(zone (net {gnd}) (net_name "GND") (layer "B.Cu") (uuid {q(uid())}) (hatch edge 0.5) (connect_pads (clearance 0.2)) (min_thickness 0.2) (fill yes (thermal_gap 0.3) (thermal_bridge_width 0.3)) (polygon (pts (xy 0.5 0.5) (xy 79.5 0.5) (xy 79.5 59.5) (xy 0.5 59.5))))')
# Copper keepouts envelope the entire short cathode-to-IN- path plus 3 mm clearance.
sum_envelopes=[(4.77,41.365,15.46,47.365),(14.54,42.635,21.73,52.5),
               (4.77,26.365,15.46,32.365),(14.54,27.635,23.0,37.5)]
for x1,y1,x2,y2 in sum_envelopes:
    poly=f'(xy {x1:.4f} {y1:.4f}) (xy {x2:.4f} {y1:.4f}) (xy {x2:.4f} {y2:.4f}) (xy {x1:.4f} {y2:.4f})'
    lines.append(f'(zone (net 0) (net_name "") (layer "B.Cu") (uuid {q(uid())}) (hatch edge 0.5) (keepout (tracks not_allowed) (vias not_allowed) (pads not_allowed) (copperpour not_allowed) (footprints allowed)) (polygon (pts {poly})))')
for ref,meta in COMPS.items(): lines.append(footprint(ref,meta))

# Locally route the four critical SUM nodes and feedback loops first; other nets remain ratsnest.
def global_pad(ref, number):
    x,y,rot=PLACEMENT[ref]; t=math.radians(rot)
    item=next(p for p in pads_for(ref) if p[0]==str(number))
    px,py=item[1],item[2]
    # KiCad PCB coordinates have +Y downward and footprint angles rotate clockwise.
    # In its board coordinate frame this is the mirrored-Y transform, not the
    # conventional Cartesian transform used for a +Y-up plane.
    return (x+px*math.cos(t)+py*math.sin(t), y-px*math.sin(t)+py*math.cos(t))
def segment(a,b,net):
    if math.dist(a,b)<0.01: return
    lines.append(f'(segment (start {a[0]:.4f} {a[1]:.4f}) (end {b[0]:.4f} {b[1]:.4f}) (width 0.2) (layer "F.Cu") (net {NET_ID[net]}) (uuid {q(uid())}))')
for ch in range(1,5):
    amp='U1' if ch in (1,2) else 'U2'
    in_pin=2 if ch in (1,3) else 6
    out_pin=1 if ch in (1,3) else 7
    diode=f'D{ch}'; rf=f'R{ch}'; cf=f'C{ch}'
    summ=global_pad(amp,in_pin); outp=global_pad(amp,out_pin)
    for target in (global_pad(diode,2),global_pad(rf,1),global_pad(cf,1)):
        segment(summ,target,f'SUM{ch}')
    for target in (global_pad(rf,2),global_pad(cf,2)):
        segment(outp,target,f'FB{ch}')
# Short GND drops/vias from SMD GND pads into the B.Cu plane. Photodiode anode
# vias are placed outside the SUM keepouts so the plane is not present under the input.
def via(x,y,net="GND"):
    lines.append(f'(via (at {x:.4f} {y:.4f}) (size 0.6) (drill 0.3) (layers "F.Cu" "B.Cu") (net {NET_ID[net]}) (uuid {q(uid())}))')
for ref,pin,point in [
    ("U1","4",(12.46,48.0)), ("U2","4",(12.46,33.0)),
    ("U3","1",(42.0,39.0)), ("U3","3",(42.0,40.0)),
    ("C5","2",(20.9,47.0)), ("C6","2",(20.9,32.0)),
    ("C7","2",(44.8,44.0)), ("C8","2",(36.8,14.0)),
    ("C9","2",(72.0,14.0)), ("R10","2",(32.0,47.0)),
    ("D1","1",(4.2,44.365)), ("D2","1",(23.4,49.5)),
    ("D3","1",(4.2,29.365)), ("D4","1",(24.0,34.5)),
]:
    start=global_pad(ref,pin)
    segment(start,point,"GND")
    via(*point)
lines.append(')')
OUT.write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(f'Wrote {OUT}: {len(COMPS)} footprints, {len(NETS)} named nets (+ empty net 0), {sum(len(d["nodes"]) for n,d in SOURCE_NETS.items() if n)} netlist nodes')
print('Source pad conflicts:', conflicts_found)
print('Routing generated: local SUM/FB loops and short GND drops only; remaining nets still need routing and KiCad DRC.')
