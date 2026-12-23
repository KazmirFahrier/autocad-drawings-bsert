#!/usr/bin/env python3
"""Drafting check for the DXF sheets: connection gaps, loose ends, lines through text, text overlaps.

Everything is measured on the plotted sheet, in paper inches from the lower-left corner of the
36 x 24 in border. Text extents use the Arial glyph outlines with AutoCAD's rules for TrueType
text (the TEXT height is the cap height, the width factor scales the advances). Checked against the
AutoCAD 2027 plots of this set on four strings: within 0.007 in vertically and 0.025 in horizontally,
long strings plotting slightly narrower than modelled.

Checks
  GAP      an open end of a power, device or riser line stops short of the line or box it meets
  PARALLEL a conductor runs close beside an equipment box with no connector joining them
  LOOSE    an open end of a power line meets no electrical line or box at all (may be a leader)
  CROSS    a line or box edge runs through a text string
  OVERLAP  two text strings overlap
  EDGE     a text string runs outside the box it sits in, or past the drawing border
  TIGHT    text ink comes within 0.02 in of a line without crossing it (advisory)

Usage: check_drafting.py [dxf_dir] [--json out.json] [--strict]
--strict exits 1 when any GAP, PARALLEL, CROSS, OVERLAP or EDGE finding remains (LOOSE and TIGHT are advisory).
"""
import json
import math
import re
import sys
from pathlib import Path

import ezdxf
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONT_DIRS = [Path("/System/Library/Fonts/Supplemental"), Path("/Library/Fonts"),
             Path("C:/Windows/Fonts"), Path.home() / "Library/Fonts"]
FONT_FILES = {"ETXT": ["Arial.ttf", "arial.ttf"], "ETXT-B": ["Arial Bold.ttf", "arialbd.ttf"]}

# layers whose open line ends are meant to land on something
CONNECT = {c + w for c in ("E-POWR-NORM", "E-POWR-EMER", "E-POWR-LRSB", "E-POWR-OPSB") for w in ("", "-MAIN", "-BUSS")} | \
          {"E-POWR-FA", "E-POWR-LINE", "E-POWR-FEED", "E-GRND"}
# layers that count as a valid landing for a power line (equipment, boxes, other conductors)
SHEET_FRAME = {"G-TTLB", "G-TTLB-BORD", "G-TTLB-TRIM"}
LANDING_EXCLUDE = {"A-FLOR-STRS", "A-FLOR-LEVL", "A-ANNO-DIMS", "A-WALL", "A-WALL-EXTR", "A-WALL-INTR",
                   "A-ROOM-ZONE"} | SHEET_FRAME

JOIN_TOL = 0.004      # in, ends closer than this (after line widths) are joined
NEAR = 0.35           # in, a miss closer than this is reported as a GAP
PARALLEL_MAX = 0.45   # in, a conductor this close beside equipment should be joined to it
TIGHT = 0.02          # in, text ink closer than this to a line reads as touching it
SHRINK = 0.004        # in, text ink box shrink before the crossing and overlap tests
BORDER = (0.25, 0.25, 30.75, 23.75)   # inner border and title block edge, paper inches


# ---------------------------------------------------------------- fonts
class Font:
    def __init__(self, path):
        t = TTFont(str(path))
        self.upm = t["head"].unitsPerEm
        self.cap = t["OS/2"].sCapHeight
        self.cmap = t.getBestCmap()
        self.hmtx = t["hmtx"]
        self.glyf = t["glyf"]
        self.fallback = self.cmap[ord("x")]

    def ink(self, s):
        """Ink of s at cap height 1, width factor 1: (x0, y0, x1, y1, advance, glyph boxes)."""
        pen, x0, y0, x1, y1, boxes = 0.0, 1e9, 1e9, -1e9, -1e9, []
        k = 1.0 / self.cap
        for ch in s:
            g = self.cmap.get(ord(ch), self.fallback)
            adv = self.hmtx[g][0]
            gl = self.glyf[g]
            if getattr(gl, "numberOfContours", 0):
                x0, x1 = min(x0, pen + gl.xMin), max(x1, pen + gl.xMax)
                y0, y1 = min(y0, gl.yMin), max(y1, gl.yMax)
                boxes.append(((pen + gl.xMin) * k, gl.yMin * k, (pen + gl.xMax) * k, gl.yMax * k))
            pen += adv
        if x0 > x1:
            x0 = x1 = y0 = y1 = 0.0
        return x0 * k, y0 * k, x1 * k, y1 * k, pen * k, boxes


def load_fonts():
    fonts = {}
    for style, names in FONT_FILES.items():
        for d in FONT_DIRS:
            hit = next((d / n for n in names if (d / n).exists()), None)
            if hit:
                fonts[style] = Font(hit)
                break
        else:
            raise SystemExit(f"font for {style} not found ({names})")
    return fonts


# ---------------------------------------------------------------- geometry
def seg_point_dist(p, a, b):
    ax, ay = a; bx, by = b; px, py = p
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L))
    qx, qy = ax + t * dx, ay + t * dy
    return math.hypot(px - qx, py - qy)


def seg_hits_rect(a, b, r):
    """Liang-Barsky: does segment a-b enter the open rectangle r = (x0, y0, x1, y1)?"""
    x0, y0, x1, y1 = r
    if x0 >= x1 or y0 >= y1:
        return False
    (ax, ay), (bx, by) = a, b
    dx, dy = bx - ax, by - ay
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, ax - x0), (dx, x1 - ax), (-dy, ay - y0), (dy, y1 - ay)):
        if p == 0:
            if q <= 0:
                return False
        else:
            t = q / p
            if p < 0:
                t0 = max(t0, t)
            else:
                t1 = min(t1, t)
            if t0 >= t1:
                return False
    return True


def rect_overlap(r, q):
    return min(r[2], q[2]) - max(r[0], q[0]) > 0 and min(r[3], q[3]) - max(r[1], q[1]) > 0


def grow(r, d):
    return (r[0] - d, r[1] - d, r[2] + d, r[3] + d)


def circle_hits_rect(c, rad, r):
    cx, cy = c
    nx, ny = min(max(cx, r[0]), r[2]), min(max(cy, r[1]), r[3])
    near = math.hypot(cx - nx, cy - ny)
    far = max(math.hypot(cx - x, cy - y) for x in (r[0], r[2]) for y in (r[1], r[3]))
    return near < rad < far


# ---------------------------------------------------------------- sheet model
def figure_params():
    """k (model units per figure px) and image height for each sheet, read from src/sheets.py."""
    src = (ROOT / "src" / "sheets.py").read_text()
    out = {}
    for block in re.split(r"\ndef ", src)[1:]:
        m = re.search(r'Sheet\("(E-\d+)",[^\n]*?,\s*([^,]+?),\s*(\d+),\s*\n', block) or \
            re.search(r'Sheet\("(E-\d+)",.*?,\s*([0-9./ a-z]+?),\s*(\d+),', block, re.S)
        h = re.search(r"set_image_height\((\d+)\)", block)
        ppf = re.search(r"ppf = ([\d.]+)", block)
        if m and h:
            env = {"ppf": float(ppf.group(1))} if ppf else {}
            out[m.group(1)] = (eval(m.group(2), {}, env), int(h.group(1)))
    return out


class SheetGeo:
    def __init__(self, path, fonts, fig):
        self.path = Path(path)
        doc = ezdxf.readfile(path)
        msp = doc.modelspace()
        self.s = 2.0 * doc.header.get("$LTSCALE", 0.5)
        lay_lw = {l.dxf.name: l.dxf.lineweight for l in doc.layers}
        border = [e for e in msp.query("LWPOLYLINE") if e.dxf.layer in SHEET_FRAME]
        xs = [p[0] for e in border for p in e.get_points("xy")]
        ys = [p[1] for e in border for p in e.get_points("xy")]
        self.ox, self.oy = min(xs), min(ys)
        self.number = None
        self.elems, self.segs, self.circles, self.texts, self.rects = [], [], [], [], []
        for e in msp:
            t = e.dxftype()
            lay = e.dxf.layer
            lw = e.dxf.get("lineweight", -1)
            if lw is None or lw < 0:
                lw = lay_lw.get(lay, 25)
            w = max(lw, 0) / 100.0 / 25.4
            if t == "LINE":
                pts = [self.Pp(e.dxf.start), self.Pp(e.dxf.end)]
                self.add_elem(lay, w, pts, False)
            elif t == "LWPOLYLINE":
                pts = [self.Pp(p) for p in e.get_points("xy")]
                self.add_elem(lay, w, pts, bool(e.closed))
                if e.closed and len(pts) == 4:
                    xs_, ys_ = [p[0] for p in pts], [p[1] for p in pts]
                    self.rects.append({"layer": lay, "r": (min(xs_), min(ys_), max(xs_), max(ys_)),
                                       "elem": len(self.elems) - 1})
            elif t == "CIRCLE":
                self.circles.append({"layer": lay, "c": self.Pp(e.dxf.center), "r": e.dxf.radius / self.s,
                                     "w": w, "elem": len(self.elems)})
                self.elems.append({"layer": lay, "w": w, "pts": [], "closed": True, "kind": "circle"})
            elif t == "TEXT":
                self.texts.append(self.text_box(e, fonts))
        self.number = next((x["s"] for x in self.texts if re.fullmatch(r"E-\d{3}", x["s"])), self.path.stem[:5])
        self.k, self.img_h = fig.get(self.number, (None, None))

    def Pp(self, v):
        return ((v[0] - self.ox) / self.s, (v[1] - self.oy) / self.s)

    def fig_px(self, p):
        """paper inches -> the figure pixel coordinates used in src/sheets.py (approximate origin)."""
        if not self.k:
            return None
        # model = paper * s + origin; figure px = model / k, y flipped
        mx, my = p[0] * self.s + self.ox, p[1] * self.s + self.oy
        return (round(mx / self.k), round(self.img_h - my / self.k))

    def add_elem(self, lay, w, pts, closed):
        i = len(self.elems)
        self.elems.append({"layer": lay, "w": w, "pts": pts, "closed": closed,
                           "kind": "box" if closed else ("line" if len(pts) == 2 else "pline")})
        n = len(pts)
        rng = range(n) if closed else range(n - 1)
        for j in rng:
            self.segs.append({"a": pts[j], "b": pts[(j + 1) % n], "layer": lay, "w": w, "elem": i})

    def text_box(self, e, fonts):
        s = e.dxf.text
        h = e.dxf.height / self.s
        wf = e.dxf.get("width", 1.0) or 1.0
        f = fonts.get(e.dxf.get("style", "ETXT"), fonts["ETXT"])
        x0, y0, x1, y1, adv, gboxes = f.ink(s)
        x0, x1, adv = x0 * h * wf, x1 * h * wf, adv * h * wf
        y0, y1 = y0 * h, y1 * h
        gboxes = [(a * h * wf, b * h, c * h * wf, d * h) for a, b, c, d in gboxes]
        ha, va = e.dxf.get("halign", 0), e.dxf.get("valign", 0)
        if ha == 0 and va == 0:
            ax, ay = self.Pp(e.dxf.insert)
        else:
            ax, ay = self.Pp(e.dxf.align_point)
        # local frame: baseline-left origin at (0, 0); alignment point offset
        dx = {0: 0.0, 1: adv / 2, 2: adv}.get(ha, 0.0)
        dy = {0: 0.0, 1: 0.0, 2: h / 2, 3: h}.get(va, 0.0)
        if va == 1:  # bottom of descenders
            dy = y0
        rot = round(e.dxf.get("rotation", 0.0)) % 360

        def place(lx0, ly0, lx1, ly1):
            lx0, ly0, lx1, ly1 = lx0 - dx, ly0 - dy, lx1 - dx, ly1 - dy
            if rot == 90:
                return (ax - ly1, ay + lx0, ax - ly0, ay + lx1)
            if rot == 270:
                return (ax + ly0, ay - lx1, ax + ly1, ay - lx0)
            return (ax + lx0, ay + ly0, ax + lx1, ay + ly1)

        return {"s": s, "r": place(x0, y0, x1, y1), "glyphs": [place(*q) for q in gboxes],
                "layer": e.dxf.layer, "h": h, "at": (ax, ay)}


# ---------------------------------------------------------------- checks
def check(g):
    out = []

    def add(kind, where, msg, **kw):
        d = {"sheet": g.number, "kind": kind, "at_in": [round(where[0], 3), round(where[1], 3)],
             "fig_px": g.fig_px(where), "msg": msg}
        d.update(kw)
        out.append(d)

    def near_text(p, maxd=1.2):
        best = None
        for t in g.texts:
            r = t["r"]
            cx, cy = min(max(p[0], r[0]), r[2]), min(max(p[1], r[1]), r[3])
            d = math.hypot(p[0] - cx, p[1] - cy)
            if d < maxd and (best is None or d < best[0]):
                best = (d, t["s"])
        return best[1] if best else None

    def crosses(a, b, c, d):
        """proper intersection of segments a-b and c-d (not at a shared end)"""
        def orient(p, q, r):
            return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
        o1, o2, o3, o4 = orient(a, b, c), orient(a, b, d), orient(c, d, a), orient(c, d, b)
        return o1 * o2 < 0 and o3 * o4 < 0

    def is_tick(i, el):
        """a short diagonal line crossing another conductor: a breaker or tick symbol"""
        if len(el["pts"]) != 2:
            return False
        a, b = el["pts"]
        dx, dy = abs(b[0] - a[0]), abs(b[1] - a[1])
        if dx < 0.05 or dy < 0.05 or math.hypot(dx, dy) > 1.0:
            return False
        return any(sg["elem"] != i and sg["layer"] in CONNECT and crosses(a, b, sg["a"], sg["b"]) for sg in g.segs)

    def is_bracket(el):
        p = el["pts"]
        if len(p) != 4:
            return False
        v = [(p[j + 1][0] - p[j][0], p[j + 1][1] - p[j][1]) for j in range(3)]
        par = abs(v[0][0] * v[2][1] - v[0][1] * v[2][0]) < 1e-9
        perp = abs(v[0][0] * v[1][0] + v[0][1] * v[1][1]) < 1e-9
        return par and perp and (v[0][0] * v[2][0] + v[0][1] * v[2][1]) < 0

    def landed_by_overshoot(i, end, prev):
        """the last segment runs through a landing line or circle within NEAR of the end"""
        for sg in g.segs:
            if sg["elem"] == i or sg["layer"] in LANDING_EXCLUDE:
                continue
            if crosses(prev, end, sg["a"], sg["b"]) and seg_point_dist(end, sg["a"], sg["b"]) <= NEAR:
                return True
        for c in g.circles:
            if math.hypot(end[0] - c["c"][0], end[1] - c["c"][1]) < c["r"]:
                return True
        return False

    # GAP / LOOSE: open ends of power lines
    for i, el in enumerate(g.elems):
        if el["closed"] or el["layer"] not in CONNECT or len(el["pts"]) < 2:
            continue
        if is_tick(i, el) or is_bracket(el):
            continue
        for end, prev in ((el["pts"][0], el["pts"][1]), (el["pts"][-1], el["pts"][-2])):
            if landed_by_overshoot(i, end, prev):
                continue
            best = None
            for sg in g.segs:
                if sg["elem"] == i or sg["layer"] in LANDING_EXCLUDE:
                    continue
                d = seg_point_dist(end, sg["a"], sg["b"])
                if best is None or d < best[0]:
                    best = (d, sg)
            for c in g.circles:
                d = abs(math.hypot(end[0] - c["c"][0], end[1] - c["c"][1]) - c["r"])
                if best is None or d < best[0]:
                    best = (d, {"layer": c["layer"], "w": c["w"], "elem": c["elem"]})
            if best is None:
                continue
            d, sg = best
            gap = d - sg["w"] / 2 - el["w"] / 2
            target = g.elems[sg["elem"]]["kind"]
            if gap <= JOIN_TOL:
                continue
            if d <= NEAR:
                add("GAP", end, f"{el['layer']} {el['kind']} ends {gap:.3f} in short of a {sg['layer']} {target}",
                    gap_in=round(gap, 3), near_text=near_text(end))
            else:
                # is the end crossing into something non-electrical (floor line, wall)? still loose
                add("LOOSE", end, f"{el['layer']} {el['kind']} end lands on nothing electrical "
                    f"(nearest {sg['layer']} {target} {d:.2f} in away)", near_text=near_text(end))

    # PARALLEL: a conductor runs alongside a box edge, close, with nothing joining the two
    def touches_box(el, r):
        edges = [((r[0], r[1]), (r[2], r[1])), ((r[2], r[1]), (r[2], r[3])),
                 ((r[2], r[3]), (r[0], r[3])), ((r[0], r[3]), (r[0], r[1]))]
        return any(seg_point_dist(p, e0, e1) <= JOIN_TOL + el["w"] for p in el["pts"] for e0, e1 in edges)

    def between(r2, horiz, a, c, lo, hi):
        if horiz:
            ylo, yhi = sorted((a[1], c[1]))
            return (ylo < r2[1] < yhi or ylo < r2[3] < yhi) and r2[0] < hi and r2[2] > lo
        xlo, xhi = sorted((a[0], c[0]))
        return (xlo < r2[0] < xhi or xlo < r2[2] < xhi) and r2[1] < hi and r2[3] > lo

    def contains_box(q):
        r = q["r"]
        return any(o is not q and r[0] <= o["r"][0] and r[1] <= o["r"][1] and o["r"][2] <= r[2] and o["r"][3] <= r[3]
                   for o in g.rects)

    for q in g.rects:
        if q["layer"] not in CONNECT or contains_box(q):   # a room or zone outline, not equipment
            continue
        x0, y0, x1, y1 = q["r"]
        edges = [("bottom", (x0, y0), (x1, y0)), ("top", (x0, y1), (x1, y1)),
                 ("left", (x0, y0), (x0, y1)), ("right", (x1, y0), (x1, y1))]
        for name, a, b in edges:
            horiz = a[1] == b[1]
            for sg in g.segs:
                if sg["layer"] not in CONNECT or sg["elem"] == q["elem"] or g.elems[sg["elem"]]["closed"]:
                    continue
                c, d = sg["a"], sg["b"]
                # the conductor must sit outside this edge and must not already touch the box
                outside = {"bottom": c[1] < y0, "top": c[1] > y1, "left": c[0] < x0, "right": c[0] > x1}[name]
                if not outside or touches_box(g.elems[sg["elem"]], q["r"]):
                    continue
                if horiz and abs(c[1] - d[1]) < 1e-9:
                    sep = abs(c[1] - a[1])
                    lo, hi = max(min(c[0], d[0]), a[0]), min(max(c[0], d[0]), b[0])
                elif not horiz and abs(c[0] - d[0]) < 1e-9:
                    sep = abs(c[0] - a[0])
                    lo, hi = max(min(c[1], d[1]), a[1]), min(max(c[1], d[1]), b[1])
                else:
                    continue
                if not (0.02 < sep <= PARALLEL_MAX and hi - lo > 0.5):
                    continue
                # another box between the edge and the conductor means they are not neighbours
                if any(between(q2["r"], horiz, a, c, lo, hi) for q2 in g.rects if q2 is not q):
                    continue
                joined = False
                for k2 in g.segs:
                    if k2["layer"] not in CONNECT or k2["elem"] in (q["elem"], sg["elem"]):
                        continue
                    e1, e2 = k2["a"], k2["b"]
                    on_box = min(seg_point_dist(e1, a, b), seg_point_dist(e2, a, b)) <= JOIN_TOL + k2["w"]
                    on_line = min(seg_point_dist(e1, c, d), seg_point_dist(e2, c, d)) <= JOIN_TOL + k2["w"]
                    if on_box and on_line:
                        joined = True
                        break
                if not joined:
                    mid = ((lo + hi) / 2, (a[1] + c[1]) / 2) if horiz else ((a[0] + c[0]) / 2, (lo + hi) / 2)
                    add("PARALLEL", mid, f"{sg['layer']} line runs {sep:.2f} in from the {name} edge of a "
                        f"{q['layer']} box with no connector between them", near_text=near_text(mid))

    # CROSS: segments and circles through text
    for t in g.texts:
        r = grow(t["r"], -SHRINK)
        for sg in g.segs:
            if seg_hits_rect(sg["a"], sg["b"], grow(r, sg["w"] / 2)):
                el = g.elems[sg["elem"]]
                mid = ((max(r[0], min(sg["a"][0], sg["b"][0])) + min(r[2], max(sg["a"][0], sg["b"][0]))) / 2,
                       (max(r[1], min(sg["a"][1], sg["b"][1])) + min(r[3], max(sg["a"][1], sg["b"][1]))) / 2)
                add("CROSS", mid, f"{sg['layer']} {el['kind']} runs through text", text=t["s"])
        for c in g.circles:
            if circle_hits_rect(c["c"], c["r"], r):
                add("CROSS", c["c"], f"{c['layer']} circle runs through text", text=t["s"])

    # TIGHT: text ink that does not cross a line but nearly touches it (advisory)
    for t in g.texts:
        r = t["r"]
        if t["layer"] == "G-TTLB-TEXT":
            continue
        for sg in g.segs:
            if seg_hits_rect(sg["a"], sg["b"], grow(grow(r, -SHRINK), sg["w"] / 2)):
                continue          # a crossing, reported above
            if seg_hits_rect(sg["a"], sg["b"], grow(r, sg["w"] / 2 + TIGHT)):
                el = g.elems[sg["elem"]]
                p = ((max(r[0], min(sg["a"][0], sg["b"][0])) + min(r[2], max(sg["a"][0], sg["b"][0]))) / 2,
                     (max(r[1], min(sg["a"][1], sg["b"][1])) + min(r[3], max(sg["a"][1], sg["b"][1]))) / 2)
                add("TIGHT", p, f"text nearly touches a {sg['layer']} {el['kind']}", text=t["s"])

    # OVERLAP: text on text
    T = g.texts
    for i in range(len(T)):
        for j in range(i + 1, len(T)):
            if rect_overlap(grow(T[i]["r"], -SHRINK), grow(T[j]["r"], -SHRINK)) and any(
                    rect_overlap(grow(p, -SHRINK / 2), grow(q, -SHRINK / 2)) for p in T[i]["glyphs"] for q in T[j]["glyphs"]):
                r = T[i]["r"]
                add("OVERLAP", ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2), "text overlaps text",
                    text=T[i]["s"], other=T[j]["s"])

    # EDGE: text outside its box, or past the border / into the title block
    for t in g.texts:
        r = t["r"]
        cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
        if t["layer"] != "G-TTLB-TEXT":
            b = BORDER
            if r[0] < b[0] or r[1] < b[1] or r[2] > b[2] or r[3] > b[3]:
                add("EDGE", (cx, cy), "text runs past the drawing border or into the title block", text=t["s"])
        inside = [q for q in g.rects if q["r"][0] < cx < q["r"][2] and q["r"][1] < cy < q["r"][3]
                  and q["layer"] not in SHEET_FRAME]
        if not inside:
            continue
        q = min(inside, key=lambda q: (q["r"][2] - q["r"][0]) * (q["r"][3] - q["r"][1]))
        w = g.elems[q["elem"]]["w"]
        qr = grow(q["r"], -w / 2)
        if r[0] < qr[0] or r[1] < qr[1] or r[2] > qr[2] or r[3] > qr[3]:
            add("EDGE", (cx, cy), f"text runs outside its {q['layer']} box", text=t["s"])
    return out


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    src = Path(args[0]) if args else ROOT / "dxf"
    jpath = argv[argv.index("--json") + 1] if "--json" in argv else None
    if jpath in args:
        args.remove(jpath)
    fonts = load_fonts()
    fig = figure_params()
    allf = []
    for f in sorted(src.glob("E-*.dxf")):
        g = SheetGeo(f, fonts, fig)
        fs = check(g)
        # one CROSS per (text, layer); keep the report readable
        seen, uniq = set(), []
        for x in fs:
            key = (x["kind"], x.get("text"), x["msg"], x.get("other"), tuple(x["at_in"]) if x["kind"] in ("GAP", "LOOSE") else None)
            if key in seen:
                continue
            seen.add(key)
            uniq.append(x)
        allf += uniq
        counts = {k: sum(1 for x in uniq if x["kind"] == k) for k in ("GAP", "PARALLEL", "CROSS", "OVERLAP", "EDGE", "LOOSE", "TIGHT")}
        print(f"{g.number}  " + "  ".join(f"{k} {v}" for k, v in counts.items()))
        for x in uniq:
            extra = "".join(f" | {k}: {x[k]}" for k in ("text", "other", "near_text") if x.get(k))
            print(f"   {x['kind']:7s} at {x['at_in'][0]:6.2f},{x['at_in'][1]:6.2f} in  fig {x['fig_px']}  {x['msg']}{extra}")
    if jpath:
        Path(jpath).write_text(json.dumps(allf, indent=1, ensure_ascii=False))
    hard = [x for x in allf if x["kind"] in ("GAP", "PARALLEL", "CROSS", "OVERLAP", "EDGE")]
    print(f"RESULT: {len(hard)} findings to review; advisory: {sum(1 for x in allf if x['kind'] == 'LOOSE')} loose ends, "
          f"{sum(1 for x in allf if x['kind'] == 'TIGHT')} tight text clearances")
    if "--strict" in argv and hard:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
