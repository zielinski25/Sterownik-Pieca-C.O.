# -*- coding: utf-8 -*-
"""
Router siatkowy dla płytki NIR-TIA (2 warstwy Cu, siatka 0.25 mm).

Model:
  * `cu`  — rzeczywista miedź (prostokąty padów, osie ścieżek, przelotki)
  * `own` — miedź powiększona o prześwit (do sprawdzania przejść w A*)

Reguły: ścieżka 0.25 mm (zasilanie 0.30), prześwit 0.2 mm, via 0.6/0.3,
miedź 0.5 mm od krawędzi, otwór-otwór 0.25 mm.

Kolejność trasowania: SUM1-4 -> FB1-4 -> V_BIAS -> AIN1-4 -> I2C -> sygnały
cyfrowe -> zasilanie. Węzły SUM i AIN bez przelotek.
"""
import os
import sys
import heapq
from math import ceil, hypot

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design
import pcbnew

WORK = os.environ.get("PCBWORK", "/tmp/pcbwork")
PCB = os.path.join(WORK, "NIR_TIA_DRAFT.kicad_pcb")

GRID = 0.25
TRACK_W = 0.20
POWER_W = 0.30
CLEAR = 0.2
VIA_DIA = 0.6
VIA_DRILL = 0.3
EDGE = 0.5

F_CU, B_CU = 0, 1
LAYERS = [pcbnew.F_Cu, pcbnew.B_Cu]
BLOCKED = 30000


def mm(v):
    return pcbnew.FromMM(v)


def mmv(x, y):
    return pcbnew.VECTOR2I(mm(x), mm(y))


class Grid:
    def __init__(self, x0, y0, w, h):
        self.x0, self.y0 = x0, y0
        self.nx = int(round(w / GRID))
        self.ny = int(round(h / GRID))
        size = self.nx * self.ny
        self.cu = [[0] * size for _ in range(2)]
        self.own = [[0] * size for _ in range(2)]

    def cell(self, x, y):
        return (int(round((x - self.x0) / GRID)),
                int(round((y - self.y0) / GRID)))

    def xy(self, ix, iy):
        return (self.x0 + ix * GRID, self.y0 + iy * GRID)

    def inside(self, ix, iy):
        return 0 <= ix < self.nx and 0 <= iy < self.ny

    def marks_rect(self, cx, cy, w, h, inflate):
        hw, hh = w / 2, h / 2
        ix1, iy1 = self.cell(cx - hw - inflate, cy - hh - inflate)
        ix2, iy2 = self.cell(cx + hw + inflate, cy + hh + inflate)
        for iy in range(max(0, iy1), min(self.ny, iy2 + 1)):
            for ix in range(max(0, ix1), min(self.nx, ix2 + 1)):
                px, py = self.xy(ix, iy)
                dx = max(abs(px - cx) - hw, 0.0)
                dy = max(abs(py - cy) - hh, 0.0)
                if dx * dx + dy * dy <= inflate * inflate + 1e-9:
                    yield ix, iy

    def disc(self, cx, cy, r):
        n = int(ceil(r / GRID)) + 1
        ix0, iy0 = self.cell(cx, cy)
        for iy in range(iy0 - n, iy0 + n + 1):
            for ix in range(ix0 - n, ix0 + n + 1):
                if not self.inside(ix, iy):
                    continue
                px, py = self.xy(ix, iy)
                if (px - cx) ** 2 + (py - cy) ** 2 <= r * r + 1e-9:
                    yield ix, iy


class Router:
    def __init__(self, board):
        self.b = board
        self.g = Grid(design.BOARD_X0, design.BOARD_Y0,
                      design.BOARD_W, design.BOARD_H)
        self.nets = {n: board.FindNet(n) for n in design.NETS}
        self.net_by_code = {}
        for n, ni in self.nets.items():
            if ni is not None:
                self.net_by_code[ni.GetNetCode()] = n
        self.pads = {}
        self.vias = []
        self.escapes = {}
        self.failed = []
        self.pad_rects = []   # (layer, net, x1, y1, x2, y2)
        self.pad_marks = []   # (layer, x, y, w, h, netk)
        self.segs = []        # (layer, net, (x1,y1), (x2,y2), width)

    # ------------------------------------------------------------------
    def build(self):
        g = self.g
        n_before = 0
        for fp in self.b.GetFootprints():
            fpbb = fp.GetBoundingBox(False, False)
            fx = pcbnew.ToMM((fpbb.GetLeft() + fpbb.GetRight()) / 2)
            fy = pcbnew.ToMM((fpbb.GetTop() + fpbb.GetBottom()) / 2)
            ref = fp.GetReference()
            for pad in fp.Pads():
                bb = pad.GetBoundingBox()
                x = pcbnew.ToMM((bb.GetLeft() + bb.GetRight()) / 2)
                y = pcbnew.ToMM((bb.GetTop() + bb.GetBottom()) / 2)
                w, h = pcbnew.ToMM(bb.GetWidth()), pcbnew.ToMM(bb.GetHeight())
                drill = pcbnew.ToMM(pad.GetDrillSize().x)
                netname = pad.GetNetname()
                ni = self.nets.get(netname)
                netk = (ni.GetNetCode() + 1) if ni else BLOCKED
                tht = drill > 0
                layers = [F_CU, B_CU] if tht else (
                    [F_CU] if pad.IsOnLayer(pcbnew.F_Cu) else [B_CU])
                for L in layers:
                    self.pad_marks.append((L, x, y, w, h, netk))
                    for (ix, iy) in g.marks_rect(x, y, w, h, 0.0):
                        g.cu[L][iy * g.nx + ix] = netk
                    for (ix, iy) in g.marks_rect(x, y, w, h,
                                                 CLEAR + TRACK_W / 2 + GRID * 0.25):
                        g.own[L][iy * g.nx + ix] = netk
                for L in layers:
                    self.pad_rects.append((L, netk, x - w / 2, y - h / 2,
                                           x + w / 2, y + h / 2))
                if ni is not None:
                    self.pads.setdefault(netname, []).append(dict(
                        ref=ref, num=pad.GetNumber(), x=x, y=y, w=w, h=h,
                        tht=tht, layers=layers, net=netname, ni=ni,
                        wrong_dir=(x - fx, y - fy), access=None,
                        npads=fp.GetPadCount()))

        # krawędź płytki
        for iy in range(g.ny):
            for ix in range(g.nx):
                x, y = g.xy(ix, iy)
                if (x < design.BOARD_X0 + EDGE or x > design.BOARD_X0 + design.BOARD_W - EDGE
                        or y < design.BOARD_Y0 + EDGE or y > design.BOARD_Y0 + design.BOARD_H - EDGE):
                    for L in (F_CU, B_CU):
                        if g.own[L][iy * g.nx + ix] == 0:
                            g.own[L][iy * g.nx + ix] = BLOCKED

    # ------------------------------------------------------------------
    @staticmethod
    def d_point_rect(px, py, x1, y1, x2, y2):
        dx = max(x1 - px, 0.0, px - x2)
        dy = max(y1 - py, 0.0, py - y2)
        return hypot(dx, dy)

    @staticmethod
    def d_point_seg(px, py, ax, ay, bx, by):
        vx, vy = bx - ax, by - ay
        L2 = vx * vx + vy * vy
        if L2 < 1e-12:
            return hypot(px - ax, py - ay)
        t = max(0.0, min(1.0, ((px - ax) * vx + (py - ay) * vy) / L2))
        return hypot(px - (ax + t * vx), py - (ay + t * vy))

    @staticmethod
    def d_seg_seg(a, b, c, d):
        # próbkowanie wystarcza dla krótkich odcinków siatki
        n = max(int(hypot(b[0] - a[0], b[1] - a[1]) / 0.05), 1)
        best = 1e9
        for k in range(n + 1):
            t = k / n
            px = a[0] + (b[0] - a[0]) * t
            py = a[1] + (b[1] - a[1]) * t
            best = min(best, Router.d_point_seg(px, py, c[0], c[1], d[0], d[1]))
            if best < 0.05:
                return best
        return best

    def exact_clear(self, L, p1, p2, net, width, need):
        """Czy odcinek p1-p2 (szer. width) zachowuje prześwit `need` od całej
        obcej miedzi na warstwie L? (geometria dokładna, bbox tylko jako filtr)"""
        half = width / 2
        lim = need + half
        lox, hix = min(p1[0], p2[0]) - lim, max(p1[0], p2[0]) + lim
        loy, hiy = min(p1[1], p2[1]) - lim, max(p1[1], p2[1]) + lim
        for (PL, pnet, x1, y1, x2, y2) in self.pad_rects:
            if PL != L or pnet == net:
                continue
            if x2 < lox or x1 > hix or y2 < loy or y1 > hiy:
                continue
            n = max(int(hypot(p2[0] - p1[0], p2[1] - p1[1]) / 0.05), 1)
            for k in range(n + 1):
                t = k / n
                px = p1[0] + (p2[0] - p1[0]) * t
                py = p1[1] + (p2[1] - p1[1]) * t
                if self.d_point_rect(px, py, x1, y1, x2, y2) < lim - 1e-9:
                    return False
        for (SL, snet, a, b, w) in self.segs:
            if SL != L or snet == net:
                continue
            if (max(a[0], b[0]) + lim + w / 2 < min(p1[0], p2[0]) or
                    min(a[0], b[0]) - lim - w / 2 > max(p1[0], p2[0]) or
                    max(a[1], b[1]) + lim + w / 2 < min(p1[1], p2[1]) or
                    min(a[1], b[1]) - lim - w / 2 > max(p1[1], p2[1])):
                continue
            if self.d_seg_seg(p1, p2, a, b) < lim + w / 2 - 1e-9:
                return False
        for (Vx, Vy, vnet) in self.vias:
            if vnet == net:
                continue
            if self.d_point_seg(Vx, Vy, p1[0], p1[1], p2[0], p2[1]) < \
                    lim + VIA_DIA / 2 - 1e-9:
                return False
        return True

    def rebuild(self):
        """Odtworzenie siatek cu/own z aktualnego stanu miedzi."""
        g = self.g
        size = g.nx * g.ny
        g.cu = [[0] * size for _ in range(2)]
        g.own = [[0] * size for _ in range(2)]
        for (L, x, y, w, h, netk) in self.pad_marks:
            for (ix, iy) in g.marks_rect(x, y, w, h, 0.0):
                g.cu[L][iy * g.nx + ix] = netk
            for (ix, iy) in g.marks_rect(x, y, w, h,
                                         CLEAR + TRACK_W / 2 + GRID * 0.25):
                g.own[L][iy * g.nx + ix] = netk
        for L in (F_CU, B_CU):
            for iy in range(g.ny):
                for ix in range(g.nx):
                    x, y = g.xy(ix, iy)
                    if (x < design.BOARD_X0 + EDGE or
                            x > design.BOARD_X0 + design.BOARD_W - EDGE or
                            y < design.BOARD_Y0 + EDGE or
                            y > design.BOARD_Y0 + design.BOARD_H - EDGE):
                        if g.own[L][iy * g.nx + ix] == 0:
                            g.own[L][iy * g.nx + ix] = BLOCKED
        for (SL, snet, a, b, w) in self.segs:
            n = max(int(hypot(b[0] - a[0], b[1] - a[1]) / (GRID / 2)), 1)
            for k in range(n + 1):
                t = k / n
                cx = a[0] + (b[0] - a[0]) * t
                cy = a[1] + (b[1] - a[1]) * t
                ix, iy = g.cell(cx, cy)
                if g.inside(ix, iy):
                    g.cu[SL][iy * g.nx + ix] = snet
                for (jx, jy) in g.disc(cx, cy, w / 2 + CLEAR + GRID * 0.5):
                    kk = jy * g.nx + jx
                    if g.own[SL][kk] in (0, snet):
                        g.own[SL][kk] = snet
        for (vx, vy, vnet) in self.vias:
            for L in (F_CU, B_CU):
                for (jx, jy) in g.disc(vx, vy, VIA_DIA / 2):
                    g.cu[L][jy * g.nx + jx] = vnet
                for (jx, jy) in g.disc(vx, vy, VIA_DIA / 2 + CLEAR + GRID * 0.5):
                    kk = jy * g.nx + jx
                    if g.own[L][kk] in (0, vnet):
                        g.own[L][kk] = vnet

    def rip_net(self, netname):
        """Usuwa wszystkie ślady sieci z płytki i odbudowuje siatki."""
        ni = self.nets.get(netname)
        if ni is None:
            return
        netk = ni.GetNetCode() + 1
        for t in list(self.b.GetTracks()):
            if t.GetNetname() == netname:
                self.b.Remove(t)
        self.segs = [s for s in self.segs if s[1] != netk]
        self.vias = [v for v in self.vias if v[2] != netk]
        for p in self.pads.get(netname, []):
            p["access"] = None
        self.rebuild()

    def _snap(self):
        return (list(self.segs), list(self.vias))

    def _restore(self, snap):
        for t in list(self.b.GetTracks()):
            self.b.Remove(t)
        self.segs, self.vias = [], []
        for (L, netk, a, b_, w) in snap[0]:
            name = self.net_by_code.get(netk - 1)
            ni = self.nets.get(name)
            if ni is None:
                continue
            self.add_track(ni, L, a, b_, w)
            self.segs.append((L, netk, a, b_, w))
        for (vx, vy, vnet) in snap[1]:
            name = self.net_by_code.get(vnet - 1)
            ni = self.nets.get(name)
            if ni is None:
                continue
            ix, iy = self.g.cell(vx, vy)
            self.add_via(ni, ix, iy)
        self.rebuild()

    def fix_failures(self, results, cfg, rounds=4):
        """Domknięcie nieudanych połączeń przez zrywanie blokujących sieci.
        Zmiana jest zatwierdzana tylko wtedy, gdy CAŁY zmieniony zbiór sieci
        trasuje się bez błędów — inaczej stan jest przywracany."""
        for rnd in range(rounds):
            bad = [n for n, f in results.items() if f]
            if not bad:
                return 0
            progress = False
            for name in bad:
                w, via = cfg[name]
                netk = self.nets[name].GetNetCode() + 1
                for limit in (1, 2, 3):
                    snap = self._snap()
                    blk = self.blocker_nets(name, netk, w, limit=limit)
                    if not blk:
                        break
                    for b in blk:
                        self.rip_net(b)
                    self.rip_net(name)
                    _ok, fail = self.route_net(name, w, allow_via=via)
                    allok = (fail == 0)
                    if allok:
                        for b in blk:
                            bw, bv = cfg.get(b, (TRACK_W, True))
                            self.rip_net(b)
                            _o, bf = self.route_net(b, bw, allow_via=bv)
                            if bf:
                                allok = False
                                break
                    if not allok:
                        self._restore(snap)
                        continue
                    results[name] = 0
                    for b in blk:
                        results[b] = 0
                    progress = True
                    print(f"    domknięto {name} (zrywano {blk})")
                    break
            if not progress:
                break
        return sum(results.values())

    def blocker_nets(self, netname, netk, width, limit=3):
        """Próbuje przejść miekkim A* i zwraca sieci zajmujące komórki na trasie."""
        g = self.g
        pads = [p for p in self.pads.get(netname, []) if p["access"] is not None]
        if len(pads) < 2:
            return []
        first = pads[0]
        tree = {(L, first["access"][0], first["access"][1])
                for L in first["layers"]}
        out = []
        for p in pads[1:]:
            src = {(L, p["access"][0], p["access"][1]) for L in p["layers"]}
            path = self.astar(netk, src, tree, allow_via=True, soft=1.0)
            if not path:
                continue
            for (L, ix, iy) in path:
                o = g.own[L][iy * g.nx + ix]
                if o not in (0, netk, BLOCKED):
                    nm = self.net_by_code.get(o - 1)
                    if nm:
                        out.append(nm)
            out = list(dict.fromkeys(out))[:limit]
            if out:
                break
        return out


    def copper_clear(self, L, cx, cy, r, net):
        g = self.g
        for (ix, iy) in g.disc(cx, cy, r):
            v = g.cu[L][iy * g.nx + ix]
            if v not in (0, net):
                return False
        return True

    def corridor_clear(self, L, x1, y1, x2, y2, net):
        return self.exact_clear(L, (x1, y1), (x2, y2), net, TRACK_W, CLEAR)

    def via_ok(self, ix, iy, net):
        g = self.g
        cx, cy = g.xy(ix, iy)
        for (vx, vy, vn) in self.vias:
            if hypot(vx - cx, vy - cy) < VIA_DRILL + 0.25:
                return False
        for L in (F_CU, B_CU):
            if not self.exact_clear(L, (cx, cy), (cx, cy), net, VIA_DIA, CLEAR):
                return False
            if g.own[L][iy * g.nx + ix] not in (0, net):
                return False
        return True

    # ------------------------------------------------------------------
    def astar(self, net, src, dst, allow_via=True, via_cost=6.0,
              soft=0.0):
        g = self.g
        dst = set(dst)
        if not src or not dst:
            return None
        xs, ys = [c[1] for c in dst], [c[2] for c in dst]
        bx0, bx1, by0, by1 = min(xs), max(xs), min(ys), max(ys)

        def h(ix, iy):
            dx = max(bx0 - ix, 0, ix - bx1)
            dy = max(by0 - iy, 0, iy - by1)
            return (max(dx, dy) + 0.414 * min(dx, dy)) * GRID

        openh, came, cost = [], {}, {}
        for s in src:
            cost[s] = 0.0
            heapq.heappush(openh, (h(s[1], s[2]), 0.0, s))
        DIRS = ((1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0),
                (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414))
        goal = None
        while openh:
            f, gc, cur = heapq.heappop(openh)
            if gc > cost.get(cur, 1e18) + 1e-9:
                continue
            if cur in dst:
                goal = cur
                break
            L, ix, iy = cur
            for dx, dy, w in DIRS:
                nx_, ny_ = ix + dx, iy + dy
                if not g.inside(nx_, ny_):
                    continue
                ov = g.own[L][ny_ * g.nx + nx_]
                if ov not in (0, net):
                    if soft <= 0.0 or ov == BLOCKED:
                        continue
                if dx and dy and (g.own[L][iy * g.nx + ix + dx] not in (0, net) or
                                  g.own[L][(iy + dy) * g.nx + ix] not in (0, net)):
                    if soft <= 0.0:
                        continue
                nc = gc + w * GRID + (soft * GRID if ov not in (0, net) else 0.0)
                key = (L, nx_, ny_)
                if nc < cost.get(key, 1e18) - 1e-9:
                    cost[key] = nc
                    came[key] = cur
                    heapq.heappush(openh, (nc + h(nx_, ny_), nc, key))
            if allow_via:
                oL = 1 - L
                if g.own[oL][iy * g.nx + ix] in (0, net) and self.via_ok(ix, iy, net):
                    key = (oL, ix, iy)
                    nc = gc + via_cost * GRID
                    if nc < cost.get(key, 1e18) - 1e-9:
                        cost[key] = nc
                        came[key] = cur
                        heapq.heappush(openh, (nc + h(ix, iy), nc, key))
        if goal is None:
            return None
        path = [goal]
        while path[-1] in came:
            path.append(came[path[-1]])
        path.reverse()
        return path

    def astar_exact(self, net, src, dst, width, allow_via=True,
                    max_nodes=400000):
        """A* walidujący każdy krok dokładną geometrią (bez rastra)."""
        g = self.g
        dst = set(dst)
        if not src or not dst:
            return None
        xs, ys = [c[1] for c in dst], [c[2] for c in dst]
        bx0, bx1, by0, by1 = min(xs), max(xs), min(ys), max(ys)

        def h(ix, iy):
            dx = max(bx0 - ix, 0, ix - bx1)
            dy = max(by0 - iy, 0, iy - by1)
            return (max(dx, dy) + 0.414 * min(dx, dy)) * GRID

        openh, came, cost = [], {}, {}
        for s in src:
            cost[s] = 0.0
            heapq.heappush(openh, (h(s[1], s[2]), 0.0, s))
        DIRS = ((1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0),
                (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414))
        goal = None
        expanded = 0
        while openh and expanded < max_nodes:
            f, gc, cur = heapq.heappop(openh)
            if gc > cost.get(cur, 1e18) + 1e-9:
                continue
            if cur in dst:
                goal = cur
                break
            L, ix, iy = cur
            expanded += 1
            p1 = g.xy(ix, iy)
            for dx, dy, w in DIRS:
                nx_, ny_ = ix + dx, iy + dy
                if not g.inside(nx_, ny_):
                    continue
                key = (L, nx_, ny_)
                nc = gc + w * GRID
                if nc >= cost.get(key, 1e18) - 1e-9:
                    continue
                p2 = g.xy(nx_, ny_)
                if not self.exact_clear(L, p1, p2, net, width, CLEAR):
                    continue
                cost[key] = nc
                came[key] = cur
                heapq.heappush(openh, (nc + h(nx_, ny_), nc, key))
            if allow_via:
                oL = 1 - L
                key = (oL, ix, iy)
                nc = gc + 10.0 * GRID
                if nc < cost.get(key, 1e18) - 1e-9 and self.via_ok(ix, iy, net):
                    cost[key] = nc
                    came[key] = cur
                    heapq.heappush(openh, (nc + h(ix, iy), nc, key))
        if goal is None:
            return None
        path = [goal]
        while path[-1] in came:
            path.append(came[path[-1]])
        path.reverse()
        return path

    def fine_route(self, net, width, start, goals, allow_via=True,
                   step=0.125, max_nodes=250000, reach=0.22):
        """A* na drobnej siatce (0.125 mm) z walidacją dokładną.
        start: (x, y) punkt startowy (punkt wyprowadzenia pada)
        goals: lista (x, y) punktów drzewa sieci
        Zwraca listę (layer, x, y) albo None."""
        g = self.g
        if not goals:
            return None
        x0, y0 = design.BOARD_X0, design.BOARD_Y0
        nx = int(round(design.BOARD_W / step))
        ny = int(round(design.BOARD_H / step))

        def cell(pt):
            return (int(round((pt[0] - x0) / step)),
                    int(round((pt[1] - y0) / step)))

        def xy(ix, iy):
            return (x0 + ix * step, y0 + iy * step)

        gx0 = min(p[0] for p in goals)
        gx1 = max(p[0] for p in goals)
        gy0 = min(p[1] for p in goals)
        gy1 = max(p[1] for p in goals)
        goal_set = set(cell(p) for p in goals)

        def h(ix, iy):
            x, y = xy(ix, iy)
            dx = max(gx0 - x, 0.0, x - gx1)
            dy = max(gy0 - y, 0.0, y - gy1)
            return (max(dx, dy) + 0.414 * min(dx, dy))

        si, sj = cell(start)
        openh = [(h(si, sj), 0.0, (F_CU, si, sj))]
        came, cost = {}, {(F_CU, si, sj): 0.0}
        DIRS = ((1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0),
                (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414))
        goal = None
        expanded = 0
        while openh and expanded < max_nodes:
            f, gc, cur = heapq.heappop(openh)
            if gc > cost.get(cur, 1e18) + 1e-9:
                continue
            L, ix, iy = cur
            expanded += 1
            p1 = xy(ix, iy)
            for gp in goals:
                if hypot(p1[0] - gp[0], p1[1] - gp[1]) < reach:
                    goal = cur
                    break
            if goal:
                break
            for dx, dy, w in DIRS:
                jx, jy = ix + dx, iy + dy
                if not (0 <= jx < nx and 0 <= jy < ny):
                    continue
                key = (L, jx, jy)
                nc = gc + w * step
                if nc >= cost.get(key, 1e18) - 1e-9:
                    continue
                if not self.exact_clear(L, p1, xy(jx, jy), net, width, CLEAR):
                    continue
                cost[key] = nc
                came[key] = cur
                heapq.heappush(openh, (nc + h(jx, jy), nc, key))
            if allow_via:
                oL = 1 - L
                key = (oL, ix, iy)
                nc = gc + 1.2
                if nc < cost.get(key, 1e18) - 1e-9 and self.via_ok(ix, iy, net):
                    cost[key] = nc
                    came[key] = cur
                    heapq.heappush(openh, (nc + h(ix, iy), nc, key))
        if goal is None:
            return None
        path = [goal]
        while path[-1] in came:
            path.append(came[path[-1]])
        path.reverse()
        return [(L, *xy(ix, iy)) for (L, ix, iy) in path]

    def emit_fine(self, netname, path, width):
        """Dodaje trasę z fine_route (lista (layer, x, y)) po walidacji."""
        ni = self.nets[netname]
        netk = ni.GetNetCode() + 1
        segs, vias = [], []
        i = 0
        while i < len(path) - 1:
            L, x1, y1 = path[i]
            j = i + 1
            while j + 1 < len(path) and path[j + 1][0] == L:
                ax, ay = path[i][1], path[i][2]
                bx, by = path[j][1], path[j][2]
                cx, cy = path[j + 1][1], path[j + 1][2]
                if (bx - ax) * (cy - by) == (by - ay) * (cx - bx):
                    j += 1
                else:
                    break
            L2, x2, y2 = path[j]
            if (x2, y2) != (path[i][1], path[i][2]):
                segs.append((L, (path[i][1], path[i][2]), (x2, y2)))
            i = j
        for k in range(len(path) - 1):
            if path[k][0] != path[k + 1][0]:
                L, x, y = path[k]
                vias.append((int(round((x - design.BOARD_X0) / GRID)),
                             int(round((y - design.BOARD_Y0) / GRID))))
        for (L, p1, p2) in segs:
            if not self.exact_clear(L, p1, p2, netk, width, CLEAR):
                return None
        for (ix, iy) in vias:
            if not self.via_ok(ix, iy, netk):
                return None
        cells = set()
        for (L, p1, p2) in segs:
            self.add_track(ni, L, p1, p2, width)
            self.segs.append((L, netk, p1, p2, width))
            for end in (p1, p2):
                c = self.g.cell(*end)
                cells.add((L, c[0], c[1]))
        for (ix, iy) in vias:
            self.add_via(ni, ix, iy)
            for LL in (F_CU, B_CU):
                cells.add((LL, ix, iy))
        return cells

    # ------------------------------------------------------------------
    def add_track(self, ni, L, p1, p2, width):
        t = pcbnew.PCB_TRACK(self.b)
        t.SetStart(mmv(*p1))
        t.SetEnd(mmv(*p2))
        t.SetWidth(mm(width))
        t.SetLayer(LAYERS[L])
        t.SetNet(ni)
        self.b.Add(t)
        g = self.g
        netk = ni.GetNetCode() + 1
        n = max(int(hypot(p2[0] - p1[0], p2[1] - p1[1]) / (GRID / 2)), 1)
        for k in range(n + 1):
            t_ = k / n
            cx, cy = p1[0] + (p2[0] - p1[0]) * t_, p1[1] + (p2[1] - p1[1]) * t_
            ix, iy = g.cell(cx, cy)
            if g.inside(ix, iy):
                g.cu[L][iy * g.nx + ix] = netk
            for (jx, jy) in g.disc(cx, cy, width / 2 + CLEAR + GRID * 0.5):
                k2 = jy * g.nx + jx
                if g.own[L][k2] in (0, netk):
                    g.own[L][k2] = netk

    def add_via(self, ni, ix, iy):
        g = self.g
        cx, cy = g.xy(ix, iy)
        netk = ni.GetNetCode() + 1
        self.vias.append((cx, cy, netk))
        v = pcbnew.PCB_VIA(self.b)
        v.SetPosition(mmv(cx, cy))
        v.SetWidth(mm(VIA_DIA))
        v.SetDrill(mm(VIA_DRILL))
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetNet(ni)
        self.b.Add(v)
        for L in (F_CU, B_CU):
            for (jx, jy) in g.disc(cx, cy, VIA_DIA / 2):
                g.cu[L][jy * g.nx + jx] = netk
            for (jx, jy) in g.disc(cx, cy, VIA_DIA / 2 + CLEAR + GRID * 0.5):
                k = jy * g.nx + jx
                if g.own[L][k] in (0, netk):
                    g.own[L][k] = netk

    # ------------------------------------------------------------------
    def pad_escape(self, pad, ni):
        """Wyprowadzenie pada SMD do najbliższej wolnej komórki siatki."""
        g = self.g
        netk = ni.GetNetCode() + 1
        if pad["tht"]:
            ix, iy = g.cell(pad["x"], pad["y"])
            pad["access"] = (ix, iy)
            return True
        L = F_CU if F_CU in pad["layers"] else B_CU
        dx0, dy0 = pad["wrong_dir"]
        if pad.get("npads", 8) <= 2 and (dx0 or dy0):
            # rezystor/kondensator: wyjście w bok, nie w stronę sąsiedniego pada
            dirs = [(0, 1), (0, -1), (1, 0), (-1, 0)] if abs(dx0) >= abs(dy0) \
                else [(1, 0), (-1, 0), (0, 1), (0, -1)]
        else:
            dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        # najpierw kierunek "na zewnątrz" obudowy
        if abs(dx0) >= abs(dy0) and dx0 != 0:
            dirs.sort(key=lambda d: 0 if d == ((1, 0) if dx0 > 0 else (-1, 0)) else 1)
        elif dy0 != 0:
            dirs.sort(key=lambda d: 0 if d == ((0, 1) if dy0 > 0 else (0, -1)) else 1)
        for extra in (0.35, 0.6, 0.85, 1.2, 1.6):
            for dx, dy in dirs:
                base = (pad["w"] if dx else pad["h"]) / 2
                dist = base + extra
                ax = pad["x"] + dx * dist
                ay = pad["y"] + dy * dist
                ix, iy = g.cell(ax, ay)
                if not g.inside(ix, iy):
                    continue
                sx, sy = g.xy(ix, iy)
                if g.own[L][iy * g.nx + ix] not in (0, netk):
                    continue
                if not self.corridor_clear(L, pad["x"], pad["y"], sx, sy, netk):
                    continue
                self.add_track(ni, L, (pad["x"], pad["y"]), (sx, sy), TRACK_W)
                self.segs.append((L, netk, (pad["x"], pad["y"]), (sx, sy),
                                  TRACK_W))
                pad["access"] = (ix, iy)
                self.escapes[(pad["ref"], pad["num"])] = (sx, sy)
                return True
        return False

    # ------------------------------------------------------------------
    def emit(self, netname, path, width):
        g = self.g
        ni = self.nets[netname]
        netk = ni.GetNetCode() + 1
        segs, vias = [], []
        i = 0
        while i < len(path) - 1:
            L, ix, iy = path[i]
            j = i + 1
            while j + 1 < len(path) and path[j + 1][0] == L:
                ax, ay = path[i][1], path[i][2]
                bx, by = path[j][1], path[j][2]
                cx, cy = path[j + 1][1], path[j + 1][2]
                if (bx - ax) * (cy - by) == (by - ay) * (cx - bx):
                    j += 1
                else:
                    break
            _, x2, y2 = path[j]
            if (x2, y2) != (path[i][1], path[i][2]):
                segs.append((L, g.xy(path[i][1], path[i][2]), g.xy(x2, y2)))
            i = j
        for k in range(len(path) - 1):
            if path[k][0] != path[k + 1][0]:
                L, ix, iy = path[k]
                vias.append((ix, iy))
        # walidacja dokładna
        for (L, p1, p2) in segs:
            if not self.exact_clear(L, p1, p2, netk, width, CLEAR):
                return None
        for (ix, iy) in vias:
            if not self.via_ok(ix, iy, netk):
                return None
        for (L, p1, p2) in segs:
            self.add_track(ni, L, p1, p2, width)
            self.segs.append((L, netk, p1, p2, width))
        for (ix, iy) in vias:
            self.add_via(ni, ix, iy)
        return {p for p in path}

    # ------------------------------------------------------------------
    def route_net(self, netname, width, allow_via=True, via_cost=6.0):
        g = self.g
        ni = self.nets[netname]
        netk = ni.GetNetCode() + 1
        pads = self.pads.get(netname, [])
        if len(pads) < 2:
            return 0, 0
        usable = []
        for p in pads:
            if p["access"] is None and not self.pad_escape(p, ni):
                continue
            usable.append(p)
        if len(usable) < 2:
            return 0, 0
        first = usable[0]
        tree = {(L, first["access"][0], first["access"][1])
                for L in first["layers"]}
        pending = usable[1:]
        attempts = {}
        done = fail = 0
        while pending:
            best = None
            for k, p in enumerate(pending):
                ax, ay = g.xy(*p["access"])
                d = min((ax - g.xy(c[1], c[2])[0]) ** 2 +
                        (ay - g.xy(c[1], c[2])[1]) ** 2 for c in tree)
                if best is None or d < best[0]:
                    best = (d, k)
            k = best[1]
            p = pending.pop(k)
            src = {(L, p["access"][0], p["access"][1]) for L in p["layers"]}
            if src & tree:
                tree |= src
                done += 1
                continue
            path = self.astar(netk, src, tree, allow_via=allow_via,
                              via_cost=via_cost)
            if path is None:
                path = self.astar(netk, src, tree, allow_via=allow_via,
                                  via_cost=via_cost, soft=25.0)
            if path is None:
                path = self.astar_exact(netk, src, tree, width,
                                        allow_via=allow_via)
            if path is None:
                # ostatnia szansa: drobna siatka 0.125 mm
                goals_xy = [g.xy(c[1], c[2]) for c in tree]
                fpath = self.fine_route(netk, width, g.xy(*p["access"]),
                                        goals_xy, allow_via=allow_via)
                got2 = self.emit_fine(netname, fpath, width) if fpath else None
                if got2 is not None:
                    tree |= got2
                    done += 1
                    continue
            if path is None:
                fail += 1
                self.failed.append((netname, p["ref"], p["num"]))
                continue
            got = self.emit(netname, path, width)
            if got is None:
                fail += 1
                self.failed.append((netname, p["ref"], p["num"]))
                if attempts.get((p["ref"], p["num"]), 0) < 1:
                    attempts[(p["ref"], p["num"])] = 1
                    pending.append(p)
                continue
            tree |= got
            done += 1
        return done, fail

    # ------------------------------------------------------------------
    ORDER = [
        ("SUM1", TRACK_W, False), ("SUM2", TRACK_W, False),
        ("SUM3", TRACK_W, False), ("SUM4", TRACK_W, False),
        ("FB1", TRACK_W, False), ("FB2", TRACK_W, False),
        ("FB3", TRACK_W, False), ("FB4", TRACK_W, False),
        ("VDD3V3", POWER_W, True), ("VCC5", POWER_W, True),
        ("AIN1", TRACK_W, False), ("AIN2", TRACK_W, True),
        ("AIN3", TRACK_W, True), ("AIN4", TRACK_W, True),
        ("I2C_SDA", TRACK_W, True), ("I2C_SCL", TRACK_W, True),
        ("V_BIAS", TRACK_W, True),
        ("DS18B20_DATA", TRACK_W, True), ("LID_SW", TRACK_W, True),
        ("RESET_BTN", TRACK_W, True), ("INTERLOCK_LOOP", TRACK_W, True),
        ("IL_SEG2", TRACK_W, True), ("LASER_EN", TRACK_W, True),
        ("LASER_RET", TRACK_W, True),
        ("LED1_CTRL", TRACK_W, True), ("LED1_A", TRACK_W, True),
        ("LED2_CTRL", TRACK_W, True), ("LED2_A", TRACK_W, True),
        ("LED4_CTRL", TRACK_W, True), ("LED4_A", TRACK_W, True),
        ("LED_OK", TRACK_W, True), ("LED_OK_A", TRACK_W, True),
        ("LED_BLOKADA", TRACK_W, True), ("LED_BLOKADA_A", TRACK_W, True),
    ]
    POWER = [("VDD3V3", POWER_W, True), ("VCC5", POWER_W, True)]

    def load_hints(self):
        import json
        path = os.path.join(WORK, "penalties.json")
        if not os.path.exists(path):
            return [], []
        d = json.load(open(path))
        pen = d.get("penalties", [])
        prio = d.get("priority", [])
        g = self.g
        for (net, x, y, r) in pen:
            for L in (F_CU, B_CU):
                for (ix, iy) in g.disc(x, y, r):
                    g.own[L][iy * g.nx + ix] = BLOCKED
        return pen, prio

    VARIANTS = {
        0: ["SUM1", "SUM2", "SUM3", "SUM4", "FB1", "FB2", "FB3", "FB4",
            "AIN1", "AIN2", "AIN3", "AIN4", "I2C_SDA", "I2C_SCL", "V_BIAS",
            "DS18B20_DATA", "LID_SW", "RESET_BTN", "INTERLOCK_LOOP",
            "IL_SEG2", "LASER_EN", "LASER_RET", "LED1_CTRL", "LED1_A",
            "LED2_CTRL", "LED2_A", "LED4_CTRL", "LED4_A", "LED_OK",
            "LED_OK_A", "LED_BLOKADA", "LED_BLOKADA_A", "VDD3V3", "VCC5"],
        1: ["SUM1", "SUM2", "SUM3", "SUM4", "FB1", "FB2", "FB3", "FB4",
            "VDD3V3", "VCC5", "DS18B20_DATA", "LID_SW", "RESET_BTN",
            "INTERLOCK_LOOP", "IL_SEG2", "LASER_EN", "LASER_RET",
            "AIN1", "AIN2", "AIN3", "AIN4", "I2C_SDA", "I2C_SCL",
            "V_BIAS", "LED1_CTRL", "LED1_A", "LED2_CTRL", "LED2_A",
            "LED4_CTRL", "LED4_A", "LED_OK", "LED_OK_A", "LED_BLOKADA",
            "LED_BLOKADA_A"],
        2: ["SUM1", "SUM2", "SUM3", "SUM4", "FB1", "FB2", "FB3", "FB4",
            "DS18B20_DATA", "LID_SW", "RESET_BTN", "INTERLOCK_LOOP",
            "IL_SEG2", "LASER_EN", "LASER_RET", "VDD3V3", "VCC5",
            "AIN1", "AIN2", "AIN3", "AIN4", "I2C_SDA", "I2C_SCL",
            "V_BIAS", "LED1_CTRL", "LED1_A", "LED2_CTRL", "LED2_A",
            "LED4_CTRL", "LED4_A", "LED_OK", "LED_OK_A", "LED_BLOKADA",
            "LED_BLOKADA_A"],
        3: ["SUM1", "SUM2", "SUM3", "SUM4", "FB1", "FB2", "FB3", "FB4",
            "AIN1", "AIN2", "AIN3", "AIN4", "V_BIAS", "I2C_SDA", "I2C_SCL",
            "VCC5", "VDD3V3", "DS18B20_DATA", "LID_SW", "RESET_BTN",
            "INTERLOCK_LOOP", "IL_SEG2", "LASER_EN", "LASER_RET",
            "LED1_CTRL", "LED1_A", "LED2_CTRL", "LED2_A",
            "LED4_CTRL", "LED4_A", "LED_OK", "LED_OK_A", "LED_BLOKADA",
            "LED_BLOKADA_A"],
        4: ["SUM1", "SUM2", "SUM3", "SUM4", "FB1", "FB2", "FB3", "FB4",
            "LED1_CTRL", "LED1_A", "LED2_CTRL", "LED2_A", "LED4_CTRL",
            "LED4_A", "LED_OK", "LED_OK_A", "LED_BLOKADA", "LED_BLOKADA_A",
            "LASER_EN", "LASER_RET", "INTERLOCK_LOOP", "IL_SEG2",
            "RESET_BTN", "LID_SW", "DS18B20_DATA", "AIN1", "AIN2", "AIN3",
            "AIN4", "I2C_SDA", "I2C_SCL", "V_BIAS", "VDD3V3", "VCC5"],
        5: ["SUM1", "SUM2", "SUM3", "SUM4", "FB1", "FB2", "FB3", "FB4",
            "I2C_SDA", "I2C_SCL", "AIN1", "AIN2", "AIN3", "AIN4", "V_BIAS",
            "VDD3V3", "DS18B20_DATA", "LED1_CTRL", "LED1_A", "LED2_CTRL",
            "LED2_A", "LED4_CTRL", "LED4_A", "LED_OK", "LED_OK_A",
            "LED_BLOKADA", "LED_BLOKADA_A", "LASER_EN", "LASER_RET",
            "INTERLOCK_LOOP", "IL_SEG2", "RESET_BTN", "LID_SW", "VCC5"],
    }

    VARIANTS[6] = ["SUM1", "SUM2", "SUM3", "SUM4", "FB1", "FB2", "FB3",
                   "FB4", "AIN1", "AIN2", "AIN3", "AIN4", "VDD3V3", "VCC5",
                   "DS18B20_DATA", "LID_SW", "RESET_BTN", "INTERLOCK_LOOP",
                   "IL_SEG2", "LASER_EN", "LASER_RET", "I2C_SDA", "I2C_SCL",
                   "V_BIAS", "LED1_CTRL", "LED1_A", "LED2_CTRL", "LED2_A",
                   "LED4_CTRL", "LED4_A", "LED_OK", "LED_OK_A",
                   "LED_BLOKADA", "LED_BLOKADA_A"]
    VARIANTS[7] = ["SUM1", "SUM2", "SUM3", "SUM4", "FB1", "FB2", "FB3",
                   "FB4", "AIN1", "AIN2", "AIN3", "AIN4", "I2C_SDA", "I2C_SCL",
                   "V_BIAS", "LED1_CTRL", "LED1_A", "LED2_CTRL", "LED2_A",
                   "LED4_CTRL", "LED4_A", "LED_OK", "LED_OK_A",
                   "LED_BLOKADA", "LED_BLOKADA_A", "LASER_EN", "LASER_RET",
                   "INTERLOCK_LOOP", "IL_SEG2", "RESET_BTN", "LID_SW",
                   "DS18B20_DATA", "VDD3V3", "VCC5"]

    def run(self):
        self.build()
        pen, prio = self.load_hints()
        if pen:
            print(f"  (kar: {len(pen)})")
        order = list(self.ORDER)
        if prio:
            head = [o for o in order if o[0].startswith(("SUM", "FB"))]
            rest = [o for o in order if not o[0].startswith(("SUM", "FB"))]
            rest.sort(key=lambda o: (prio.index(o[0]) if o[0] in prio
                                     else len(prio)))
            order = head + rest
        cfg = {n: (w, v) for n, w, v in order}
        variant = int(os.environ.get("ORDER_VARIANT", "-1"))
        if variant in self.VARIANTS:
            seq = self.VARIANTS[variant]
            order = [o for n in seq for o in order if o[0] == n]
        ok_sum = fail_sum = 0
        fails = {}
        for name, w, via in order:
            ok, fail = self.route_net(name, w, allow_via=via)
            ok_sum += ok
            fail_sum += fail
            fails[name] = fail
        self.fix_failures(fails, cfg, rounds=int(os.environ.get("FIX_ROUNDS", "3")))
        for rnd in range(1, 0):
            bad = [n for n, f in fails.items() if f]
            if not bad:
                break
            print(f"  RIP-UP runda {rnd}: {bad}")
            for name in bad:
                w, via = cfg[name]
                netk = self.nets[name].GetNetCode() + 1
                blk = self.blocker_nets(name, netk, w)
                for b in blk:
                    self.rip_net(b)
                self.rip_net(name)
                ok, fail = self.route_net(name, w, allow_via=via)
                fails[name] = fail
                for b in blk:
                    bw, bv = cfg.get(b, (TRACK_W, True))
                    self.rip_net(b)
                    _ok, _fail = self.route_net(b, bw, allow_via=bv)
                    if _fail or b not in fails:
                        fails[b] = _fail
                print(f"    {name}: ok:{ok} fail:{fail} (zrywano: {blk})")
            ok_sum = sum(1 for _ in [])
        # nieudane sieci zostawiamy bez miedzi — dokończy je freerouting
        for nm, f in fails.items():
            if f:
                self.rip_net(nm)
        total_fail = sum(fails.values())
        print(f"RAZEM połączeń nieudanych: {total_fail}")
        return total_fail


def main():
    b = pcbnew.LoadBoard(PCB)
    r = Router(b)
    fails = r.run()
    pcbnew.SaveBoard(PCB, b)
    print("zapisano", PCB)
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
