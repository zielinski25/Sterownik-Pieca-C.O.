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
    "D1": (5.5,44.365,0), "D2": (20,49.5,180),
    "D3": (5.5,29.365,0), "D4": (20,34.5,180),
    "R1": (9.2,43.73,90), "C1": (11.0,43.73,90),
    "R2": (20.0,45.0,90), "C2": (21.8,45.0,90),
    "R3": (9.2,28.73,90), "C3": (11.0,28.73,90),
    "R4": (20.0,30.0,90), "C4": (21.8,30.0,90),
    "R5": (50.0,34.5,0), "R6": (50.0,36.5,0),
    "R7": (50.0,38.5,0), "R8": (50.0,40.5,0),
    "R9": (30,50,0), "R10": (30,47,0),
    "R11": (55.0,35.0,0), "R12": (55.0,37.2,0), "R13": (60.0,16.0,0),
    "R_LID": (31,14,0), "R_LED1": (5,12,0), "R_LED2": (12,12,0),
    "R_LED4": (58,22,0), "R_OK": (57,26,0), "R_BLOKADA": (70,25,0),
    "C5": (19.0,41.0,0), "C6": (19.0,26.0,0), "C7": (43,44,0),
    "C8": (35,14,0), "C9": (70,14,0),
    "K1": (60,45,0), "S1": (74,54,0), "S2": (74,48,0), "S3": (74,42,0), "S4": (74,36,0),
    "X1": (35,10,90), "X2": (57.5,10,0), "X3": (70,10,0),
    "X4": (5,4.5,0), "X5": (12,4.5,0), "X6": (20,4.5,0), "X7": (28,4.5,0),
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
    elif ref=="X1": w,h=5,38; style="through_hole"; lib="ESP32_Header_2x15_UNVERIFIED"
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
    lines.append(f'(zone (net 0) (net_name "") (layer "B.Cu") (uuid {q(uid())}) (hatch edge 0.5) (keepout (tracks not_allowed) (vias not_allowed) (pads allowed) (copperpour not_allowed) (footprints allowed)) (polygon (pts {poly})))')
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
def segment(a,b,net,layer="F.Cu"):
    if math.dist(a,b)<0.01: return
    lines.append(f'(segment (start {a[0]:.4f} {a[1]:.4f}) (end {b[0]:.4f} {b[1]:.4f}) (width 0.2) (layer {q(layer)}) (net {NET_ID[net]}) (uuid {q(uid())}))')
for ch in range(1,5):
    amp='U1' if ch in (1,2) else 'U2'
    in_pin=2 if ch in (1,3) else 6
    out_pin=1 if ch in (1,3) else 7
    diode=f'D{ch}'; rf=f'R{ch}'; cf=f'C{ch}'
    summ=global_pad(amp,in_pin); outp=global_pad(amp,out_pin)
    diode_cathode=global_pad(diode,2)
    if ch in (2,4):
        # Leave the op-amp pin horizontally before descending to the detector;
        # a direct diagonal crosses the adjacent V_BIAS input pad (pin 5).
        escape=(18.8,summ[1])
        bend=(18.8,diode_cathode[1])
        segment(summ,escape,f'SUM{ch}')
        segment(escape,bend,f'SUM{ch}')
        segment(bend,diode_cathode,f'SUM{ch}')
    else:
        segment(summ,diode_cathode,f'SUM{ch}')
    for target in (global_pad(rf,1),global_pad(cf,1)):
        segment(summ,target,f'SUM{ch}')
    for target in (global_pad(rf,2),global_pad(cf,2)):
        segment(outp,target,f'FB{ch}')
# The ADC input nets run independently from each series resistor to its ADS1115 pin.
for ch in range(1,5):
    segment(global_pad('U3', ch+3), global_pad(f'R{ch+4}', 2), f'AIN{ch}')
# Decouple both op-amp supplies with short local connections to their bypass capacitors.
for amp, cap in (("U1", "C5"), ("U2", "C6")):
    segment(global_pad(amp, 8), global_pad(cap, 1), "VCC5")
# Join the local bypass capacitors on a clear F.Cu lane west of the TIA packages.
segment(global_pad("C5", 1), (16.0, 41.0), "VCC5")
segment((16.0, 41.0), (16.0, 26.0), "VCC5")
segment((16.0, 26.0), global_pad("C6", 1), "VCC5")
# Bring VCC5 around the bottom edge of the TIA/photodiode area to R9,
# avoiding the FB2 feedback capacitor pad and the D2 through-hole pads.
for a, b in zip(
    [(16.0, 41.0), (16.0, 52.0), (29.05, 52.0)],
    [(16.0, 52.0), (29.05, 52.0), global_pad("R9", 1)],
):
    segment(a, b, "VCC5")
# Connect the front-end supply rail to the ESP32 header via a lane clear of its pads.
for a, b in zip(
    [(16.0, 26.0), (15.6, 26.0), (15.6, 8.73)],
    [(15.6, 26.0), (15.6, 8.73), global_pad("X1", 2)],
):
    segment(a, b, "VCC5")
# Extend VCC5 to the relay and the external 5 V connector/decoupler.
for a, b in zip(
    [(29.05, 52.0), (50.0, 52.0), (50.0, 42.46)],
    [(50.0, 52.0), (50.0, 42.46), global_pad("K1", 1)],
):
    segment(a, b, "VCC5")
for a, b in zip(
    [global_pad("K1", 1), (52.5, 42.46), (52.5, 20.0), (68.0, 20.0), (68.0, 14.0)],
    [(52.5, 42.46), (52.5, 20.0), (68.0, 20.0), (68.0, 14.0), global_pad("C9", 1)],
):
    segment(a, b, "VCC5")
segment(global_pad("C9", 1), global_pad("X3", 1), "VCC5")
def via(x,y,net="GND"):
    lines.append(f'(via (at {x:.4f} {y:.4f}) (size 0.6) (drill 0.3) (layers "F.Cu" "B.Cu") (net {NET_ID[net]}) (uuid {q(uid())}))')
# Center the analog V_BIAS on the divider and carry it to both op-amp inputs.
segment(global_pad("R9", 2), global_pad("R10", 1), "V_BIAS")
bias_escapes = {
    ("U1", "3"): (11.2, 48.0), ("U1", "5"): (22.5, 51.2),
    ("U2", "3"): (11.2, 33.5), ("U2", "5"): (23.8, 36.8),
}
for (ref, pin), point in bias_escapes.items():
    start = global_pad(ref, pin)
    if (ref, pin) == ("U1", "5"):
        fpath = [start, (17.4, 46.905), (17.4, 51.2), point]
    elif (ref, pin) == ("U2", "5"):
        fpath = [start, (17.4, 31.905), (17.4, 36.8), point]
    elif (ref, pin) == ("U1", "3"):
        fpath = [start, (11.2, 45.635), point]
    else:
        fpath = [start, (11.2, 30.635), point]
    for a, b in zip(fpath, fpath[1:]):
        segment(a, b, "V_BIAS")
    via(point[0], point[1], "V_BIAS")
segment((22.5, 51.2), global_pad("R10", 1), "V_BIAS")
for a, b in zip(
    [(11.2, 48.0), (2.2, 48.0), (2.2, 38.5), (11.2, 33.5),
     (11.2, 38.5), (23.8, 38.5), (2.2, 48.0), (2.2, 52.8), (22.5, 52.8)],
    [(2.2, 48.0), (2.2, 38.5), (11.2, 38.5), (11.2, 38.5),
     (23.8, 38.5), (23.8, 36.8), (2.2, 52.8), (22.5, 52.8), (22.5, 51.2)],
):
    segment(a, b, "V_BIAS", "B.Cu")
# Join the 3.3 V pull-up/decoupling branch to the sensor supply pin, routing
# north of the ESP32 header's through-hole pads and around the pull-up's other terminal.
for a, b in zip(
    [global_pad("R_LID", 1), (29.4, 14.0), (29.4, 12.8), (34.25, 12.8)],
    [(29.4, 14.0), (29.4, 12.8), (34.25, 12.8), global_pad("C8", 1)],
):
    segment(a, b, "VDD3V3")
for a, b in zip(
    [global_pad("C8", 1), (33.4, 12.8), (54.0, 12.8), (54.0, 10.0)],
    [(33.4, 12.8), (54.0, 12.8), (54.0, 10.0), global_pad("X2", 2)],
):
    segment(a, b, "VDD3V3")
# Extend the same supply branch to ESP32 3V3, ADS1115, pull-ups and DS18B20.
for a, b in zip(
    [global_pad("X1", 3), (19.76, 12.8)],
    [(19.76, 12.8), (29.4, 12.8)],
):
    segment(a, b, "VDD3V3")
sda_supply_via = (48.0, 40.0)
rs_pullup_via = (55.95, 38.4)
segment(global_pad("U3", 8), sda_supply_via, "VDD3V3")
via(sda_supply_via[0], sda_supply_via[1], "VDD3V3")
segment(global_pad("R12", 2), rs_pullup_via, "VDD3V3")
via(rs_pullup_via[0], rs_pullup_via[1], "VDD3V3")
segment(sda_supply_via, rs_pullup_via, "VDD3V3", "B.Cu")
sensor_supply_via = (58.8, 16.0)
via(sensor_supply_via[0], sensor_supply_via[1], "VDD3V3")
segment(rs_pullup_via, sensor_supply_via, "VDD3V3", "B.Cu")
segment(global_pad("R12", 2), global_pad("R11", 2), "VDD3V3")
for a, b in zip(
    [(54.0, 10.0), (58.8, 10.0), (58.8, 16.0)],
    [(58.8, 10.0), (58.8, 16.0), global_pad("R13", 1)],
):
    segment(a, b, "VDD3V3")
# GND vias: connect SMD ground pads locally. The ADS1115's adjacent GND pads
# escape horizontally to vias outside the 0.5 mm-pitch pin field. Photodiode
# anodes use short F.Cu drops to vias outside the SUM copper cutouts.
via_escape={
    ("U1","4"):(12.46,48.0), ("U2","4"):(12.46,33.0),
    ("U3","1"):(41.5,39.0), ("U3","3"):(41.5,40.0),
}
for (ref,pin),point in via_escape.items():
    segment(global_pad(ref,pin),point,"GND")
    via(*point)
for ref,pin in [("D1","1"),("D2","1"),("D3","1"),("D4","1")]:
    start=global_pad(ref,pin)
    point={"D1":(3.2,44.365),"D2":(23.4,49.5),"D3":(3.2,29.365),"D4":(24.0,34.5)}[ref]
    segment(start,point,"GND")
    via(*point)
for (ref,pin),nets in NODE_NET.items():
    if nets != {"GND"} or (ref,pin) in via_escape or ref in {"D1","D2","D3","D4"}:
        continue
    if any(p[0]==str(pin) and p[3]=="smd" for p in pads_for(ref)):
        via(*global_pad(ref,pin))
# Bridge U1.4 to D1.1 on F.Cu, staying clear of the B.Cu SUM1 keepout and V_BIAS routes.
for a, b in zip(
    [global_pad("U1", 4), (13.0, 49.0), (4.0, 49.0), (4.0, 44.365)],
    [(13.0, 49.0), (4.0, 49.0), (4.0, 44.365), global_pad("D1", 1)],
):
    segment(a, b, "GND")
lines.append(')')
OUT.write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(f'Wrote {OUT}: {len(COMPS)} footprints, {len(NETS)} named nets (+ empty net 0), {sum(len(d["nodes"]) for n,d in SOURCE_NETS.items() if n)} netlist nodes')
print('Source pad conflicts:', conflicts_found)
print('Routing generated: local SUM/FB loops and short GND drops only; remaining nets still need routing and KiCad DRC.')
