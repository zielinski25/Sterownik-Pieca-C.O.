# -*- coding: utf-8 -*-
"""render_gerber.py — niezależny renderer plików Gerber (RS-274X) i Excellon.

Czyta WYŁĄCZNIE pliki produkcyjne z katalogu gerbers/ (a nie płytkę .kicad_pcb),
więc obrazuje to, co realnie pójdzie do fabryki. Obsługuje: apertury C/R/O/P,
makra RoundRect, interpolację liniową i łuki G02/G03, regiony G36/G37 z polaryzacją
LPD/LPC (strefa masy z wycięciami) oraz plik wierceń Excellon.

Wyjście: reports/gerber_warstwy.png (2×2 panel) + pojedyncze warstwy w reports/gerber/.
"""
import math
import os
import re

from PIL import Image, ImageChops, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
G = os.path.join(PROJ, "gerbers")
OUTDIR = os.path.join(PROJ, "reports")
S = 14.0                      # px/mm

FILES = {
    "F_Cu": "NIR_TIA_DRAFT-F_Cu.gtl",
    "B_Cu": "NIR_TIA_DRAFT-B_Cu.gbl",
    "F_Mask": "NIR_TIA_DRAFT-F_Mask.gts",
    "B_Mask": "NIR_TIA_DRAFT-B_Mask.gbs",
    "F_Paste": "NIR_TIA_DRAFT-F_Paste.gtp",
    "B_Paste": "NIR_TIA_DRAFT-B_Paste.gbp",
    "F_SilkS": "NIR_TIA_DRAFT-F_Silkscreen.gto",
    "B_SilkS": "NIR_TIA_DRAFT-B_Silkscreen.gbo",
    "Edge_Cuts": "NIR_TIA_DRAFT-Edge_Cuts.gm1",
}


def parse_gerber(path):
    txt = open(path, encoding="utf-8", errors="replace").read()
    body = re.sub(r"%[^%]*%", "", txt)
    aps = {}
    for m in re.finditer(r"%ADD(\d+)([A-Za-z_][A-Za-z0-9_]*)(?:,([^*%]*))?\*%", txt):
        num, name, params = int(m.group(1)), m.group(2), m.group(3)
        vals = [float(v) for v in params.split("X")] if params else []
        aps[num] = (name, vals)
    prims, used = [], set()
    x = y = 0.0
    ap, pol, mode = None, 1, 1
    region, contours, cur = False, [], []
    for raw in body.splitlines():
        ln = raw.strip()
        if not ln or ln.startswith("G04"):
            continue
        for cmd in ln.split("*"):
            cmd = cmd.strip()
            if not cmd:
                continue
            if cmd == "G36":
                region, contours, cur = True, [], []
                continue
            if cmd == "G37":
                if cur:
                    contours.append(cur)
                prims.append(("REGION", [c[:] for c in contours], pol))
                region, contours, cur = False, [], []
                continue
            if cmd in ("G01", "G1"):
                mode = 1
                continue
            if cmd in ("G02", "G2"):
                mode = 2
                continue
            if cmd in ("G03", "G3"):
                mode = 3
                continue
            if cmd in ("G74", "G75") or cmd.startswith("M0"):
                continue
            m = re.match(r"^D(\d\d+)$", cmd)
            if m:
                ap = int(m.group(1))
                used.add(ap)
                continue
            if cmd in ("%LPD*%", "LPD"):
                pol = 1
                continue
            m = re.match(r"^(?:X(-?\d+))?(?:Y(-?\d+))?(?:I(-?\d+))?(?:J(-?\d+))?D0?([123])$", cmd)
            if not m:
                continue
            nx = int(m.group(1)) / 1e6 if m.group(1) else x
            ny = int(m.group(2)) / 1e6 if m.group(2) else y
            i = int(m.group(3)) / 1e6 if m.group(3) else 0.0
            j = int(m.group(4)) / 1e6 if m.group(4) else 0.0
            d = int(m.group(5))
            if region:
                if d == 2:
                    if cur:
                        contours.append(cur)
                    cur = [(nx, ny)]
                elif d == 1:
                    cur.append((nx, ny))
                x, y = nx, ny
                continue
            if d == 2:
                x, y = nx, ny
            elif d == 1:
                if mode == 1:
                    prims.append(("LINE", (x, y), (nx, ny), ap, pol))
                else:
                    prims.append(("ARC", (x, y), (nx, ny), (x + i, y + j), mode, ap, pol))
                x, y = nx, ny
            else:
                prims.append(("FLASH", (nx, ny), ap, pol))
                x, y = nx, ny
    # polaryzacja LPC (%LPC*% jest w bloku parametrycznym, więc czytamy z oryginału)
    prims = apply_polarity(txt, prims)
    return prims, aps, used


def apply_polarity(txt, prims):
    """Ustala polaryzację prymitywów na podstawie kolejności %LPD/%LPC*% w pliku."""
    toks = re.findall(r"%LP[DC]\*%|X-?\d+Y-?\d+D0?[13]\*|D0?3\*", txt)
    pol, out, idx = 1, [], 0
    seq = []
    for t in toks:
        if t.startswith("%LP"):
            pol = 1 if t[3] == "D" else 0
        else:
            seq.append(pol)
    for p in prims:
        if p[0] in ("LINE", "ARC", "FLASH", "REGION"):
            pol = seq[idx] if idx < len(seq) else 1
            idx += 1
            out.append(p[:1] + p[1:-1] + (pol,))
        else:
            out.append(p)
    return out


def parse_excellon(path):
    tools, holes, cur = {}, [], None
    for raw in open(path, encoding="utf-8", errors="replace"):
        ln = raw.strip()
        m = re.match(r"^T(\d+)C([\d.]+)$", ln)
        if m:
            tools[int(m.group(1))] = float(m.group(2))
            continue
        m = re.match(r"^T(\d+)$", ln)
        if m:
            cur = None if int(m.group(1)) == 0 else int(m.group(1))
            continue
        m = re.match(r"^X(-?[\d.]+)Y(-?[\d.]+)$", ln)
        if m and cur:
            holes.append((float(m.group(1)), -float(m.group(2)), tools.get(cur, 0.3)))
    return holes, tools


def draw_flash(d, aps, ap, x, y, fill):
    name, v = aps.get(ap, ("C", [0.2]))
    if name == "C":
        r = v[0] / 2 * S
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill)
    elif name == "R":
        w, h = v[0] / 2 * S, v[1] / 2 * S
        d.rectangle([x - w, y - h, x + w, y + h], fill=fill)
    elif name == "O":
        w, h = v[0] * S, v[1] * S
        d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2],
                            radius=min(w, h) / 2, fill=fill)
    elif name == "P":
        n = int(v[1]) if len(v) > 1 else 6
        r = v[0] / 2 * S
        pts = [(x + r * math.cos(2 * math.pi * k / n + math.pi / 2),
                y + r * math.sin(2 * math.pi * k / n + math.pi / 2)) for k in range(n)]
        d.polygon(pts, fill=fill)
    elif name.startswith("RoundRect"):
        rr = v[0] * S
        pts = [(x + v[i] * S, y + v[i + 1] * S) for i in range(1, 9, 2)]
        d.polygon(pts, fill=fill)
        for (px, py) in pts:
            d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=fill)
    else:
        r = 0.15 * S
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def render(prims, aps, bbox, holes=(), show_holes=False, min_w=1):
    x0, y0, x1, y1 = bbox
    W, H = int((x1 - x0) * S) + 2, int((y1 - y0) * S) + 2
    img = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(img)

    def T(p):
        return ((p[0] - x0) * S, (y1 - p[1]) * S)

    for p in prims:
        kind = p[0]
        if kind == "LINE":
            _, a, b, ap, pol = p
            v = aps.get(ap, ("C", [0.2]))[1]
            w = max(min_w, int(round((v[0] if v else 0.2) * S)))
            col = 255 if pol else 0
            d.line([T(a), T(b)], fill=col, width=w)
            for q in (a, b):
                r = w / 2
                px, py = T(q)
                d.ellipse([px - r, py - r, px + r, py + r], fill=col)
        elif kind == "ARC":
            _, a, b, c, md, ap, pol = p
            v = aps.get(ap, ("C", [0.2]))[1]
            w = max(1, int(round((v[0] if v else 0.2) * S)))
            col = 255 if pol else 0
            r = math.hypot(a[0] - c[0], a[1] - c[1])
            a0 = math.atan2(a[1] - c[1], a[0] - c[0])
            a1 = math.atan2(b[1] - c[1], b[0] - c[0])
            if md == 2:
                while a1 >= a0:
                    a1 -= 2 * math.pi
            else:
                while a1 <= a0:
                    a1 += 2 * math.pi
            n = max(6, int(abs(a1 - a0) * r * S / 3))
            pts = [T((c[0] + r * math.cos(a0 + (a1 - a0) * k / n),
                      c[1] + r * math.sin(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
            d.line(pts, fill=col, width=w, joint="curve")
        elif kind == "FLASH":
            _, pt, ap, pol = p
            draw_flash(d, aps, ap, *T(pt), fill=255 if pol else 0)
        elif kind == "REGION":
            _, contours, pol = p
            sub = Image.new("L", (W, H), 0)
            sd = ImageDraw.Draw(sub)
            for c in contours:
                if len(c) >= 3:
                    sd.polygon([T(q) for q in c], fill=255)
            # dla masek 0/255: XOR == difference, AND NOT == subtract
            img = ImageChops.difference(img, sub) if pol else \
                ImageChops.subtract(img, sub)
            d = ImageDraw.Draw(img)
    if show_holes:
        for (hx, hy, dia) in holes:
            r = dia / 2 * S
            px, py = T((hx, hy))
            d.ellipse([px - r, py - r, px + r, py + r], fill=0)
            d.ellipse([px - r * 0.45, py - r * 0.45, px + r * 0.45, py + r * 0.45], fill=255)
    return img


def paint(base, mask, color, alpha=255):
    """Nakłada warstwę (maskę L) na obraz RGB w zadanym kolorze."""
    solid = Image.new("RGB", base.size, color)
    m = mask.point(lambda v: alpha if v > 127 else 0)
    base.paste(solid, (0, 0), m)
    return base


def main():
    os.makedirs(os.path.join(OUTDIR, "gerber"), exist_ok=True)
    data, bbox = {}, [1e9, 1e9, -1e9, -1e9]
    print("Warstwa      plik                                    prymitywy  apertury")
    stats = {}
    for k, f in FILES.items():
        prims, aps, used = parse_gerber(os.path.join(G, f))
        data[k] = (prims, aps)
        stats[k] = len(prims)
        xs, ys = [], []
        for pr in prims:
            if pr[0] == "LINE":
                xs += [pr[1][0], pr[2][0]]
                ys += [pr[1][1], pr[2][1]]
            elif pr[0] == "FLASH":
                xs.append(pr[1][0])
                ys.append(pr[1][1])
            elif pr[0] == "ARC":
                xs += [pr[1][0], pr[2][0]]
                ys += [pr[1][1], pr[2][1]]
            elif pr[0] == "REGION":
                for c in pr[1]:
                    for q in c:
                        xs.append(q[0])
                        ys.append(q[1])
        if xs:
            bbox = [min(bbox[0], min(xs)), min(bbox[1], min(ys)),
                    max(bbox[2], max(xs)), max(bbox[3], max(ys))]
        print(f"{k:12s} {f:38s} {len(prims):7d}  {len(used):6d}")

    holes, tools = parse_excellon(os.path.join(G, "NIR_TIA_DRAFT.drl"))
    print(f"\nwiercenia: {len(holes)} otworów, narzędzia: "
          f"{', '.join('T%d=%s' % (k, v) for k, v in sorted(tools.items()))}")
    bbox = [bbox[0] - 2.5, bbox[1] - 2.5, bbox[2] + 2.5, bbox[3] + 2.5]
    print("bbox [mm]:", [round(v, 2) for v in bbox])

    # kontrola zamknięcia obrysu (Edge.Cuts): każdy koniec odcinka musi wystąpić parzyście
    ends = {}
    for pr in data["Edge_Cuts"][0]:
        if pr[0] == "LINE":
            for q in (pr[1], pr[2]):
                key = (round(q[0], 3), round(q[1], 3))
                ends[key] = ends.get(key, 0) + 1
    bad = {k: v for k, v in ends.items() if v % 2}
    print("obrys Edge.Cuts: %d odcinków, %d wierzchołków, kontur %s"
          % (len(data["Edge_Cuts"][0]), len(ends),
             "ZAMKNIĘTY" if not bad else "NIEDOMKNIĘTY: %s" % bad))

    masks = {}
    for k, (prims, aps) in data.items():
        masks[k] = render(prims, aps, bbox, min_w=3 if k == "Edge_Cuts" else 1)
        masks[k].save(os.path.join(OUTDIR, "gerber", k + ".png"))

    BG = (255, 255, 255)
    panels = []

    # 1) miedź górna
    im = Image.new("RGB", masks["F_Cu"].size, BG)
    paint(im, masks["F_SilkS"], (200, 150, 0))
    paint(im, masks["F_Cu"], (200, 40, 40))
    paint(im, masks["F_Paste"], (150, 150, 150), 160)
    paint(im, masks["Edge_Cuts"], (0, 140, 60))
    panels.append(("1. F.Cu + F.SilkS + F.Paste + Edge.Cuts", im))

    # 2) miedź dolna (strefa masy z wycięciami)
    im = Image.new("RGB", masks["B_Cu"].size, BG)
    paint(im, masks["B_SilkS"], (200, 150, 0))
    paint(im, masks["B_Cu"], (40, 70, 190))
    paint(im, masks["B_Paste"], (150, 150, 150), 160)
    paint(im, masks["Edge_Cuts"], (0, 140, 60))
    panels.append(("2. B.Cu (strefa GND) + B.SilkS + B.Paste + Edge.Cuts", im))

    # 3) obie miedzie + wiercenia
    im = Image.new("RGB", masks["F_Cu"].size, BG)
    paint(im, masks["B_Cu"], (150, 185, 235))
    paint(im, masks["F_Cu"], (215, 90, 90))
    h = render([], {}, bbox, holes, show_holes=True, min_w=3)
    paint(im, h, (20, 20, 20))
    paint(im, masks["Edge_Cuts"], (0, 140, 60))
    panels.append(("3. F.Cu + B.Cu + wiercenia (Excellon) + obrys", im))

    # 4) maski i obrys + wiercenia
    im = Image.new("RGB", masks["F_Cu"].size, BG)
    paint(im, masks["B_Mask"], (225, 205, 235))
    paint(im, masks["F_Mask"], (205, 235, 205))
    paint(im, h, (60, 60, 60))
    paint(im, masks["Edge_Cuts"], (0, 140, 60))
    panels.append(("4. F.Mask + B.Mask + wiercenia + obrys", im))

    pad = 26
    w, hh = panels[0][1].size
    W = 2 * w + 3 * pad
    H = 2 * hh + 3 * pad + 2 * 22
    sheet = Image.new("RGB", (W, H), (250, 250, 250))
    dd = ImageDraw.Draw(sheet)
    for i, (cap, im) in enumerate(panels):
        cx = pad + (i % 2) * (w + pad)
        cy = pad + (i // 2) * (hh + pad + 22) + 22
        dd.text((cx, cy - 16), cap, fill=(20, 20, 20))
        sheet.paste(im, (cx, cy))
        dd.rectangle([cx, cy, cx + w, cy + hh], outline=(160, 160, 160))
    out = os.path.join(OUTDIR, "gerber_warstwy.png")
    sheet.save(out)
    print("\nzapisano:", out, sheet.size)
    print("pojedyncze warstwy:", os.path.join(OUTDIR, "gerber"))


if __name__ == "__main__":
    main()
