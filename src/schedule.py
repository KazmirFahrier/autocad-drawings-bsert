"""Single source for the dwelling feeder schedule used on E-501 and E-601 and by the checker.

Values from the supplementary calculation file, "Complete dwelling feeder voltage drop schedule":
route lengths are 87 ft at level 2 plus 10.5 ft per level. The 100 A columns are the governing
two bedroom feeder; the 125 A columns are the three bedroom feeder.
"""
# level: (route ft, 100 A phase, 100 A EGC, 125 A phase, 125 A EGC)
FEEDERS = {
    2: (87.0, "No. 3", "No. 8", "No. 1", "No. 6"),
    3: (97.5, "No. 3", "No. 8", "No. 1", "No. 6"),
    4: (108.0, "No. 2", "No. 6", "No. 1", "No. 6"),
    5: (118.5, "No. 2", "No. 6", "No. 1", "No. 6"),
    6: (129.0, "No. 1", "No. 4", "No. 1", "No. 6"),
    7: (139.5, "No. 1", "No. 4", "1/0", "No. 4"),
    8: (150.0, "No. 1", "No. 4", "1/0", "No. 4"),
}


def route(level):
    return f"{FEEDERS[level][0]:.1f} ft"


def groups():
    """Consecutive levels with identical conductors, as (level label, route label, sizes...)."""
    out, run = [], []
    for lv in sorted(FEEDERS):
        if run and FEEDERS[lv][1:] != FEEDERS[run[0]][1:]:
            out.append(run); run = []
        run.append(lv)
    out.append(run)
    rows = []
    for g in out:
        a, b = g[0], g[-1]
        lvl = f"{a}" if a == b else f"{a}–{b}"
        rt = f"{FEEDERS[a][0]:.1f}" if a == b else f"{FEEDERS[a][0]:.1f}–{FEEDERS[b][0]:.1f}"
        rows.append((lvl, rt) + FEEDERS[a][1:])
    return rows
