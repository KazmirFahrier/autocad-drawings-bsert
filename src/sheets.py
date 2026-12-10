"""Build the drawing set from the manuscript figures.

Sheet list (manuscript figure in brackets):
  E-001  Cover, drawing index, legend and key results      [Tables 1-4]
  E-100  Ground storey service level plan                  [Figure 2]
  E-101  Typical residential floor plan, levels 2-8        [Figure 1]
  E-201  Typical two bedroom unit power plan               [Figure 6]
  E-501  Building electrical riser                         [Figure 5]
  E-601  Normal power one line diagram                     [Figure 4]
  E-602  Emergency and standby one line diagram            [Figure 8]
Normal feeder allocations follow the coordinated schedule on E-601.
"""
import sys
from pathlib import Path
from cad import Sheet
import schedule

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "dxf")
OUT.mkdir(parents=True, exist_ok=True)
N, E, L, O = "E-POWR-NORM", "E-POWR-EMER", "E-POWR-LRSB", "E-POWR-OPSB"
TXT, NOTE, TAB = "E-ANNO-TEXT", "E-ANNO-NOTE", "E-ANNO-TABL"
THICK, MED = 100, 60


# --------------------------------------------------------------------------
def e601():
    s = Sheet("E-601", "NORMAL POWER\nONE LINE DIAGRAM", "NONE (DIAGRAM)", 0.0128, 1,
              "1,600 A optional method case [Fig. 4]")
    s.set_image_height(1708)
    s.box(112, 30, 937, 175, N, THICK)
    s.text("UTILITY · 208Y/120 V, 3Ø 4W", 525, 103, 34, TXT, bold=True)
    s.lines(["5 sets of 4 × 500 kcmil Cu THHN/THWN-2 in 3 in. conduit",
             "1/0 Cu supply-side bonding jumper in each raceway, 250.102(C)",
             "Neutral counted as a current-carrying conductor (assumed), 310.15(E)(3)"],
            977, 100, 50, 24, NOTE)
    s.line(525, 175, 525, 380, N, THICK)
    s.text("Available fault current assumed 65 kA, pending utility data", 977, 250, 24, NOTE, "ML")
    s.pline([(525, 318), (1698, 318), (1698, 340)], "E-POWR-FA", lw=MED)
    s.box(1327, 340, 2068, 525, E, MED)
    s.text("FA LINE-SIDE FUSED DISCONNECT", 1698, 390, 24, TXT, bold=True)
    s.text("30 A, red, locked ON", 1698, 441, 22, TXT)
    s.text("to ATS-FA · NYC EC 760.41(A)(1)", 1698, 487, 22, TXT)
    # separate fire pump service (Art. 695), supplied from the utility ahead of MSB-1
    s.pline([(937, 50), (2125, 50), (2125, 830), (1720, 830), (1720, 860)], L, lw=MED)
    s.text("SEPARATE FIRE PUMP SERVICE · Art. 695", 2152, 440, 21, TXT, "MC", True, rot=90)
    s.box(1330, 860, 2110, 965, L, MED)
    s.text("FIRE PUMP SERVICE DISCONNECT · Art. 695", 1720, 895, 24, TXT, bold=True)
    s.text("separate service, not through MSB-1 · 41.4 kVA in NYC plan review screen", 1720, 938, 20, TXT)
    s.line(1720, 965, 1720, 1025, L, MED)
    s.box(1330, 1025, 2110, 1180, L, MED)
    s.text("FP-1 · 30 hp FIRE PUMP CONTROLLER", 1720, 1060, 24, TXT, bold=True)
    s.text("92 A FLC · No. 1 Cu, 60 ft · single source, no transfer switch", 1720, 1102, 20, TXT)
    s.text("Conductor drop 0.89% at 115% FLC, 2.69% at 525 A LRC (695.7 screen only)", 1720, 1144, 19, NOTE)
    s.box(235, 380, 813, 525, N, MED)
    s.text("CT CABINET / SERVICE METERING", 524, 453, 26, TXT, bold=True)
    s.line(525, 525, 525, 588, N, THICK)
    s.box(112, 588, 1267, 750, N, THICK)
    s.text("MSB-1 · 1600 A MAIN, 208Y/120 V, 65 kAIC", 690, 670, 34, TXT, bold=True)
    s.lines(["Type 2 SPD at the service, 230.67",
             "Main bonding jumper 350 kcmil Cu, 250.28(D)",
             "GEC 3/0 Cu, reduced to No. 4 Cu at the",
             "concrete-encased electrode, 250.66(B)"], 1307, 637, 49, 24, NOTE)
    s.line(180, 780, 1241, 780, N, 140)
    s.line(525, 750, 525, 780, N, THICK)
    # Each column is a distinct MSB normal feeder. ATS labels give switch ratings.
    feeders = [(180, 87, 273, "METER BANK", "28 unit meters", "+ house meter"),
               (368, 285, 451, "HP-1 · 600 A", "house panel", "2 × 500 kcmil"),
               (549, 463, 635, "ELEV-1", "normal lift", "other via ATS-L"),
               (735, 647, 823, "EVSE-1", "100 A", "625.42"),
               (912, 835, 989, "ATS-E", "40 A switch", "to EP-1"),
               (1077, 1001, 1153, "ATS-L", "100 A switch", "to SP-1"),
               (1241, 1165, 1317, "ATS-O", "200 A switch", "to OP-1")]
    for x, a, b, t1, t2, t3 in feeders:
        s.line(x, 780, x, 977, N, MED)
        s.breaker(x, 888, N)
        s.box(a, 977, b, 1163, N, MED)
        s.text(t1, (a + b) / 2, 1028, 21, TXT, bold=True)
        s.text(t2, (a + b) / 2, 1080, 18, TXT)
        s.text(t3, (a + b) / 2, 1125, 17, TXT)
    s.line(180, 1163, 180, 1245, N, MED)                                    # meter bank to the dwelling feeders
    # HP-1 to the coordinated normal demand schedule.
    s.pline([(368, 1163), (368, 1204), (1080, 1204), (1080, 1245)], N, lw=MED)
    # dwelling feeder riser schedule
    s.box(70, 1245, 977, 1595, TAB, MED)
    s.text("DWELLING FEEDER RISER · 28 feeders, 120/208 V 1Ø 3W", 100, 1300, 22, TXT, "ML", True)
    cols = [110, 200, 400, 590, 690, 890]
    rows = [("Level", "Route ft", "100 A feeder", "EGC", "125 A feeder", "EGC")] + schedule.groups()
    for r, row in enumerate(rows):
        for c, v in zip(cols, row):
            s.text(v, c, 1351 + r * 44, 21, TAB, "ML", r == 0)
    s.line(110, 1373, 960, 1373, TAB)
    s.text("EGC increased with the conductor, 250.122(B)", 110, 1572, 21, NOTE, "ML")
    s.box(1018, 1245, 2110, 1650, TAB, MED)
    s.text("HP-1 AND TRANSFERRED HOUSE LOADS · NORMAL DEMAND", 1060, 1290, 23, TXT, "ML", True)
    s.lines(["HP-1 assigned: DHW module + backup 50.0; exhaust 8.0;",
             "amenity 6.0; cellar / service lighting 2.1 = 66.1 kVA subtotal.",
             "OP-1 assigned: one DHW module, 30.0 kVA planning allowance.",
             "Shared allowances: ventilation 18.0; booster duty 14.5; lighting 7.5;",
             "controls / cooling 4.0; receptacles 6.0; sump / ejector 3.0 = 53.0 kVA.",
             "149.1 kVA across panels. Final HP-1 demand and current pending circuit data.",
             "EP-1: egress; SP-1: accessible lift and auxiliaries; OP-1: optional loads.",
             "See E-602 for transferred loads and generator operating kW."],
            1060, 1335, 39, 21, TAB)
    return s.finish(OUT / "E-601_Normal_One_Line.dxf")


# --------------------------------------------------------------------------
def e602():
    s = Sheet("E-602", "EMERGENCY AND STANDBY\nONE LINE DIAGRAM", "NONE (DIAGRAM)", 0.0125, 1,
              "Art. 700 / 701 / 702 and Art. 760 FA [Fig. 8]")
    s.set_image_height(1765)
    s.box(1017, 43, 1688, 160, E, THICK)
    s.text("GEN-1 · 125 kW / 156 kVA, 208/120 V 3Ø", 1352, 103, 30, TXT, bold=True)
    s.line(1352, 160, 1352, 412, E, THICK)
    s.dot(1352, 236, 5, E)
    s.pline([(1352, 236), (815, 236), (815, 345)], E, lw=MED)
    s.text("Diesel standby, at grade, on-site fuel", 1385, 287, 23, NOTE, "ML")
    s.breaker(1352, 337, E)
    s.text("generator OCPD", 1385, 341, 23, NOTE, "ML")
    s.line(1100, 412, 1690, 412, E, 130)
    for x in (1133, 1369, 1586):
        s.line(x, 412, x, 547, E, MED)
    s.pline([(1200, 470), (1638, 470)], "E-POWR-LINE", lw=MED)
    for x in (1200, 1437, 1638):
        s.line(x, 470, x, 547, "E-POWR-LINE", MED)
    s.text("FROM MSB-1 · ATS-E / ATS-L / ATS-O", 1652, 470, 20, NOTE, "ML")
    s.box(42, 178, 480, 278, N, MED)
    s.text("UTILITY / SERVICE POINT", 261, 216, 25, TXT, bold=True)
    s.text("fire alarm source is line side", 261, 257, 21, TXT)
    s.line(261, 278, 261, 345, "E-POWR-LINE", MED)
    s.box(75, 345, 480, 463, N, MED)
    s.text("FA PRIMARY FUSED DISC.", 278, 385, 23, TXT, bold=True)
    s.text("30 A, red, locked ON", 278, 425, 21, TXT)
    s.pline([(278, 463), (278, 520), (632, 520), (632, 630), (680, 630)], "E-POWR-LINE", lw=MED)
    s.box(612, 345, 1017, 445, E, MED)
    s.text("FA SECONDARY FUSED DISC.", 815, 385, 21, TXT, bold=True)
    s.text("ahead of generator OCPD", 815, 425, 19, TXT)
    s.line(815, 445, 815, 547, E, MED)
    s.pline([(648, 540), (1536, 540), (1536, 745), (648, 745)], "A-ROOM-ZONE", closed=True)
    s.text("TRANSFER DEVICE ROOM | 2 h barriers", 636, 690, 20, NOTE, "MR", bold=True)
    ats = [(680, 948, E, ["ATS-FA · 30 A", "120 V 1Ø, 25 A load", "dedicated transfer", "NYC EC 760.41(B)"]),
           (1050, 1285, E, ["ATS-E · 40 A", "Article 700", "emergency"]),
           (1318, 1520, L, ["ATS-L · 100 A", "Article 701", "legally req."]),
           (1553, 1738, O, ["ATS-O", "200 A", "Art. 702", "separate room"])]
    panels = [("FACP", "fire alarm control", "panel and NAC"), ("EP-1", "emergency", "panel"),
              ("SP-1", "standby", "panel"), ("OP-1", "optional", "panel")]
    for (a, b, lay, t), p in zip(ats, panels):
        cx = (a + b) / 2
        s.box(a, 547, b, 715, lay, THICK)
        s.text(t[0], cx, 579, 24, TXT, bold=True)
        for i, v in enumerate(t[1:]):
            s.text(v, cx, 619 + i * 35, 21, TXT)
        s.line(cx, 715, cx, 883, lay, THICK)
        s.box(a, 883, b, 1017, lay, THICK)
        s.text(p[0], cx, 914, 28, TXT, bold=True)
        s.text(p[1], cx, 954, 21, TXT)
        s.text(p[2], cx, 990, 21, TXT)
    tables = [
        (42, 580, E, "ARTICLE 700 8.8 kW | FIRE ALARM 3.0 kW",
         [("Means of egress illumination", "4.5", "BC 1008.3"), ("Exit signs", "0.8", "BC 1013.6.3"),
          ("Voice communication, ARCs", "2.0", "BC 403.4.8.4.3"),
          ("Elevator car light and comms", "1.5", "ASME A17.1-2013/CSA B44-13"),
          ("Fire alarm and FACP", "3.0", "NYC EC Article 760")]),
        (613, 1150, L, "ARTICLE 701 · LEGALLY REQ. · 22.0 kW",
         [("One elevator, accessible means", "19.0", "of egress, 20 hp; BC 1009.2.1, 1009.4, 3002.4.1"),
          ("Elevator lobby lighting and", "3.0", "machine cooling; supports the above")]),
        (1185, 1722, O, "ARTICLE 702 · OPTIONAL · 53.8 kW",
         [("Central DHW plant, reduced", "30.0", "owner election"),
          ("Domestic booster, lead pump", "9.9", "owner election"),
          ("One corridor ERV", "6.5", "owner election"),
          ("Common receptacles, IT", "5.0", "owner election"),
          ("Sewage ejector", "2.4", "owner election")]),
    ]
    for a, b, lay, head, items in tables:
        s.box(a, 1068, b, 1420, lay, MED)
        s.text(head, a + 20, 1108, 19, TXT, "ML", True)
        for i, (name, kw, ref) in enumerate(items):
            y = 1146 + i * 56
            s.text(name, a + 20, y, 21, TAB, "ML")
            s.text(kw, b - 22, y, 21, TAB, "MR")
            s.text(ref, a + 20, y + 28, 16, NOTE, "ML")
    s.lines(["NYC BC 403.4.8.3.2 requires the Group R-2 standby package (fire command center power, smokeproof enclosure ventilation,",
             "one elevator per bank, stair pressurization) only in buildings greater than 125 ft in height. This building is 87 ft 6 in,",
             "so that package does not apply. The elevator appears on the standby system through the independent accessible means",
             "of egress trigger instead. Smokeproof enclosures are not required in Group R-2 (BC 403.5.4 exception), so no stair",
             "pressurization load arises. Required loads total 33.8 kW; the Article 702 loads are shed on a step-load basis."],
            42, 1478, 40, 23, NOTE)
    for x, lay, lbl in ((42, N, "Normal or line-side source"), (525, E, "Generator source"),
                        (878, L, "Legally required standby, Art. 701"), (1483, O, "Optional standby, Art. 702")):
        s.line(x, 1680, x + 55, 1680, lay, THICK)
        s.text(lbl, x + 72, 1680, 23, NOTE, "ML")
    return s.finish(OUT / "E-602_Emergency_Standby_One_Line.dxf")


# --------------------------------------------------------------------------
def e501():
    s = Sheet("E-501", "BUILDING\nELECTRICAL RISER", "NONE (DIAGRAM)", 0.0125, 1,
              "Route length basis [Fig. 5]")
    s.set_image_height(1771)
    levels = [("ROOF", "+87'-6\"", 186), ("LEVEL 8", "+77'-0\"", 335), ("LEVEL 7", "+66'-6\"", 483),
              ("LEVEL 6", "+56'-0\"", 631), ("LEVEL 5", "+45'-6\"", 780), ("LEVEL 4", "+35'-0\"", 928),
              ("LEVEL 3", "+24'-6\"", 1077), ("LEVEL 2", "+14'-0\"", 1225), ("GROUND", "+0'-0\"", 1422),
              ("CELLAR", "-11'-0\"", 1578)]
    brk = {631: [(830, 870)], 780: [(350, 390), (830, 870)], 928: [(350, 390)]}   # floor-line gaps at the riser labels
    for name, el, y in levels:
        x0 = 218
        for a, b in brk.get(y, []):
            s.line(x0, y, a, y, "A-FLOR-STRS", 35)
            x0 = b
        s.line(x0, y, 1437, y, "A-FLOR-STRS", 35)
        s.text(name, 198, y - 28, 27, TXT, "MR", True)
        s.text(el, 198, y + 25, 22, NOTE, "MR")
    s.box(347, 78, 1308, 157, N, MED)
    s.text("Corridor ERV and make-up air units · elevator overhead", 828, 112, 23, TXT)
    s.line(615, 157, 615, 186, N, MED)
    s.line(404, 275, 404, 1268, N, 140)
    s.line(404, 1395, 404, 1428, N, 140)
    s.text("DWELLING FEEDER RISER", 370, 830, 26, TXT, "MC", True, rot=90)
    s.line(884, 157, 884, 1268, E, 140)
    s.line(884, 1395, 884, 1428, E, 140)
    s.text("LIFE SAFETY RISER", 850, 775, 26, TXT, "MC", True, rot=90)
    s.text("route", 1345, 232, 19, TXT, bold=True)
    s.text("100 A governing", 1470, 202, 17, TXT, bold=True)
    s.text("feeder, 2 BR", 1470, 232, 17, TXT, bold=True)
    s.text("125 A", 1590, 232, 19, TXT, bold=True)
    ys = {8: 275, 7: 424, 6: 571, 5: 720, 4: 868, 3: 1017, 2: 1165}
    data = [(ys[lv], schedule.route(lv), schedule.FEEDERS[lv][1], schedule.FEEDERS[lv][3]) for lv in range(8, 1, -1)]
    for c, rt, f100, f125 in data:
        s.line(404, c, 488, c, N, MED)
        s.box(488, c - 42, 800, c + 42, N, MED)
        s.text("4 unit panels", 644, c - 16, 22, TXT)
        s.text("3 × 100 A + 1 × 125 A", 644, c + 18, 22, TXT)
        s.line(884, c, 968, c, E, MED)
        s.box(968, c - 42, 1308, c + 42, E, MED)
        s.text("Corridor egress lighting", 1138, c - 16, 22, TXT)
        s.text("and exit signs", 1138, c + 18, 22, TXT)
        s.text(rt, 1330, c, 21, TAB, "ML")
        s.text(f100, 1435, c, 21, TAB, "ML")
        s.text(f125, 1563, c, 21, TAB, "ML")
    for y0, y1, lbl, ly in ((262, 580, "No. 1 Cu", 409), (598, 878, "No. 2 Cu", 705), (895, 1198, "No. 3 Cu", 1002)):
        s.pline([(334, y0), (302, y0), (302, y1), (334, y1)], N)
        s.text(lbl, 283, ly, 22, TXT, "MC", True, rot=90)
    s.box(234, 1268, 573, 1395, N, MED)
    s.lines(["MSB-1 · 1600 A", "meter bank", "HP-1 house panel"], 404, 1301, 33, 22, TXT, "MC")
    s.line(573, 1331, 715, 1331, "E-POWR-LINE", MED)
    s.box(715, 1268, 1025, 1395, E, MED)
    s.lines(["GEN-1 · 125 kW", "ATS-E and ATS-L", "ATS-FA separate, Art. 760"], 870, 1301, 33, 21, TXT, "MC")
    s.box(1082, 1268, 1393, 1395, "A-AREA-IDEN", MED)
    s.lines(["Lobby, amenity,", "fire pump room,", "bike, mail"], 1238, 1301, 33, 21, NOTE, "MC")
    s.box(220, 1428, 813, 1558, N, MED)
    s.lines(["Parking, EVSE under EVEMS, tenant storage", "Central ASHP domestic hot water plant, 80 kW",
             "Water service, booster skid, sump and ejector"], 516, 1460, 33, 18, TXT, "MC")
    s.box(843, 1428, 1435, 1558, "A-AREA-IDEN", MED)
    s.lines(["Garage exhaust, CO-interlocked", "Cellar egress lighting on EP-1",
             "Equipment set above the flood design elevation"], 1139, 1460, 33, 18, NOTE, "MC")
    s.lines(["Route length is measured from the ground-floor meter bank to the unit panelboard, including the riser, the corridor run and terminations.",
             "Floor-to-floor height is 10 ft 6 in. above the ground level. The 100 A feeder conductor changes twice because voltage drop, not ampacity, governs the longer runs.",
             "The fire pump has its own separate service (Article 695), shown on E-601 and E-100. The telecommunications riser is outside this power drawing set."],
            22, 1650, 38, 17, NOTE)
    return s.finish(OUT / "E-501_Electrical_Riser.dxf")


# --------------------------------------------------------------------------
def e101():
    ppf = 20.29                      # figure pixels per foot
    s = Sheet("E-101", "TYPICAL RESIDENTIAL\nFLOOR PLAN - LEVELS 2-8", "1/4\" = 1'-0\"", 12 / ppf, 48,
              "Feeder origins and riser distances [Fig. 1]")
    s.set_image_height(1530)
    W, IW = "A-WALL", "A-WALL-INTR"
    s.box(160, 130, 2270, 1225, W, 70)                    # exterior 104 x 54 ft
    s.box(178, 150, 2250, 1205, W, 35)
    s.line(178, 617, 2250, 617, IW); s.line(178, 738, 2250, 738, IW)      # 6 ft corridor
    s.line(402, 150, 402, 617, IW)                                         # stair A
    s.line(1010, 150, 1010, 617, IW); s.line(1418, 150, 1418, 617, IW)     # core
    s.line(1010, 312, 1418, 312, IW); s.line(1010, 537, 1418, 537, IW)
    for a, b in ((1030, 1205), (1223, 1398)):                              # elevators
        s.box(a, 328, b, 520, IW)
        for t0, t1 in ((0, 0.38), (0.62, 1)):                              # car X, broken clear of the label
            s.line(a + t0 * (b - a), 328 + t0 * 192, a + t1 * (b - a), 328 + t1 * 192, "A-FLOR-STRS")
            s.line(a + t0 * (b - a), 520 - t0 * 192, a + t1 * (b - a), 520 - t1 * 192, "A-FLOR-STRS")
    s.line(788, 738, 788, 1205, IW); s.line(990, 738, 990, 1205, IW)       # riser / refuse
    s.line(788, 900, 990, 900, IW)
    s.line(2025, 738, 2025, 1205, IW)                                      # stair B
    for i in range(11):
        s.line(207, 220 + i * 35.5, 375, 220 + i * 35.5, "A-FLOR-STRS")
        s.line(2053, 810 + i * 35.5, 2222, 810 + i * 35.5, "A-FLOR-STRS")
    for t, x, y in (("STAIR A", 290, 185), ("STAIR B", 2137, 774), ("MECHANICAL SHAFT", 1214, 232),
                    ("ELEV 1", 1117, 425), ("ELEV 2", 1310, 425), ("ELEVATOR LOBBY", 1214, 577),
                    ("REFUSE", 889, 995), ("CHUTE", 889, 1034), ("MECH /", 889, 1097), ("JANITOR", 889, 1136)):
        s.text(t, x, y, 24, "A-AREA-IDEN")
    for t, x, y in (("ELEC. /", 905, 787), ("TELECOM", 905, 821), ("RISER", 905, 856)):
        s.text(t, x, y, 22, TXT, bold=True)
    units = [("UNIT 01", "1 BR · 732 ft²", 705, 340, (729, 575), "LP-01", 523),
             ("UNIT 03", "2 BR · 996 ft²", 1833, 340, (1744, 575), "LP-03", 523),
             ("UNIT 02", "1 BR · 732 ft²", 485, 930, (486, 780), "LP-02", 835),
             ("UNIT 04", "3 BR · 1,236 ft²", 1508, 930, (1379, 780), "LP-04", 835)]
    for name, area, x, y, (px, py), lp, ly in units:
        s.text(name, x, y, 34, "A-AREA-IDEN", bold=True)
        s.text(area, x, y + 90, 26, "A-AREA-IDEN")
        s.box(px - 34, py - 22, px + 34, py + 22, "E-DEVC", fill=5)
        s.text(lp, px, ly, 24, TXT, bold=True)
    # feeder riser and corridor-ceiling taps
    s.line(822, 755, 822, 885, N, 80)
    s.circle(822, 755, 9, N); s.circle(822, 885, 9, N)
    s.pline([(831, 755), (859, 755), (859, 641)], N, lw=60)              # from the riser, tee into upper tap
    s.dot(859, 714, 5, N)                                                  # junction with the lower tap
    s.pline([(729, 597), (729, 641), (1744, 641), (1744, 597)], "E-POWR-LINE")
    s.pline([(486, 758), (486, 714), (1379, 714), (1379, 758)], "E-POWR-LINE")
    for i, x in enumerate([333, 528, 723, 918, 1113, 1308, 1503, 1698, 1893, 2088]):
        emer = i in (0, 3, 6, 9)
        lay = "E-LITE-EMER" if emer else "E-LITE"
        s.circle(x, 678, 26, lay)
        s.line(x - 16, 678, x + 16, 678, lay)
    for x in (226, 2203):
        s.box(x - 42, 656, x + 42, 700, "E-LITE-EMER", fill=1)
        s.text("EXIT", x, 678, 20, TXT, bold=True, color=7)
    # dimensions (text-based, true values)
    s.line(160, 1312, 2270, 1312, "A-ANNO-DIMS")
    s.line(160, 1290, 160, 1332, "A-ANNO-DIMS"); s.line(2270, 1290, 2270, 1332, "A-ANNO-DIMS")
    s.text("104'-0\"", 1214, 1362, 28, "A-ANNO-DIMS")
    s.line(73, 130, 73, 1225, "A-ANNO-DIMS")
    s.line(52, 130, 95, 130, "A-ANNO-DIMS"); s.line(52, 1225, 95, 1225, "A-ANNO-DIMS")
    s.text("54'-0\"", 35, 678, 28, "A-ANNO-DIMS", rot=90)
    s.line(2320, 617, 2320, 738, "A-ANNO-DIMS")
    s.line(2302, 617, 2340, 617, "A-ANNO-DIMS"); s.line(2302, 738, 2340, 738, "A-ANNO-DIMS")
    s.text("6'-0\"", 2363, 678, 24, "A-ANNO-DIMS", rot=90)
    # legend
    s.box(160, 1398, 212, 1438, "E-DEVC", fill=5)
    s.text("Dwelling unit panelboard · 100 A, or 125 A at the 3 BR unit", 233, 1418, 24, NOTE, "ML")
    s.circle(185, 1487, 22, "E-LITE"); s.line(170, 1487, 200, 1487, "E-LITE")
    s.text("Corridor luminaire, normal branch", 233, 1487, 24, NOTE, "ML")
    s.line(1210, 1418, 1240, 1418, N, 80); s.line(1240, 1418, 1330, 1418, "E-POWR-LINE")
    s.text("Feeder riser and corridor-ceiling tap to each unit panel", 1350, 1418, 24, NOTE, "ML")
    s.circle(1240, 1487, 22, "E-LITE-EMER"); s.line(1225, 1487, 1255, 1487, "E-LITE-EMER")
    s.text("Luminaire or exit sign on the emergency branch (Art. 700)", 1290, 1487, 24, NOTE, "ML")
    return s.finish(OUT / "E-101_Typical_Floor_Plan.dxf")


# --------------------------------------------------------------------------
def e100():
    ppf = 18.96
    s = Sheet("E-100", "GROUND STOREY\nSERVICE LEVEL PLAN", "1/4\" = 1'-0\"", 12 / ppf, 48,
              "Conceptual; positions diagrammatic [Fig. 2]")
    s.set_image_height(1663)
    W, IW, Z = "A-WALL", "A-WALL-INTR", "A-AREA-IDEN"
    s.box(120, 197, 2092, 1220, W, 70)
    s.box(140, 215, 2072, 1200, W, 35)
    s.line(140, 652, 2072, 652, IW); s.line(140, 765, 2072, 765, IW)
    for x in (348, 917, 1297):
        s.line(x, 215, x, 652, IW)
    s.line(917, 367, 1297, 367, IW); s.line(917, 575, 1297, 575, IW)
    for a, b in ((935, 1097), (1115, 1277)):
        s.box(a, 382, b, 562, IW)
        for t0, t1 in ((0, 0.37), (0.63, 1)):   # X mark broken around the ELEV label
            s.line(a + (b - a) * t0, 382 + 180 * t0, a + (b - a) * t1, 382 + 180 * t1, "A-FLOR-STRS")
            s.line(a + (b - a) * t0, 562 - 180 * t0, a + (b - a) * t1, 562 - 180 * t1, "A-FLOR-STRS")
    for x in (425, 708, 897, 1182, 1597, 1862):
        s.line(x, 765, x, 1200, IW)
    s.line(708, 915, 897, 915, IW)
    s.line(1675, 215, 1675, 652, IW)
    for i in range(11):
        s.line(165, 282 + i * 33, 323, 282 + i * 33, "A-FLOR-STRS")
        s.line(1887, 832 + i * 33, 2047, 832 + i * 33, "A-FLOR-STRS")
    # rooms
    for t, x, y, h, b in (("STAIR A", 245, 258, 26, False), ("LOBBY", 632, 262, 30, False),
                          ("entrance · mail · package", 632, 463, 24, False), ("MECHANICAL SHAFT", 1105, 292, 24, False),
                          ("ELEV 1", 1015, 472, 24, False), ("ELEV 2", 1195, 472, 24, False),
                          ("ELEV. LOBBY", 1105, 614, 24, False), ("CIRCULATION", 500, 708, 26, False),
                          ("FIRE COMMAND", 282, 807, 24, True), ("CENTER", 282, 846, 22, False),
                          ("BC 403.4.6", 282, 906, 20, False), ("AMENITY", 566, 807, 24, False),
                          ("REFUSE", 802, 1019, 24, False), ("ROOM", 802, 1055, 24, False),
                          ("STAIR B", 1966, 807, 26, False)):
        s.text(t, x, y, h, Z, bold=b)
    # main electrical room and meter room
    s.box(1297, 215, 1675, 652, N, MED)
    s.box(1675, 215, 2072, 652, N, MED)
    s.text("MAIN ELECTRICAL ROOM", 1465, 266, 21, TXT, bold=True)
    s.text("UTILITY METER ROOM", 1872, 266, 21, TXT, bold=True)
    s.box(1322, 287, 1645, 395, N, MED)
    s.text("MSB-1 · 1600 A", 1484, 320, 24, TXT, bold=True); s.text("120/208 V 3Ø 4W", 1484, 365, 19, TXT)
    s.box(1441, 420, 1645, 518, N, MED)     # HP-1, narrowed from the left to clear the ATS-O feeder
    s.text("HP-1 · 600 A", 1543, 450, 24, TXT, bold=True); s.text("house distribution", 1543, 495, 19, TXT)
    s.line(1543, 395, 1543, 420, N, MED)
    s.box(1322, 541, 1475, 625, O, MED)
    s.text("ATS-O", 1399, 563, 22, TXT, bold=True); s.text("200 A, Art. 702", 1399, 603, 16, TXT)
    # ATS-O normal source: its own MSB-1 feeder, as on E-601 and E-602 (Figures 4 and 8);
    # Figure 2 draws a connector from HP-1 instead
    s.line(1399, 395, 1399, 541, N, MED)
    s.box(1493, 541, 1645, 625, N, MED)
    s.text("SPD", 1569, 563, 22, TXT, bold=True); s.text("Type 2", 1569, 603, 18, TXT)
    s.box(1712, 320, 2036, 585, N, MED)
    s.text("METER BANK", 1877, 432, 24, TXT, bold=True); s.text("28 unit + house meters", 1877, 477, 19, TXT)
    s.line(1645, 340, 1712, 340, N, MED)
    s.msp.add_lwpolyline([s.P(1305, 238), s.P(1305, 341), s.P(1322, 341)],   # GEC, MSB-1 to the electrode ring
                         dxfattribs={"layer": "E-GRND", "lineweight": MED, "ltscale": 0.5})
    # service entrance conductors
    for x in (1828, 1872, 1918):
        s.line(x, 108, x, 215, N, 140)
    s.text("UTILITY SERVICE", 1872, 35, 27, TXT, bold=True)
    s.text("five sets of 4 × 500 kcmil Cu in 3 in. conduit", 1872, 77, 22, NOTE)
    s.pline([(1872, 215), (1872, 245), (1625, 245), (1625, 287)], N, lw=MED)
    # dwelling feeder riser path
    s.pline([(1872, 585), (1872, 674), (803, 674), (803, 765)], N, lw=MED)
    s.text("dwelling feeder riser to levels 2-8", 1332, 702, 21, NOTE)
    s.box(708, 765, 897, 915, N, MED)
    s.lines(["ELEC. /", "TELECOM", "RISER"], 802, 810, 33, 22, TXT, "MC", True)
    # transfer device room, generator room, fire pump room
    s.box(897, 765, 1182, 1200, E, THICK)
    s.text("TRANSFER DEVICE", 1040, 807, 21, TXT, bold=True); s.text("ROOM · 2 h barriers", 1040, 846, 19, TXT)
    for y0, y1, lay, t1, t2, d1, d2 in ((882, 980, E, "ATS-E · 40 A", "Article 700", 30, 22),
                                        (995, 1093, L, "ATS-L · 100 A", "Article 701", 30, 22),
                                        (1105, 1188, E, "ATS-FA + FDS", "primary line side", 20, 34)):
        s.box(925, y0, 1163, y1, lay, MED)
        s.text(t1, 1044, y0 + d1, 22, TXT, bold=True)
        s.text(t2 if t1.startswith("ATS-FA") else t2 + " · N: MSB-1", 1044, y1 - d2, 17, TXT)
    s.box(1182, 765, 1597, 1200, E, THICK)
    s.text("GENERATOR ROOM", 1390, 807, 24, TXT, bold=True)
    s.box(1210, 885, 1570, 1000, E, MED)
    s.text("GEN-1 · 125 kW", 1390, 922, 24, TXT, bold=True); s.text("156 kVA, 208/120 V 3Ø", 1390, 966, 19, TXT)
    s.line(1163, 940, 1210, 940, E, MED)
    s.pline([(1225, 1000), (1225, 1128), (1163, 1128)], E, lw=MED)      # GEN-1 to ATS-FA, the FA secondary source
    s.lines(["day tank, louvers, exhaust", "at grade, above flood elevation"], 1390, 1062, 32, 19, NOTE, "MC")
    s.box(1597, 765, 1862, 1200, L, THICK)
    s.text("FIRE PUMP", 1730, 807, 24, TXT, bold=True); s.text("ROOM", 1730, 846, 21, TXT)
    s.box(1617, 895, 1843, 1000, L, MED)
    s.text("FP-1 · 30 hp", 1730, 927, 24, TXT, bold=True); s.text("controller only", 1730, 972, 19, TXT)
    s.lines(["single source,", "no transfer switch"], 1730, 1062, 30, 18, NOTE, "MC")
    for x in (1700, 1730, 1760):
        s.line(x, 1200, x, 1285, L, 120)
    s.text("separate fire pump service", 1525, 1262, 22, NOTE)
    # fire alarm primary source and grounding electrode ring
    s.pline([(2072, 215), (2137, 215), (2137, 1147), (1163, 1147)], "E-POWR-FA", lw=MED)
    s.text("FIRE ALARM PRIMARY SOURCE · LINE SIDE OF SERVICE DISCONNECTS", 2167, 650, 18, TXT, bold=True, rot=90)
    s.pline([(163, 238), (2048, 238), (2048, 1177), (163, 1177)], "E-GRND", closed=True, lw=MED)
    # legend and notes
    s.box(120, 1345, 172, 1385, N); s.text("Normal power · service, metering, house distribution", 192, 1365, 24, NOTE, "ML")
    s.box(1218, 1345, 1270, 1385, E); s.text("Emergency, Article 700, and the generator", 1290, 1365, 24, NOTE, "ML")
    s.box(120, 1408, 172, 1448, L); s.text("Fire pump, Article 695, and legally required standby, Article 701", 192, 1428, 24, NOTE, "ML")
    s.msp.add_line(s.P(1218, 1428), s.P(1270, 1428), dxfattribs={"layer": "E-GRND", "lineweight": MED, "ltscale": 0.5})
    s.text("Grounding electrode conductor and ring", 1290, 1428, 24, NOTE, "ML")
    s.lines(["NYC BC 2702.1.7.1: automatic transfer devices serving emergency and required standby systems may not share a room with the",
             "main service equipment or the emergency power equipment, and the optional standby transfer device may not share their room.",
             "ATS-E, ATS-L and ATS-FA therefore occupy a dedicated room with 2 hour fire barriers (2702.1.7.2); the fire alarm primary source is line side.",
             "ATS-O is placed in the main electrical room. Parking, storage and the heat pump plant are on the cellar level below."],
            120, 1500, 41, 22, NOTE)
    return s.finish(OUT / "E-100_Service_Level_Plan.dxf")


# --------------------------------------------------------------------------
def e201():
    ppf = 36.36
    s = Sheet("E-201", "TYPICAL TWO BEDROOM\nUNIT POWER PLAN", "3/8\" = 1'-0\"", 12 / ppf, 32,
              "Branch circuit concept, LP-03 [Fig. 6]")
    s.set_image_height(1879)
    W, IW = "A-WALL", "A-WALL-INTR"
    s.box(100, 175, 1612, 1022, W, 70)
    s.line(617, 175, 617, 617, IW); s.line(100, 395, 617, 395, IW)
    s.line(617, 395, 837, 395, IW); s.line(617, 617, 837, 617, IW)
    s.line(837, 175, 837, 1022, IW)
    s.line(837, 505, 1207, 505, IW); s.line(837, 727, 1207, 727, IW)
    s.line(1207, 175, 1207, 1022, IW); s.line(1207, 617, 1612, 617, IW)
    for t, x, y in (("DEN", 130, 224), ("HALL", 631, 224), ("KITCHEN", 1030, 224), ("BEDROOM 1", 1235, 224),
                    ("LIVING / DINING", 130, 448), ("BATH 1", 645, 448), ("LAUNDRY / CLOSET", 867, 558),
                    ("BEDROOM 2", 1235, 668), ("BATH 2", 867, 780)):
        s.text(t, x, y, 28, "A-AREA-IDEN", "ML", True)
    for t, x, y in (("20'-0\" × 17'-0\"", 130, 500), ("11' × 12'", 1235, 280), ("11' × 11'", 1235, 720)):
        s.text(t, x, y, 22, "A-AREA-IDEN", "ML")
    # panel LP-03 and homerun
    s.box(730, 188, 828, 250, "E-DEVC", fill=5)
    s.line(778, 122, 778, 188, N, MED)
    s.text("LP-03 · 100 A, 120/208 V 1Ø 3W, 24 circuits, 22 kAIC", 778, 70, 28, TXT, bold=True)
    s.line(889, 155, 889, 270, "E-DEVC")
    s.text("SA-1, SA-2", 928, 140, 21, TXT, "ML", True)
    rec = [(189, 358), (521, 358), (889, 270), (985, 270), (1080, 270), (1168, 270), (664, 536), (1158, 617),
           (134, 565), (134, 712), (134, 859), (804, 668), (804, 859), (189, 985), (337, 985), (484, 985),
           (631, 985), (771, 985), (889, 867), (1250, 358), (1449, 358), (1577, 485), (1250, 572), (1449, 572),
           (1250, 778), (1449, 778), (1577, 897), (1250, 985), (1449, 985)]
    for x, y in rec:
        s.receptacle(x, y, 24)
    lum = [(358, 293), (1154, 352), (775, 536), (304, 617), (579, 617), (304, 838), (579, 838),
           (1059, 867), (1383, 455), (1383, 867)]
    for x, y in lum:
        s.luminaire(x, y, 24)
    for t, x, y in (("SD", 682, 278), ("SD", 1522, 300), ("SD", 1522, 691), ("CO", 697, 706)):
        s.circle(x, y, 28, "E-FIRE")
        s.text(t, x, y, 18, "E-FIRE", bold=True)
    for t, x, y in (("GFCI (typ.)", 900, 326), ("GFCI", 664, 591), ("GFCI", 1158, 672), ("GFCI", 889, 922)):
        s.text(t, x, y, 19, TXT, bold=True)
    for (a, b, c, d), lines in (((627, 315, 827, 380), ["AHU 30 A"]),
                                ((860, 352, 1100, 425), ["RANGE 40 A", "208 V"]),
                                ((860, 437, 1100, 497), ["DW 20 A / DISP 15 A"]),
                                ((860, 632, 1100, 705), ["DRYER 30 A", "208 V"])):
        s.box(a, b, c, d, "E-DEVC")
        if len(lines) == 1:
            s.text(lines[0], (a + c) / 2, (b + d) / 2, 19, TXT, bold=True)
        else:
            s.text(lines[0], (a + c) / 2, b + 24, 17, TXT, bold=True)
            s.text(lines[1], (a + c) / 2, d - 22, 17, TXT, bold=True)
    s.line(716, 905, 771, 985, "E-DEVC")
    s.text("1, 3", 681, 893, 20, TXT, bold=True)
    # legend
    s.receptacle(124, 1110, 22); s.text("Duplex receptacle", 160, 1110, 21, NOTE, "ML")
    s.luminaire(444, 1110, 22); s.text("Luminaire", 480, 1110, 21, NOTE, "ML")
    s.circle(676, 1110, 22, "E-FIRE"); s.text("Smoke / CO alarm", 712, 1110, 21, NOTE, "ML")
    s.box(990, 1090, 1050, 1130, "E-DEVC"); s.text("Dedicated equipment circuit", 1065, 1110, 21, NOTE, "ML")
    s.line(124, 1185, 180, 1150, "E-DEVC"); s.text("Homerun to LP-03 with circuit number", 200, 1168, 21, NOTE, "ML")
    s.text("CIRCUIT DESIGN NOTES", 100, 1245, 28, TXT, "ML", True)
    s.lines(["1. Two 20 A small-appliance branch circuits serve the kitchen countertop receptacles, 210.11(C)(1) and 210.52(B).",
             "2. Ducted central heat pump invokes NYC EC 210.52(J) exception; no separate A/C receptacle circuits in living, bedroom, dining rooms.",
             "3. Countertop receptacles placed so no point along the wall line is more than 24 in. from a receptacle, 210.52(C).",
             "4. GFCI protection at kitchens, bathrooms, laundry areas and within 6 ft of a sink, 210.8(A).",
             "5. Bathroom receptacles on a dedicated 20 A circuit, 210.11(C)(3).",
             "6. AFCI per 210.12(A), less the NYC exception for kitchen and laundry-equipment outlets in multifamily",
             "    dwellings over three stories (NYC EC 210.12(A) Exception No. 2), which this eight-story building meets.",
             "7. Generic 20 A branch screen at 16 A: homeruns No. 12 Cu to 38.8 ft, No. 10 Cu to 61.6 ft, No. 8 Cu to 97.8 ft,",
             "    holding the 2% branch allocation of the NYC mandatory 5% service-to-outlet limit. EGC upsized with the circuit, 250.122(B).",
             "8. Smoke and CO alarms interconnected on an unswitched circuit, coordinated with the adopted fire code."],
            100, 1305, 50, 22, NOTE)
    return s.finish(OUT / "E-201_Typical_Unit_Power_Plan.dxf")


# --------------------------------------------------------------------------
def e001():
    s = Sheet("E-001", "COVER, DRAWING INDEX\nAND KEY RESULTS", "NONE", 0.0125, 1,
              "Manuscript Tables 1–4")
    s.set_image_height(1840)
    s.text("ELECTRICAL SERVICE DESIGN - CONCEPTUAL DRAWING SET", 0, 30, 46, TXT, "ML", True)
    s.text("28-dwelling, eight-storey all-electric multifamily building, New York City (hypothetical case study)", 0, 95, 28, NOTE, "ML")
    s.text("208Y/120 V, 3Ø 4W service · 1,600 A MSB-1 (optional method, NEC 220.84) · 125 kW GEN-1", 0, 140, 28, NOTE, "ML")

    def table(x, y, title, cols, widths, rows, h=20, dy=40):
        s.text(title, x, y - 6, 28, TXT, "ML", True)
        y += 50
        tot = sum(widths)
        s.line(x, y - 25, x + tot, y - 25, TAB, MED)
        cx = x
        for c, w in zip(cols, widths):
            s.text(c, cx + 10, y, h, TAB, "ML", True)
            cx += w
        s.line(x, y + 22, x + tot, y + 22, TAB)
        for r, row in enumerate(rows):
            yy = y + (r + 1) * dy
            cx = x
            for v, w in zip(row, widths):
                s.text(v, cx + 10, yy, h, TAB, "ML")
                cx += w
        s.line(x, y + len(rows) * dy + 22, x + tot, y + len(rows) * dy + 22, TAB, MED)

    table(0, 230, "DRAWING INDEX", ["Sheet", "Title", "Manuscript"], [150, 680, 230],
          [("E-001", "Cover, drawing index and key results", "Tables 1–4"),
           ("E-100", "Ground storey service level plan", "Figure 2"),
           ("E-101", "Typical residential floor plan, levels 2-8", "Figure 1"),
           ("E-201", "Typical two bedroom unit power plan", "Figure 6"),
           ("E-501", "Building electrical riser", "Figure 5"),
           ("E-601", "Normal power one line diagram", "Figure 4"),
           ("E-602", "Emergency and standby one line diagram", "Figure 8")])
    table(1150, 230, "SERVICE LOAD - TWO PERMITTED ARTICLE 220 METHODS",
          ["Measure", "Basis", "Optional", "Standard"], [440, 300, 190, 190],
          [("Dwelling contribution", "220.84 or Part III", "274.2 kVA", "352.8 kVA"),
           ("House and common contribution", "Part III", "226.4 kVA", "226.4 kVA"),
           ("Total service demand", "Sum", "500.6 kVA", "579.3 kVA"),
           ("Service current at 208 V", "S/(√3·V)", "1,389 A", "1,608 A"),
           ("Frame carried", "Next viable concept", "1,600 A", "2,000 A")])
    table(0, 720, "DWELLING UNIT LOADS (NEC 220.82)", ["Unit", "Area", "Connected", "220.82 load", "Feeder"],
          [250, 170, 190, 210, 140],
          [("One bedroom", "732 ft²", "27.7 kVA", "18.5 kVA", "100 A"),
           ("Two bedroom", "996 ft²", "29.7 kVA", "20.0 kVA", "100 A"),
           ("Three bedroom", "1,236 ft²", "33.6 kVA", "22.3 kVA", "125 A")])
    table(1150, 720, "SENSITIVITY OF THE SERVICE RESULT (spare vs 1,600 A)", ["Case", "kVA", "A", "Spare", "Frame"],
          [520, 130, 130, 150, 170],
          [("Base optional method", "500.6", "1,389", "13.2%", "1,600 A"),
           ("Dwelling areas plus 5%", "501.8", "1,393", "12.9%", "1,600 A"),
           ("Managed charging at 36 kW", "512.6", "1,423", "11.1%", "1,600 A"),
           ("Domestic hot water plus 20 kW", "520.6", "1,445", "9.7%", "1,600 A"),
           ("Unmanaged charging, six ports", "522.8", "1,451", "9.3%", "1,600 A"),
           ("Central A/C exception unavailable", "545.6", "1,515", "5.3%", "1,600 A"),
           ("Standard Article 220 method", "579.3", "1,608", "-0.5%", "2,000 A")])
    table(0, 1060, "DWELLING FEEDER SCHEDULE (2.44% feeder allocation)", ["Feeder", "Levels", "Phase", "EGC", "Reason"],
          [250, 130, 160, 160, 320],
          [("One bedroom", "2 to 4", "No. 3 Cu", "No. 8 Cu", "Ampacity and drop"),
           ("One bedroom", "5 to 6", "No. 2 Cu", "No. 6 Cu", "Voltage drop increase"),
           ("One bedroom", "7 to 8", "No. 1 Cu", "No. 4 Cu", "Voltage drop increase"),
           ("Two bedroom", "2 to 3", "No. 3 Cu", "No. 8 Cu", "Ampacity and drop"),
           ("Two bedroom", "4 to 5", "No. 2 Cu", "No. 6 Cu", "Voltage drop increase"),
           ("Two bedroom", "6 to 8", "No. 1 Cu", "No. 4 Cu", "Voltage drop increase"),
           ("Three bedroom", "2 to 6", "No. 1 Cu", "No. 6 Cu", "Ampacity and drop"),
           ("Three bedroom", "7 to 8", "1/0 Cu", "No. 4 Cu", "Voltage drop increase")])
    s.text("GENERAL NOTES", 1150, 1350, 28, TXT, "ML", True)
    s.lines(["1. Hypothetical building; no site, utility ruling or flood elevation. Not for permit.",
             "2. Available fault current assumed 65 kA at the service, pending utility data.",
             "3. Neutral treated as current carrying (80% adjustment); 5 sets 500 kcmil = 1,720 A.",
             "4. NYC EC 210.19(A), 215.2(A)(1): 5% combined drop, service to farthest outlet.",
             "5. Service 0.56%, feeder 2.44%, branch 2.00% of the 5% path budget.",
             "6. Generator connected load 87.6 kW / 99.8 kVA; 125 kW carried conceptually.",
             "7. Final ratings require utility data, selected equipment and a coordination study."],
            1150, 1410, 42, 20, NOTE)
    return s.finish(OUT / "E-001_Cover_Index.dxf")


if __name__ == "__main__":
    for f in (e001, e100, e101, e201, e501, e601, e602):
        print("wrote", f())
