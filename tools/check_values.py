"""Cross-check the drawing set against the manuscript.

1. Every key value from the manuscript's Tables 1-4 and Figures 4, 5, 8 must appear in the
   AutoCAD-plotted PDF text of the sheet that carries it.
2. Arithmetic checks of the manuscript's own numbers (sums, currents, spare).
Run: python3 tools/check_values.py   (needs pdftotext)
"""
import math, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import schedule  # noqa: E402
SUPP = (ROOT.parent / "BSERT_peer_review_submission" / "BSERT_Supplementary_Calculations.tex").read_text()
TEX = (ROOT.parent / "BSERT_peer_review_submission" / "BSERT_Manuscript.tex").read_text()

def pdf_text(name):
    out = subprocess.run(["pdftotext", "-layout", str(ROOT / "pdf" / f"{name}.pdf"), "-"],
                         capture_output=True, text=True, check=True).stdout
    return " ".join(out.split())

EXPECT = {
    "E-001_Cover_Index": ["274.2 kVA", "352.9 kVA", "226.4 kVA", "500.6 kVA", "579.3 kVA", "1,389 A", "1,608 A",
        "2,000 A", "732 ft²", "996 ft²", "1,236 ft²", "27.7 kVA", "29.7 kVA", "33.6 kVA", "18.5 kVA", "20.0 kVA",
        "22.3 kVA", "501.8", "1,393", "12.9%", "512.6", "1,423", "11.1%", "520.6", "1,445", "9.7%", "522.8", "1,451",
        "9.3%", "545.6", "1,515", "5.3%", "-0.5%", "13.2%", "1,720 A", "0.56%", "2.44%", "2.00%", "87.6 kW",
        "99.8 kVA", "125 kW", "65 kA"],
    "E-601_Normal_One_Line": ["1600 A MAIN", "65 kAIC", "500 kcmil", "600 A", "66.1 kVA subtotal", "30.0 kVA planning allowance", "53.0 kVA",
        "149.1 kVA across panels", "ATS-E", "to EP-1", "ATS-L", "to SP-1", "ATS-O", "to OP-1",
        "FIRE PUMP SERVICE DISCONNECT", "FP-1 · 30 hp", "92 A FLC", "41.4 kVA", "0.89%", "2.69%",
        "2 BR units govern", "bonded together, 250.50"]
        + [g[1] for g in schedule.groups()],
    "E-602_Emergency_Standby_One_Line": ["125 kW / 156 kVA", "ATS-FA · 30 A", "ATS-E · 40 A", "ATS-L · 100 A",
        "200 A", "8.8 kW", "3.0 kW", "22.0 kW", "53.8 kW", "4.5", "0.8", "2.0", "1.5", "19.0", "30.0", "9.9",
        "6.5", "5.0", "2.4", "33.8 kW", "125 ft", "87 ft 6 in",
        "One breaker for each class.", "Normal source from MSB-1", "Fire alarm line-side source"],
    "E-501_Electrical_Riser": ["+87'-6\"", "+77'-0\"", "+14'-0\"", "-11'-0\"", "3 × 100 A + 1 × 125 A", "125 kW",
        "shown on E-601 and E-100", "Each class has its own riser", "OP-1: one corridor ERV",
        "HP-1: garage exhaust", "EP-1: cellar"] + [schedule.route(lv) for lv in schedule.FEEDERS],
    "E-101_Typical_Floor_Plan": ["104'-0\"", "54'-0\"", "6'-0\"", "732 ft²", "996 ft²", "1,236 ft²",
        "LP-01", "LP-02", "LP-03", "LP-04"],
    "E-100_Service_Level_Plan": ["MSB-1 · 1600 A", "HP-1 · 600 A", "GEN-1 · 125 kW", "FP-1 · 30 hp",
        "ATS-E · 40 A", "ATS-L · 100 A", "Article 700 · N: MSB-1", "Article 701 · N: MSB-1",
        "200 A, Art. 702", "2702.1.7.1", "CT CABINET", "FA FUSED DISC.", "Optional standby, Article 702"],
    "E-201_Typical_Unit_Power_Plan": ["100 A, 120/208 V 1Ø 3W, 24 circuits, 22 kAIC", "RANGE 40 A",
        "DRYER 30 A", "AHU 30 A", "38.8 ft", "61.6 ft", "97.8 ft", "210.52(J)",
        "MICRO", "KEY PLAN", "210.52(A)(1)"],
}
fails = 0
for sheet, vals in EXPECT.items():
    t = pdf_text(sheet)
    miss = [v for v in vals if v not in t]
    fails += len(miss)
    print(f"{sheet}: {len(vals) - len(miss)}/{len(vals)} values found" + (f"  MISSING {miss}" if miss else ""))

# feeder routes: one schedule, matching the supplement, and no other route values on the sheets
routes = {f"{v[0]:.1f}" for v in schedule.FEEDERS.values()}
for lv, v in schedule.FEEDERS.items():
    row = re.search(rf"\n[^\n]*Two bedroom & {lv} & ([\d.]+) ft & ([^&]+?) &[^&]*& ([^&]+?) &", SUPP)
    ok = row and float(row.group(1)) == v[0] and row.group(2).strip() == v[1] and row.group(3).strip() == v[2]
    fails += not ok
    print(("OK  " if ok else "OFF ") + f"level {lv} two bedroom route/conductor/EGC vs supplement")
    row3 = re.search(rf"\n[^\n]*Three bedroom & {lv} & ([\d.]+) ft & ([^&]+?) &[^&]*& ([^&]+?) &", SUPP)
    ok3 = row3 and float(row3.group(1)) == v[0] and row3.group(2).strip() == v[3] and row3.group(3).strip() == v[4]
    fails += not ok3
    print(("OK  " if ok3 else "OFF ") + f"level {lv} three bedroom (125 A) route/conductor/EGC vs supplement")
riser = pdf_text("E-501_Electrical_Riser")
found = set(re.findall(r"\b(\d{2,3}(?:\.\d)?) ft\b", riser)) - {"10"}
bad = sorted(found - routes)
fails += bool(bad)
print(("OK  " if not bad else "OFF ") + f"E-501 route values {sorted(found)}" + (f" not in schedule: {bad}" if bad else ""))
one = pdf_text("E-601_Normal_One_Line")
ends = set(x for pair in re.findall(r"(\d+\.\d)–(\d+\.\d)", one) for x in pair)
bad = sorted(ends - routes) + [v for v in ("87–98", "108–119", "140–150") if v in one]
fails += bool(bad)
print(("OK  " if not bad else "OFF ") + f"E-601 route ranges {sorted(ends)}" + (f" stray: {bad}" if bad else ""))
for name in ("E-501_Electrical_Riser", "E-601_Normal_One_Line"):
    t = pdf_text(name)
    if "fire pump" in t.lower() and name == "E-501_Electrical_Riser" and "FIRE PUMP SERVICE DISCONNECT" not in one:
        fails += 1; print("OFF E-501 points to a fire pump service that E-601 does not show")

# values on the sheets that must also appear in the manuscript text
for v in ["274.2", "226.4", "500.6", "579.3", "1,389", "1,608", "501.8", "512.6", "520.6", "522.8",
          "545.6", "1,720", "0.56", "2.44", "87.6", "99.8", "8.8", "22.0", "53.8"]:
    if v not in TEX:
        fails += 1; print("not in manuscript text:", v)

# Table 1 of the manuscript prints 352.8 kVA; the supplement's 352,854 VA rounds to 352.9, which E-001 uses
if "352.8" not in TEX and "352.9" not in TEX:
    fails += 1; print("not in manuscript text: 352.8 or 352.9")
if "352,854" not in SUPP:
    fails += 1; print("not in supplement text: 352,854 VA")

def near(a, b, tol, label):
    global fails
    ok = abs(a - b) <= tol
    fails += not ok
    print(("OK  " if ok else "OFF ") + f"{label}: {a:.2f} vs {b}")

V = 208; r3 = math.sqrt(3) * V / 1000
near(500.6 / r3, 1389, 1, "optional service current A")
near(579.3 / r3, 1608, 1, "standard service current A")
near(274.2 + 226.4, 500.6, 0.05, "optional total kVA")
near(352.854 + 226.4, 579.3, 0.05, "standard total kVA")
near(352.854, 352.9, 0.05, "standard dwelling contribution kVA")
cap = 1600 * r3
near(cap, 576.4, 0.1, "1,600 A capacity kVA")
for kva, sp in [(500.6, 13.2), (501.8, 12.9), (512.6, 11.1), (520.6, 9.7), (522.8, 9.3), (545.6, 5.3), (579.3, -0.5)]:
    near(100 * (cap - kva) / cap, sp, 0.06, f"spare at {kva} kVA %")
near(226.4 / 500.6 * 100, 45.2, 0.05, "house share %")
near(579.3 - 500.6, 78.7, 0.05, "method gap kVA")
near(5 * 0.8 * 430, 1720, 0, "5 sets 500 kcmil adjusted A (0.8 x 430 A at 90 C)")
near(579.27 - cap, 2.8, 0.1, "standard method excess over 1,600 A kVA (paper: about 2.8)")
near(4.5 + 0.8 + 2.0 + 1.5, 8.8, 0.01, "Art. 700 sum kW")
near(19.0 + 3.0, 22.0, 0.01, "Art. 701 sum kW")
near(30.0 + 9.9 + 6.5 + 5.0 + 2.4, 53.8, 0.01, "Art. 702 sum kW")
near(8.8 + 3.0 + 22.0 + 53.8, 87.6, 0.01, "generator connected kW")
near(8.8 + 3.0 + 22.0, 33.8, 0.01, "required kW")
near(8.8 / 0.9 + 3.0 + 22.0 / 0.85 + 53.8 / 0.88, 99.8, 0.05, "generator kVA")
near(3000 / 120, 25.0, 0.01, "FA current A")
assigned_hp1 = 50.0 + 8.0 + 6.0 + 2.1
shared = 18.0 + 14.5 + 7.5 + 4.0 + 6.0 + 3.0
near(assigned_hp1 + 30.0 + shared, 149.1, 0.01, "cross-panel normal allowances")
near(149.1 + 50.3 + 24 + 3, 226.4, 0.01, "common service demand counted once")
if "414 A" in one or "HOUSE LOADS ON HP-1 · 149.1" in one:
    fails += 1
    print("OFF combined allowance labeled as HP-1 demand")
near(5 - 0.56 - 2.00, 2.44, 0.001, "feeder allocation % (5 - 0.56 - 2.00)")
near(150 - 87, 63, 0, "route length spread ft")
print("RESULT:", "all checks passed" if fails == 0 else f"{fails} problem(s)")
sys.exit(1 if fails else 0)
