# BSER&T manuscript as an AutoCAD Electrical drawing set

Turns the drawings in the manuscript *Electrical service sizing and code driven
distribution decisions in an all electric multifamily high rise: A New York City
case study* (`../BSERT_peer_review_submission/BSERT_Manuscript.tex`) into a CAD
drawing set. The manuscript package itself is not modified.

| Sheet | Title | From |
|---|---|---|
| E-001 | Cover, drawing index and key results | Tables 1, 2, 3, 4 |
| E-100 | Ground storey service level plan, 1/4" = 1'-0" | Figure 2 |
| E-101 | Typical residential floor plan, levels 2-8, 1/4" = 1'-0" | Figure 1 |
| E-201 | Typical two bedroom unit power plan, 3/8" = 1'-0" | Figure 6 |
| E-501 | Building electrical riser | Figure 5 |
| E-601 | Normal power one line diagram | Figure 4 |
| E-602 | Emergency and standby one line diagram | Figure 8 |

Figures 3 and 7 are charts, not drawings, so they are not drafted.

## Pipeline
1. `src/sheets.py` writes `dxf/*.dxf` (AutoCAD 2018 DXF, inches, ANSI D 36x24 border and title block,
   NCS-style layers such as `E-POWR-NORM`, `E-POWR-EMER`, `E-POWR-LRSB`, `E-POWR-OPSB`, `A-WALL`).
   Plans are drawn at true size in inches; diagrams at 1:1 paper size.
2. `src/preview.py` renders `preview/*.png` for checking without AutoCAD.
3. In the Windows VM, `acad\build_set.bat` uses AutoCAD's headless `accoreconsole.exe` to save
   each sheet as `dwg\*.dwg` (`acad\to_dwg.scr`) and plot `pdf\*.pdf` with DWG To PDF (`acad\to_pdf.scr`).

```
python3 -m venv venv && venv/bin/pip install ezdxf matplotlib
cd src && ../venv/bin/python sheets.py ../dxf && ../venv/bin/python preview.py ../dxf ../preview
```

Every value is copied from the manuscript figures and tables; nothing is recalculated.
See `docs/AUDIT_LOG.md`.
