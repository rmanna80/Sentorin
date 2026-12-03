# 70 x 70 mm assembly panel — for JLCPCB preliminary review and quote

Revision 0.3 candidate board, 4 boards per panel. **Not released for production**: see "Still open" below.

## Upload

| JLCPCB step | File |
|---|---|
| Gerber | `sentorin_pen_panel_gerbers.zip` |
| BOM | `BOM_JLCPCB_panel.csv` |
| Pick and place (CPL) | `CPL_JLCPCB_panel.csv` |

`BOM_full_with_sources.csv` has manufacturer part numbers and notes for your records; don't upload it.

## Order settings

- 2 layers, FR-4, 0.8 mm, 70 x 70 mm, delivery format **panel by customer** (1 design, 4 pieces per panel).
- **Standard PCBA**, assembly on **both sides** (Economic does not do double-sided).
- Edge rails, fiducials and tooling holes: **added by customer** (they are in the files).
- U1 (BC832) has no LCSC number: supply the modules yourself or ask JLCPCB to source them.
- If JLCPCB offers a parts-placement confirmation step, take it, and check Q1 and U1 in their preview.

## What is in the panel

| Item | Value |
|---|---|
| Panel | 70.0 x 70.0 mm (read back from the Gerber outline) |
| Boards | 4 (2 x 2), each 11.35 x 8.9 mm, 2 mm routed gap all round |
| Tabs | Short ends only (front and rear), so the long sides that set the bore clearance stay clean |
| Mouse bites | 5 holes per tab, 0.6 mm, 1.0 mm pitch (0.4 mm web), holes just outside the board edge |
| Frame | Solid carrier around the boards, at least 20 mm wide on every side |
| Tooling holes | 3 x 2.0 mm non-plated, asymmetric corners |
| Fiducials | 3 on top + 3 on bottom, 1 mm copper, 2 mm mask opening, 3.85 mm from the panel edge |
| Silkscreen | "SENTORIN PEN REV 0.3 - PROTOTYPE PANEL" and "JLCJLCJLCJLC" (tells JLCPCB where to print the order number, so it is not printed on the boards) |
| Drill files | Plated (32 vias, 0.3 mm) and non-plated (40 mouse bites + 3 tooling) in separate files |
| Designators | Unique per board: C1_0 ... C1_3, U1_0 ... U1_3 |

## Checks run

| Check | Result |
|---|---|
| Panel DRC (KiCad 7.0.11) | 0 errors, 0 unconnected pads. 101 "library not configured" notices from the headless install (`panel_drc_report.txt`) |
| Outline size, read from the Gerber file | 70.00 x 70.00 mm |
| Hole counts and sizes, read from the drill files | 32 x 0.3 plated; 40 x 0.6 + 3 x 2.0 non-plated |
| CPL points | All 28 fall inside their own footprint on the panel |
| Fiducials | 3 top, 3 bottom |
| Visual check | Gerbers rendered with gerbv, an independent viewer (`renders/`) |

Re-run DRC in your KiCad on `panel/sentorin_pen_panel.kicad_pcb`: your version caught an edge error before that mine did not.

## Things to know

- **Rotations.** Bottom-side angles use the JLCPCB convention (180 minus the KiCad angle), the same rule KiKit 1.8 and KiBot apply. No per-package corrections are applied. The capacitors and inductors don't care; **Q1 (polarised) and U1 must be checked** in JLCPCB's preview.
- **Tab nubs.** Breaking the boards out leaves up to about 0.3 mm of material in the middle of each short end. Sand the rear end flat: it faces the battery stack and the axial budget is tight.
- **Hole-to-copper.** At the rear end the mouse-bite holes are about 0.25 mm from the battery pads. JLCPCB's review will say if they want more.
- **No board-level fiducials.** The boards are too small; the panel fiducials serve instead.

## Still open before a production order

1. BC832 hardware revision (V1) confirmed with the supplier, and whether BC832-p (Fanstel's module for new designs) has the same pads.
2. Acceptance of the shortened 0.30 mm edge land extension for reflow.
3. 9.5 mm bore measured on real barrels.
4. Battery pulse test, antenna range test and NFC read test on built boards.

## Regenerating

From `hardware/pen-pcb`: `python3 generator/build_panel.py` (KiCad 7 and `pip install kikit==1.6.0`; KiKit 1.7+ needs KiCad 9).
Panel settings are in `panel/panel.json`.
