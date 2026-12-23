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

E-100, E-601 and E-602 show MSB-1 as the normal source of ATS-E, ATS-L and ATS-O.
The service calculation carries the 149.1 kVA house allowance once across its distribution panels.
E-601 identifies the portion assigned to HP-1 and the allocations pending circuit data.
The [house load reconciliation](docs/house-load-reconciliation.md) traces the normal panel for
each group and distinguishes generator operating loads from normal demand. E-501 draws one riser for
each of those panels. Deliberate departures from the manuscript figures are documented in the
[audit log](docs/AUDIT_LOG.md).

## Pipeline
1. `src/sheets.py` writes `dxf/*.dxf` (AutoCAD 2018 DXF, inches, ARCH D 36x24 border and title block,
   NCS-style layers such as `E-POWR-NORM`, `E-POWR-EMER`, `E-POWR-LRSB`, `E-POWR-OPSB`, `A-WALL`).
   Plans are drawn at true size in inches; diagrams at 1:1 paper size.
   Colour, linetype and lineweight come from the layer: main equipment and buses are on companion layers
   such as `E-POWR-NORM-MAIN` and `E-POWR-NORM-BUSS`. The revision table in the title block is `REVISIONS`
   in `src/cad.py`.
2. `src/preview.py` renders `preview/*.png` for checking without AutoCAD.
3. In the Windows VM, `acad\build_set.bat` uses AutoCAD's headless `accoreconsole.exe` to save
   each sheet as DWG (`acad\to_dwg.scr`) and plot a colour PDF with DWG To PDF on ARCH D
   (`acad\to_pdf.scr`). Each run goes to a fresh `runs\<timestamp>\` folder, because accoreconsole
   stalls at an overwrite prompt. It must run as the logged-in user, not SYSTEM:
   `acad\start_build.bat` registers a scheduled task (`acad\run_build_task.ps1`) that does that.
4. `acad\open_task.bat` copies the last run to `Documents\BSERT Drawings` and opens every sheet in the
   running AutoCAD Electrical through COM (`acad\open_in_acad.ps1`). After a rebuild,
   `acad\refresh_task.bat` first closes the BSERT sheets that are open and unmodified, then does the same.
5. `acad\audit_all.bat` runs AutoCAD AUDIT (report only, no fixes) on every DWG of the last run.

From the Mac, files go in and out with UTM's guest agent:
`utmctl file push "Windows 11 AutoCAD" 'C:\Users\Public\BSERT\...' < file`, `utmctl file pull ...`,
and `utmctl exec "Windows 11 AutoCAD" --cmd 'C:\...\x.bat'`.

Built outputs from AutoCAD 2027 are kept in `dwg/` and `pdf/`.

```
python3 -m venv venv && venv/bin/pip install ezdxf matplotlib
cd src && ../venv/bin/python sheets.py ../dxf && ../venv/bin/python preview.py ../dxf ../preview
```

## Checks
- `tools/check_values.py` reads the plotted PDFs (`pdftotext`) and checks the key values against the
  manuscript tables and figures and the supplement's feeder schedule (`src/schedule.py`).
- `tools/check_drafting.py [dxf_dir] [--json out.json] [--strict]` checks the drafting on the DXFs, in
  paper inches: power lines that stop short of what they feed (GAP), conductors that run beside equipment
  without a connector (PARALLEL), lines through text (CROSS), text on text (OVERLAP) and text outside its
  box or the border (EDGE). Loose line ends and tight text clearances are listed as advisory.
  It needs the Arial TrueType fonts (macOS or Windows).

The revised panel allocations are documented in the house load reconciliation above.
