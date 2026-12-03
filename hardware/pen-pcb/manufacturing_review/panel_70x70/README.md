# 70 x 70 mm assembly panel — for JLCPCB preliminary review and quote

Revision 0.3 candidate board, 4 boards per panel. **Not released for production**: see "Status of the pre-authorization items" below.

## Upload

| JLCPCB step | File |
|---|---|
| Gerber | `sentorin_pen_panel_gerbers.zip` |
| BOM | `BOM_JLCPCB_panel.csv` |
| Pick and place (CPL) | `CPL_JLCPCB_panel.csv` |
| Assembly drawing (attach or send if asked) | `assembly_drawing.pdf` |

`BOM_full_with_sources.csv` has manufacturer part numbers and notes for your records; don't upload it.

## Order settings

- 2 layers, FR-4, 0.8 mm, 70 x 70 mm, delivery format **panel by customer** (1 design, 4 pieces per panel).
- **Standard PCBA**, assembly on **both sides** (Economic does not do double-sided).
- Edge rails, fiducials and tooling holes: **added by customer** (they are in the files).
- U1 (BC832) has no LCSC number: supply the modules yourself or ask JLCPCB to source them. Mouser stocks BC832 and BC832-p.
- On the BOM page, confirm every line matched the LCSC number given (JLCPCB's stock is separate from LCSC's). If L1 shows a shortage, pre-order it or ask before accepting a substitute.
- If JLCPCB offers a parts-placement confirmation step, take it, and check Q1 and U1 in their preview.

## Order remark (paste into JLCPCB's remark field)

> Double-sided assembly. Please assemble and reflow the BOTTOM side first (C1, C2, C3, L1, L2, Q1), then the TOP side (U1) last. U1 is a Fanstel BC832 module supplied by me: it must not go through a reflow upside down (Fanstel spec: maximum 2 reflow cycles, no opposite-side reflow). Pin 1 and orientation of U1 are shown in the attached assembly drawing. Panel by customer: please keep the mouse bites and frame as designed. Print the order number at the JLCJLCJLCJLC text on the frame. Do not substitute L1 without asking: it must be 10 uH, rated at least 50 mA.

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
| Rebuild check | Regenerated Gerbers compared layer by layer with the previous ones: pixel-identical |

Re-run DRC in your KiCad on `panel/sentorin_pen_panel.kicad_pcb`: your version caught an edge error before that mine did not.

## Depaneling (separating the boards)

Distances from the break lines, measured on the board: the BC832 body is 0.25 mm behind the front tab, its pin 1 and 16 lands 0.38 mm; C2 (47 uF 0805) is 0.88 mm from the rear tab and Q1's drain pad 0.72 mm. Bending the panel to snap the tabs would flex the board under the module's solder joints and next to C2, so **cut, don't snap**.

1. Program and test each board while it is still in the panel: the SWD, VDD and GND test pads on the bottom are all reachable.
2. Lay the panel flat on a bench. Cut each tab in the middle of the 2 mm gap with flush cutters. This frees the board without bending it.
3. Trim the remaining stub at the mouse-bite line, flat face of the cutters toward the board, then file or sand flush. The rear end must be flat: it faces the battery stack.
4. Never twist the panel, snap tabs by hand, or hold a board by the module.
5. Inspect each board: solder fillets visible on all 16 edge pins of U1 (the 0.30 mm land extension shows them), no cracks on C1/C2, and resistance VDD to GND not a short (a cracked 47 uF capacitor usually fails short). Then a current-draw check on battery power.

C1/C2 are already oriented with their long axis parallel to the rear break line, the less stressful direction.

## Things to know

- **Rotations.** Bottom-side angles use the JLCPCB convention (180 minus the KiCad angle), the same rule KiKit 1.8 and KiBot apply. No per-package corrections are applied. The capacitors and inductors don't care; **Q1 (polarised) and U1 must be checked** in JLCPCB's preview.
- **Hole-to-copper.** At the rear end the mouse-bite holes are about 0.25 mm from the battery pads. JLCPCB's review will say if they want more.
- **No board-level fiducials.** The boards are too small; the panel fiducials serve instead.

## Status of the pre-authorization items

| Item | Status |
|---|---|
| L1 (10 uH) | Resolved: no substitution. C87216 is the designed part (Taiyo Yuden LBMF1608T100K, 80 mA). Taiyo Yuden renamed it LSQBB160808T100K and the old number is heading to end of life; use the new number for later orders. |
| L2 (15 nH) | The one substitution: Murata LQG15HS15NJ02D (C86059) replaces obsolete Taiyo Yuden HK100515NJ-T. Same value and size, 450 mA vs 300 mA. |
| Assembly order / module reflow | Resolved in the files: order remark and assembly drawing above. |
| U1 orientation (no silkscreen, consigned part) | Resolved: `assembly_drawing.pdf` marks pin 1 and the antenna end. |
| Depaneling | Resolved: procedure above. |
| BC832 hardware revision and BC832 vs BC832-p | **Open, needs Fanstel/Mouser.** Fanstel's current datasheet covers both, with B3/C3 as the DC/DC pins (V1 pinout), but does not say how to identify V1 or state that BC832-p has identical pads. |
| 0.30 mm edge-land extension | **Open, needs Fanstel or JLCPCB.** Fanstel publishes no land-pattern dimensions; their evaluation board uses 0.65 mm. |
| Module MSL / bake | **Open, ask Fanstel** (not stated in the datasheet). |
| Bore, battery pulse, antenna, NFC | Open: physical tests. |

## Regenerating

From `hardware/pen-pcb`: `python3 generator/build_panel.py` (KiCad 7 and `pip install kikit==1.6.0`; KiKit 1.7+ needs KiCad 9).
Panel settings are in `panel/panel.json`.
