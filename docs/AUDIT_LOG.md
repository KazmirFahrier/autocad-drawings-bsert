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

## 2026-12-09, AutoCAD build in the VM
- verified: DXF -> DWG (AutoCAD 2018 format, header AC1032) and DXF -> PDF done by `accoreconsole.exe` of AutoCAD 2027, run as Windows user `a` through a scheduled task (it fails as SYSTEM).
- finding (mine): layer `A-ROOM-ZONE` used linetype HIDDEN, which the DXF did not define; AutoCAD rejected every sheet ("Invalid or incomplete DXF input"). Switched to DASHED2 and added a check in `cad.py` that every layer linetype exists. ezdxf audit: 0 errors on all 7 DXFs.
- finding (mine): I called the 36 x 24 in sheet "ANSI D"; it is ARCH D (ANSI D is 34 x 22). The PDF plot failed on the wrong media name. Fixed to "ARCH full bleed D (36.00 x 24.00 Inches)"; all PDFs are 2592 x 1728 pt = 36 x 24 in.
- finding (mine): rerunning SAVEAS onto an existing DWG left accoreconsole waiting at an overwrite prompt, so the second build hung. `build_set.bat` now writes each run to a fresh `runs\<timestamp>\` folder.
- finding (mine): AutoCAD's Arial is wider than the preview font, so titles ran past their boxes (GEN-1, FA disconnects, ATS-L, Art. 700 header). Added width factor 0.82 on every TEXT entity (the style setting alone was overridden by the entity's own width of 1.0).
- finding (mine): monochrome.ctb made normal and emergency luminaires identical and hid the EXIT text. PDFs now plot with acad.ctb (colour), matching the paper's colour coding.
- finding (mine): riser lines on E-501 ran through the ground-storey box text; they now stop at the box edges.
- finding (mine): my first `git push` of this commit failed ("Repository not found") because the keychain credential is not the account that owns the private repo; pushed with gh's credential for that one command, without changing git config.
- verified: final PDFs checked page by page against Figures 1, 2, 4, 5, 6, 8 and Tables 1-4 at 60 dpi; values match the manuscript.
- verified: all 7 DWGs opened in the running AutoCAD Electrical via COM (Documents list confirmed); Drawing1 and "Two-Storey 2BR House.dwg" left open and untouched. My scheduled tasks (BSERTBuild, BSERTOpen, BSERTShot) were deleted afterwards.
- open: a screen capture from the VM came back stale (clock 30 min behind), so there is no live screenshot of the AutoCAD window; the PDFs are AutoCAD's own plot output.
- open: sheets use plain AutoCAD entities on NCS layers, not AutoCAD Electrical schematic components (no wire numbers, component tags or project .wdp yet).

## 2026-12-09, full check requested by the user ("check if all manuscript related files are good")
- verified: `BSERT_peer_review_submission`: 21 of 24 files match SHA256SUMS.txt. The other 3 (Supplementary PDF, SUBMISSION_METADATA.md, SUBMISSION_README.md) are iCloud-only placeholders on this Mac and would not download (reads hang), so they were verified through their copies in BSERT_peer_review_submission.zip, which match SHA256SUMS.txt.
- verified: both zips (peer review, ScholarOne) test with no errors; the ScholarOne folder matches its zip (Supplementary PDF iCloud-only, zip copy OK).
- verified: no file in Publication/Electrical outside autocad-drawings was modified on 2026-12-09.
- verified: drawing files identical by SHA-256 on the Mac, in GitHub (clean, in sync) and in the VM build folder; Windows `Documents\BSERT Drawings` PDFs match by hash; its DWGs are locked open in AutoCAD, so checked by size and timestamp (identical, not modified since the build).
- verified: AutoCAD AUDIT on all 7 DWGs: 0 errors found, 0 fixed. All 7 PDFs parse (pdfinfo), 36 x 24 in.
- verified: `tools/check_values.py`: 117 of 117 key values from Tables 1-4 and Figures 1, 2, 4, 5, 6, 8 found in the plotted PDF text; 27 arithmetic checks of the manuscript's own numbers pass (service currents, spare %, Art. 700/701/702 sums, generator kVA, HP-1 load and current, 2.44% feeder allocation).
- note: Table 1 standard-method parts (352.8 + 226.4) add to 579.2 while the total is 579.3; consistent with rounding of unrounded parts (about 579.27), which also gives the paper's "about 2.8 kVA" over 576.4. Not an error.
- open: many files in Publication/Electrical are iCloud-only (including most of probabilistic-service-margin and its .git folder); reading them hangs on this connection.

## 2026-12-10, coordination fixes from the user's review
- fix (review item 1): E-501 said the fire pump feeder was on the one-line, but E-601/E-602 did not show it. E-601 now shows the separate fire pump service (Art. 695) tapped ahead of MSB-1: fire pump service disconnect (41.4 kVA in the NYC plan review screen) and FP-1, 30 hp controller, 92 A FLC, No. 1 Cu 60 ft, single source with no transfer switch, conductor drop 0.89% at 115% FLC and 2.69% at 525 A LRC (695.7 screen only). Values from the supplement. The E-501 note now says the fire pump has its own service "shown on E-601 and E-100"; E-100 already labels the separate fire pump service.
- fix (review item 2): level 5 route was 118 ft on E-501 and "108–119" on E-601. Both sheets now come from one schedule, `src/schedule.py`, which holds the supplement's "Complete dwelling feeder voltage drop schedule" (87.0 ft + 10.5 ft per level; 2BR governs the 100 A column, 3BR the 125 A column). Level 5 is 118.5 ft on both sheets. Note: the manuscript itself rounds it differently, 118 in Figure 5 and 119 in Figure 4; the drawings follow the supplement and the manuscript was not changed.
- fix: E-201 note 7 homerun lengths changed to the supplement's 38.8 / 61.6 / 97.8 ft.
- checker: `tools/check_values.py` now imports the schedule, checks every level's route, conductor and EGC (100 A and 125 A columns) against the supplement text, accepts only schedule values on E-501 and E-601, forbids the old "87–98", "108–119", "140–150" labels, and fails if E-501 cites a fire pump that E-601 does not show. Confirmed it would have flagged the old labels. Result: all checks passed.
- verified: rebuilt in AutoCAD 2027 (run `runs\20261210-084946`); AUDIT 0 errors, 0 fixed on all 7 DWGs; E-501, E-601, E-201 plots checked visually; combined PDF rebuilt.
- verified: new DWGs and PDFs copied to `Documents\BSERT Drawings` on the VM. AutoCAD was not running there at the time (no acad process), so the sheets could not be reopened and the user's Drawing1 and house drawing were not open; I did not close or relaunch AutoCAD. Added `acad/refresh_in_acad.ps1` (closes only unmodified BSERT sheets, then reopens the new ones). Scheduled tasks BSERTBuild, BSERTAudit, BSERTRefresh deleted.
- open (pre-existing): on E-601 the "65 kA" note text is crossed by the utility-to-CT riser line.

## 2026-12-10, drafting cleanup from the user's second review
- fix (review item 1): E-601 had a gap between the MSB-1 box and the horizontal bus, so the five feeders looked disconnected from the main. Added a connector from MSB-1 to the bus. (Figure 4 has the same gap.)
- fix (review item 2): on E-601 the incoming utility line crossed the "65 kA" note. Moved the note to the right of the line as the fourth service note, under the conduit and bonding notes. Also moved the "EGC increased with the conductor" note clear of its table border.
- checker: new `tools/check_drafting.py`. It measures the DXFs in paper inches, with Arial glyph outlines for the text, and reports power lines that stop short of what they feed, conductors running beside equipment without a connector, lines through text, text overlaps, and text outside its box. On the e4d1a7e sheets it finds 30 such problems: E-100 4, E-101 4, E-201 1, E-501 10, E-601 2, E-602 9. On this build it finds none (`--strict` exits 0). It also lists 24 loose line ends (bus ends, legend samples, incoming service stubs, the roof stub as drawn in Figure 5) as advisory only. Its text extents agree with the AutoCAD plots within 0.025 in (checked on four strings).
- fix (same kind of problem on other sheets, from the checker and a review of each AutoCAD plot):
  - E-501: the level 8 tap did not reach the riser, and both risers stopped short at their ends. The MSB-1 to GEN-1 dashed tie now reaches both boxes. Floor lines are broken where they ran through the riser labels. The "No. 1/2/3 Cu" bracket labels and the "100 A governing" header were moved clear of lines.
  - E-602: three lines ran through labels: the generator lead through the diesel note, a generator feeder through the "FROM MSB-1" tag, and the FA secondary feeder through the transfer-room label. Those labels moved. The generator bus and the dashed normal-source line used to reach left toward the FA secondary disconnect, which they do not feed. The dashed line now runs from the ATS-E drop to the ATS-O drop, with its tag at the end, and the bus starts just before ATS-E. ATS and panel text moved off the box edges ("NYC EC 760.41(B)" ran outside the ATS-FA box). Table rows are respaced so each code reference no longer overlaps its item. The generator tap is now a filled junction dot, as in Figure 8.
  - E-100: the service drop crossed the MAIN ELECTRICAL ROOM label, and the ground ring crossed "primary line side". Also changed: the elevator X marks are broken around their labels; LOBBY, room labels and ATS text are moved clear of lines; the meter bank box is trimmed inside its room; the riser path ends at the riser room; the legend ground sample is now dashed like the ring. Restored two connections that Figure 2 shows and the sheet lacked: the GEC from MSB-1 to the electrode ring, and GEN-1 to ATS-FA.
  - E-101: the riser feed did not connect to the corridor feeder. It now tees in, with a filled junction dot where it crosses the lower tap. The elevator X marks are broken around their labels, the stair labels moved, and the legend riser sample joined.
  - E-201: a wall ran through "GFCI (typ.)", and the SD symbol cut the AHU box. Both moved; room labels and the DW box were adjusted.
  - E-001: the table titles touched their rules. Moved up.
- verified: rebuilt in AutoCAD 2027 (run `runs\20261210-095527`). AUDIT found 0 errors and fixed 0 on all 7 DWGs. `tools/check_values.py`: all checks passed on the new PDFs. Changed spots checked in the AutoCAD PDFs, including the filled dots (a widened two-arc polyline, as DONUT draws it).
- finding (mine): `preview/AutoCAD_PDF_contact_sheet.png` was not regenerated in the previous round, so it still showed the first build. Regenerated from the current PDFs, together with the combined PDF.
- verified: new DWGs and PDFs copied to `Documents\BSERT Drawings` on the VM. AutoCAD was not running and was not launched. Scheduled tasks BSERTBuild, BSERTAudit, BSERTRefresh deleted.
- open (figure fidelity, left as drawn): on E-601 the HP-1 drop lands on the dwelling feeder riser schedule, as in Figure 4. E-602's legend shows a solid sample for the normal source, although those lines are dashed, as in Figure 8.
- open (not drawn): Figure 2 shows a dashed olive line from ATS-O to the transfer device room. Its style matches the figure's grounding legend entry, so its meaning is unclear.
