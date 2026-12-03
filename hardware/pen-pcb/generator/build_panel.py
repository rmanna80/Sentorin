#!/usr/bin/env python3
"""
Build the 70 x 70 mm JLCPCB panel and its review package from the single board.

  python3 generator/build_panel.py            (run from hardware/pen-pcb)

Needs KiCad 7 (pcbnew Python module) and KiKit 1.6.x (`pip install kikit==1.6.0`).
KiKit 1.7+ uses KiCad 9 layer numbering and does not work with KiCad 7.

Steps
 1. KiKit panelizes smartpen.kicad_pcb using panel/panel.json.
 2. Gerbers via KiKit's JLCPCB plot settings; plated and non-plated holes in separate drill files.
 3. Panel BOM and CPL with unique designators (C1_0 ... C1_3) in JLCPCB column format.
    Bottom-side rotation uses the JLCPCB convention (180 - KiCad angle). No per-package corrections.
 4. Self-checks: outline size read back from the Gerber, hole counts, CPL points inside their pads.
"""
import csv, os, re, shutil, subprocess, sys, tempfile, zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent          # hardware/pen-pcb
PANEL_DIR = HERE / "panel"
PANEL_PCB = PANEL_DIR / "sentorin_pen_panel.kicad_pcb"
OUT = HERE / "manufacturing_review" / "panel_70x70"

# Part data per original designator. Verified LCSC numbers; U1 deliberately has none.
PARTS = [
    # comment, original designators, footprint, LCSC, manufacturer, MPN, notes
    ("47uF 6.3V X5R 20%", ["C1", "C2"], "C_0805_2012Metric", "C77072", "Murata", "GRM21BR60J476ME15L",
     "LCSC C77072. One distributor (TTI) lists end of life: check stock at order time."),
    ("100nF 16V X7R 10%", ["C3"], "C_0402_1005Metric", "C1525", "Samsung Electro-Mechanics", "CL05B104KO5NNNC",
     "LCSC C1525, JLCPCB basic part."),
    ("10uH 80mA 0603", ["L1"], "L_0603_1608Metric", "C87216", "Taiyo Yuden", "LBMF1608T100K (new number LSQBB160808T100K)",
     "LCSC C87216. 10 uH +/-10 %, 80 mA, 360 mOhm. No substitution: same part as designed. Taiyo Yuden renumbered it "
     "LSQBB160808T100K; the old number is moving to end of life, use the new one for future orders. Reject any "
     "JLCPCB-suggested alternative that is not 10 uH or is rated under 50 mA (Nordic minimum)."),
    ("15nH 5% 0402", ["L2"], "L_0402_1005Metric", "C86059", "Murata", "LQG15HS15NJ02D",
     "LCSC C86059. Replaces obsolete Taiyo Yuden HK100515NJ-T."),
    ("AO3401A P-MOSFET", ["Q1"], "SOT-23", "C15127", "Alpha & Omega Semiconductor", "AO3401A",
     "LCSC C15127. Polarised: confirm orientation in JLCPCB's placement preview (pin 1 = gate)."),
    ("BC832 V1 BLE module", ["U1"], "BC832_V1_pen", "", "Fanstel", "BC832 (hardware V1)",
     "No LCSC number on purpose: supplied by customer. Not EV-BC832 (C17479822, the evaluation board). "
     "Fanstel lists BC832-p (approtect, same datasheet) for new designs; Mouser stocks both. "
     "Reflow max 2 cycles, must not be reflowed upside down: assemble bottom side first, U1 last. "
     "Pin 1 and orientation: see assembly_drawing.pdf."),
]
BY_REF = {r: p for p in PARTS for r in p[1]}


def run_kikit(args):
    env = dict(os.environ)
    try:
        import wx  # noqa: F401  (KiKit only needs wx.DisableAsserts when run headless)
    except Exception:
        stub = Path(tempfile.mkdtemp()) / "wx"
        stub.mkdir()
        (stub / "__init__.py").write_text("def DisableAsserts():\n    pass\n")
        env["PYTHONPATH"] = str(stub.parent) + os.pathsep + env.get("PYTHONPATH", "")
    res = subprocess.run(["kikit", *args], env=env, capture_output=True, text=True)
    err = "\n".join(l for l in res.stderr.splitlines() if "UserWarning" not in l and "parse" not in l)
    if res.returncode != 0 or "An error occurred" in err:
        sys.exit(f"kikit {' '.join(args)} failed:\n{err}")


def main():
    import pcbnew
    from kikit.export import gerberImpl, exportSettingsJlcpcb
    from kikit.fab.common import footprintPosition

    def jlc_rotation(fp):
        # KiCad mirrors bottom-side footprints, JLCPCB does not: bottom angle = 180 - KiCad angle.
        # Same rule as KiKit 1.8 (MirrorBottom) and KiBot (mirror_bottom) for JLCPCB.
        a = fp.GetOrientation().AsDegrees()
        return (180 - a) % 360 if fp.IsFlipped() else a % 360

    # 1. panel
    for f in PANEL_DIR.glob("sentorin_pen_panel.*"):
        f.unlink()
    run_kikit(["panelize", "-p", str(PANEL_DIR / "panel.json"), str(HERE / "smartpen.kicad_pcb"), str(PANEL_PCB)])
    board = pcbnew.LoadBoard(str(PANEL_PCB))

    # 2. gerbers + separate PTH / NPTH drill files
    gdir = OUT / "gerber"
    shutil.rmtree(gdir, ignore_errors=True)          # only generated files; README and drawings in OUT are kept
    OUT.mkdir(parents=True, exist_ok=True)
    gerberImpl(str(PANEL_PCB), str(gdir), settings={**exportSettingsJlcpcb, "MergeNPTH": False})
    keep = re.compile(r"\.(gtl|gbl|gts|gbs|gtp|gbp|gto|gbo|gm1|drl|gbrjob)$")
    zpath = OUT / "sentorin_pen_panel_gerbers.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(gdir.iterdir()):
            if keep.search(f.name) and "CmtUser" not in f.name:
                z.write(f, f.name)

    # 3. BOM + CPL
    aux = board.GetDesignSettings().GetAuxOrigin()
    rows, placed = [], {}
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        base = ref.rsplit("_", 1)[0]
        if base not in BY_REF:
            continue
        pos = footprintPosition(fp, aux, (0, 0, 0))
        x, y = pcbnew.ToMM(pos.x), -pcbnew.ToMM(pos.y)
        rot = jlc_rotation(fp)
        side = "Bottom" if fp.IsFlipped() else "Top"
        rows.append((ref, x, y, side, rot))
        placed.setdefault(base, []).append(ref)

    key =lambda r: tuple(int(t) if t.isdigit() else t for t in re.split(r"(\d+)", r))
    rows.sort(key=lambda r: key(r[0]))
    with open(OUT / "CPL_JLCPCB_panel.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        for ref, x, y, side, rot in rows:
            w.writerow([ref, f"{x:.3f}mm", f"{y:.3f}mm", side, f"{rot % 360:.0f}"])
    with open(OUT / "BOM_JLCPCB_panel.csv", "w", newline="") as f, \
         open(OUT / "BOM_full_with_sources.csv", "w", newline="") as g:
        w, w2 = csv.writer(f), csv.writer(g)
        w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
        w2.writerow(["Comment", "Designator", "Qty per panel", "Footprint", "LCSC Part #", "Manufacturer",
                     "Manufacturer part number", "Notes"])
        for comment, refs, fpname, lcsc, mfr, mpn, notes in PARTS:
            des = sorted((d for r in refs for d in placed.get(r, [])), key=key)
            w.writerow([comment, ",".join(des), fpname, lcsc])
            w2.writerow([comment, ",".join(des), len(des), fpname, lcsc, mfr, mpn, notes])

    # 4. self-checks
    checks = []
    edge = (gdir / "sentorin_pen_panel-EdgeCuts.gm1").read_text()
    dec = int(re.search(r"%FSLAX\d(\d)Y", edge).group(1))
    pts = [(int(a) / 10 ** dec, int(b) / 10 ** dec) for a, b in re.findall(r"X(-?\d+)Y(-?\d+)", edge)]
    wmm = max(p[0] for p in pts) - min(p[0] for p in pts)
    hmm = max(p[1] for p in pts) - min(p[1] for p in pts)
    checks.append((f"Outline read from Gerber: {wmm:.2f} x {hmm:.2f} mm", wmm >= 70 and hmm >= 70))
    for name, want in (("PTH", {0.3: 32}), ("NPTH", {0.6: 40, 2.0: 3})):
        drl = next(gdir.glob(f"*-{name}.drl")).read_text()
        tools = {t: float(d) for t, d in re.findall(r"^(T\d+)C([\d.]+)", drl, re.M)}
        body = drl.split("%", 1)[1]
        counts, cur = {}, None
        for line in body.splitlines():
            if re.fullmatch(r"T\d+", line):
                cur = tools[line]
            elif line.startswith("X") and cur is not None:
                counts[cur] = counts.get(cur, 0) + 1
        checks.append((f"{name} holes {counts} (expected {want})", counts == want))
    n_boards = len(placed.get("U1", []))
    checks.append((f"{n_boards} boards, {len(rows)} placed parts ({len(rows) // max(n_boards,1)} per board)",
                   n_boards == 4 and len(rows) == 28))
    bad = []
    for ref, x, y, side, rot in rows:
        fp = board.FindFootprintByReference(ref)
        kx, ky = aux.x + pcbnew.FromMM(x), aux.y - pcbnew.FromMM(y)
        bb = fp.GetBoundingBox(False, False)
        if not bb.Contains(pcbnew.VECTOR2I(int(kx), int(ky))):
            bad.append(ref)
    checks.append((f"Every CPL point falls on its footprint ({len(bad)} misses)", not bad))
    fids = [(fp.IsFlipped()) for fp in board.GetFootprints() if "Fiducial" in str(fp.GetFPID().GetLibItemName())]
    checks.append((f"Fiducials: {fids.count(False)} top, {fids.count(True)} bottom", fids.count(False) == 3 and fids.count(True) == 3))
    with open(OUT / "self_checks.txt", "w") as f:
        for text, ok in checks:
            line = f"{'PASS' if ok else 'FAIL'}  {text}"
            print(line)
            f.write(line + "\n")
    if not all(ok for _, ok in checks):
        sys.exit("self-checks failed")


if __name__ == "__main__":
    os.chdir(HERE)
    main()
