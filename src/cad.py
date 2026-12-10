"""Shared CAD helpers: layers, a pixel-to-model transform, primitives, title block.

Every sheet is described in the pixel coordinates of the matching manuscript
figure (as rendered at 2400 px wide and read off the image), then mapped to
model space.  Diagrams map to paper inches (scale 1:1 on an ARCH D sheet);
plans map to real inches, so they measure true in AutoCAD.
"""
import ezdxf
from ezdxf.enums import TextEntityAlignment as TA

SHEET_W, SHEET_H = 36.0, 24.0          # ARCH D, inches
TB_W = 5.0                              # title block strip on the right
MARGIN = 0.5

# name: (ACI colour, linetype, lineweight in 1/100 mm)
LAYERS = {
    "E-POWR-NORM":   (5, "CONTINUOUS", 50),   # normal power, blue
    "E-POWR-EMER":   (1, "CONTINUOUS", 50),   # Art. 700 / generator, red
    "E-POWR-LRSB":   (40, "CONTINUOUS", 50),  # Art. 701, olive/orange
    "E-POWR-OPSB":   (94, "CONTINUOUS", 50),  # Art. 702, green
    "E-POWR-FA":     (1, "DASHED", 35),       # fire alarm line-side source
    "E-POWR-LINE":   (5, "DASHED", 35),       # normal source to ATS, dashed
    "E-GRND":        (94, "DASHED", 35),      # grounding electrode ring
    "E-DEVC":        (5, "CONTINUOUS", 25),   # devices, receptacles, panels
    "E-LITE":        (5, "CONTINUOUS", 25),
    "E-LITE-EMER":   (1, "CONTINUOUS", 25),
    "E-FIRE":        (1, "CONTINUOUS", 25),
    "E-ANNO-TEXT":   (7, "CONTINUOUS", 18),
    "E-ANNO-NOTE":   (8, "CONTINUOUS", 18),
    "E-ANNO-TABL":   (7, "CONTINUOUS", 18),
    "A-WALL":        (7, "CONTINUOUS", 50),
    "A-WALL-INTR":   (7, "CONTINUOUS", 30),
    "A-AREA-IDEN":   (8, "CONTINUOUS", 18),
    "A-FLOR-STRS":   (8, "CONTINUOUS", 13),
    "A-ANNO-DIMS":   (8, "CONTINUOUS", 18),
    "A-ROOM-ZONE":   (8, "DASHED2", 25),
    "G-TTLB":        (7, "CONTINUOUS", 50),
    "G-TTLB-TEXT":   (7, "CONTINUOUS", 18),
}


class Sheet:
    def __init__(self, number, title, scale_label, unit_per_px, paper_scale,
                 subtitle=""):
        """unit_per_px: model units per figure pixel.
        paper_scale: model units per paper inch (1 for diagrams, 48 for 1/4"=1'-0")."""
        self.doc = ezdxf.new("R2018", setup=True)
        self.doc.header["$INSUNITS"] = 1        # inches
        self.doc.header["$MEASUREMENT"] = 0
        self.doc.header["$LTSCALE"] = 0.5 * paper_scale
        self.doc.header["$PSLTSCALE"] = 1
        self.doc.styles.add("ETXT", font="arial.ttf", dxfattribs={"width": 0.82})
        self.doc.styles.add("ETXT-B", font="arialbd.ttf", dxfattribs={"width": 0.82})
        known = {l.dxf.name.upper() for l in self.doc.linetypes}
        for name, (col, lt, lw) in LAYERS.items():
            assert lt.upper() in known, f"linetype {lt} not defined"
            self.doc.layers.add(name, color=col, linetype=lt, lineweight=lw)
        self.msp = self.doc.modelspace()
        self.k = unit_per_px
        self.s = paper_scale
        self.number, self.title, self.scale_label, self.subtitle = number, title, scale_label, subtitle
        self.bb = [1e18, 1e18, -1e18, -1e18]
        self.img_h = None

    # ---- transform -------------------------------------------------------
    def set_image_height(self, h):
        self.img_h = h

    def P(self, px, py):
        x, y = px * self.k, (self.img_h - py) * self.k
        b = self.bb
        b[0], b[1], b[2], b[3] = min(b[0], x), min(b[1], y), max(b[2], x), max(b[3], y)
        return (x, y)

    # ---- primitives (pixel coordinates) ----------------------------------
    def line(self, x0, y0, x1, y1, layer, lw=None):
        a = {"layer": layer}
        if lw is not None:
            a["lineweight"] = lw
        self.msp.add_line(self.P(x0, y0), self.P(x1, y1), dxfattribs=a)

    def pline(self, pts, layer, closed=False, lw=None):
        a = {"layer": layer}
        if lw is not None:
            a["lineweight"] = lw
        self.msp.add_lwpolyline([self.P(*p) for p in pts], close=closed, dxfattribs=a)

    def box(self, x0, y0, x1, y1, layer, lw=None, fill=None):
        self.pline([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], layer, closed=True, lw=lw)
        if fill is not None:
            h = self.msp.add_hatch(color=fill, dxfattribs={"layer": layer})
            h.paths.add_polyline_path([self.P(x0, y0), self.P(x1, y0), self.P(x1, y1), self.P(x0, y1)])

    def circle(self, cx, cy, r_px, layer):
        self.msp.add_circle(self.P(cx, cy), r_px * self.k, dxfattribs={"layer": layer})

    def dot(self, cx, cy, r_px, layer):
        """Filled junction dot: a closed two-arc polyline with width, as AutoCAD's DONUT draws it."""
        r = r_px * self.k
        x, y = self.P(cx, cy)
        self.msp.add_lwpolyline([(x - r / 2, y, 1), (x + r / 2, y, 1)], format="xyb", close=True,
                                dxfattribs={"layer": layer, "const_width": r})

    def text(self, s, x, y, h_px, layer="E-ANNO-TEXT", align="MC", bold=False, rot=0, color=None):
        amap = {"MC": TA.MIDDLE_CENTER, "ML": TA.MIDDLE_LEFT, "MR": TA.MIDDLE_RIGHT,
                "BL": TA.BOTTOM_LEFT, "BC": TA.BOTTOM_CENTER}
        a = {"layer": layer, "height": h_px * self.k, "style": "ETXT-B" if bold else "ETXT",
             "rotation": rot, "width": 0.82}
        if color is not None:
            a["color"] = color
        t = self.msp.add_text(s, dxfattribs=a)
        t.set_placement(self.P(x, y), align=amap[align])
        return t

    def lines(self, rows, x, y0, dy, h_px, layer="E-ANNO-TEXT", align="ML", bold=False, color=None):
        for i, s in enumerate(rows):
            self.text(s, x, y0 + i * dy, h_px, layer, align, bold, color=color)

    def breaker(self, x, y, layer):
        """Circuit breaker tick on a vertical conductor (slash, as in the figures)."""
        self.line(x - 25, y - 25, x + 25, y + 22, layer)

    # ---- symbols ---------------------------------------------------------
    def receptacle(self, cx, cy, r, layer="E-DEVC"):
        self.circle(cx, cy, r, layer)
        self.line(cx - r * 0.6, cy, cx + r * 0.6, cy, layer)

    def luminaire(self, cx, cy, r, layer="E-LITE"):
        self.circle(cx, cy, r, layer)
        d = r * 0.7071
        self.line(cx - d, cy - d, cx + d, cy + d, layer)
        self.line(cx - d, cy + d, cx + d, cy - d, layer)

    # ---- title block -----------------------------------------------------
    def finish(self, path, notes_bottom=None):
        """Draw border + title block around the content and save."""
        s = self.s
        x0, y0, x1, y1 = self.bb
        area_w = SHEET_W - TB_W - 2 * MARGIN
        area_h = SHEET_H - 2 * MARGIN
        cw, ch = (x1 - x0) / s, (y1 - y0) / s
        if cw > area_w + 1e-6 or ch > area_h + 1e-6:
            raise ValueError(f"{self.number}: content {cw:.2f}x{ch:.2f} in exceeds {area_w}x{area_h} in")
        # sheet origin so the content is centred in the drawing area
        ox = (x0 + x1) / 2 - (MARGIN + area_w / 2) * s
        oy = (y0 + y1) / 2 - (MARGIN + area_h / 2) * s
        m = self.msp

        def Q(px, py):  # paper inches -> model
            return (ox + px * s, oy + py * s)

        def R(a, b, c, d, lw=50):
            m.add_lwpolyline([Q(a, b), Q(c, b), Q(c, d), Q(a, d)], close=True,
                             dxfattribs={"layer": "G-TTLB", "lineweight": lw})

        def T(txt, px, py, h, bold=False, align=TA.MIDDLE_LEFT):
            t = m.add_text(txt, dxfattribs={"layer": "G-TTLB-TEXT", "height": h * s,
                                            "style": "ETXT-B" if bold else "ETXT", "width": 0.82})
            t.set_placement(Q(px, py), align=align)

        R(0, 0, SHEET_W, SHEET_H, 25)
        R(0.25, 0.25, SHEET_W - 0.25, SHEET_H - 0.25, 70)
        tx0 = SHEET_W - 0.25 - TB_W
        R(tx0, 0.25, SHEET_W - 0.25, SHEET_H - 0.25, 50)
        cx = tx0 + 0.2
        rows = [
            (23.1, "PROJECT", True, 0.12),
            (22.75, "28-UNIT ALL-ELECTRIC", True, 0.17),
            (22.45, "MULTIFAMILY HIGH RISE", True, 0.17),
            (22.15, "NEW YORK CITY (HYPOTHETICAL CASE)", False, 0.11),
            (21.6, "SOURCE", True, 0.12),
            (21.3, "Fahrier K. Electrical service sizing and", False, 0.1),
            (21.1, "code driven distribution decisions in an", False, 0.1),
            (20.9, "all electric multifamily high rise: a New", False, 0.1),
            (20.7, "York City case study. BSER&T manuscript.", False, 0.1),
            (20.2, "CODE BASIS", True, 0.12),
            (19.95, "2025 NYC Electrical Code (NFPA 70-2020)", False, 0.1),
            (19.75, "2022 NYC Building Code", False, 0.1),
            (19.3, "STATUS", True, 0.12),
            (19.05, "CONCEPTUAL - NOT FOR PERMIT OR", False, 0.11),
            (18.85, "CONSTRUCTION. Ratings pending utility,", False, 0.1),
            (18.65, "manufacturer and authority confirmation.", False, 0.1),
        ]
        for y, txt, b, h in rows:
            T(txt, cx, y, h, b)
        for yy in (21.85, 20.45, 19.55, 18.4):
            m.add_line(Q(tx0, yy), Q(SHEET_W - 0.25, yy), dxfattribs={"layer": "G-TTLB"})
        # lower block
        m.add_line(Q(tx0, 4.6), Q(SHEET_W - 0.25, 4.6), dxfattribs={"layer": "G-TTLB"})
        m.add_line(Q(tx0, 2.2), Q(SHEET_W - 0.25, 2.2), dxfattribs={"layer": "G-TTLB"})
        T("SHEET TITLE", cx, 4.35, 0.11, True)
        tl = self.title.split("\n")
        for i, line in enumerate(tl):
            T(line, cx, 3.95 - i * 0.32, 0.2, True)
        if self.subtitle:
            T(self.subtitle, cx, 3.95 - len(tl) * 0.32, 0.11)
        T("SCALE: " + self.scale_label, cx, 2.45, 0.11)
        T("SHEET", cx, 1.95, 0.11, True)
        T(self.number, cx + 2.35, 1.15, 0.55, True, TA.MIDDLE_CENTER)
        T("DRAWN: K. Fahrier   AutoCAD Electrical 2027", cx, 0.45, 0.09)
        if notes_bottom:
            for i, n in enumerate(notes_bottom):
                T(n, 0.6, 0.55 + (len(notes_bottom) - 1 - i) * 0.22, 0.12)
        self.doc.saveas(path)
        return path
