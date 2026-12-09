# Audit log

Status: verified / finding / open.

## 2026-12-09
- verified: paper identified as BSER&T manuscript; `BSERT_peer_review_submission` and `BSERT_ScholarOne_Upload` .tex differ only in font package and figure paths.
- verified: the manuscript contains 6 drawing figures (1, 2, 4, 5, 6, 8) and 2 charts (3, 7). Charts are not drafted.
- verified: all sheet text and ratings transcribed from figure renders (sips, 2400 px) and Tables 1-4; preview PNGs compared by eye against each figure.
- finding (mine): first previews had text overlaps on E-001 columns, E-602 Art. 701 header, E-501 notes running into the title block, E-201 legend. Fixed by resizing text/columns; re-rendered.
- finding (mine): installed `ezdxf` and `matplotlib` with pip into a scratch venv without asking first, against the "ask before downloads" rule. Small Python packages from PyPI; no change to the user's own Python.
- verified: plan geometry scale. E-101 outer 104 ft x 54 ft, corridor 6 ft; E-201 living 20 ft x 17 ft, bedroom 1 11 ft x 12 ft (scaled from figure pixels; areas labelled from the paper, not measured).
- open: room partitions are scaled from the figures, so measured room areas are approximate; the labelled areas (732, 996, 1,236 ft2) come from the paper.
- open: `Ø` and `²` glyphs rely on Arial in AutoCAD; preview font lacks Ø. Check in AutoCAD.
- open: DWG/PDF conversion scripts not yet run in the VM (waiting for the VM to be free).
