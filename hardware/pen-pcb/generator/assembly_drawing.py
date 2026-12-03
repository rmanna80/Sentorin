#!/usr/bin/env python3
"""Assembly drawing for the 70 x 70 mm panel (run from hardware/pen-pcb after build_panel.py).

Page 1: one board, top and bottom, with U1 pin 1, antenna end, Q1 pins and pad labels.
Page 2: panel map in CPL coordinates (origin bottom-left, Y up) with board numbers, tabs,
        tooling holes, fiducials and the assembly-order note.
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle, Circle, FancyArrowPatch
import pcbnew

HERE = Path(__file__).resolve().parent.parent
OUT = HERE / "manufacturing_review" / "panel_70x70"
mm = pcbnew.ToMM
X0, X1, HW = -0.25, 11.1, 4.45            # single-board outline (board coordinates)
NOTE = ("ASSEMBLY ORDER: bottom side first (C1 C2 C3 L1 L2 Q1), top side last (U1).\n"
        "U1 (Fanstel BC832, supplied by customer) must not go through reflow upside down: "
        "max 2 reflow cycles, no opposite-side reflow (Fanstel spec).")


def pads(board, side_flipped, mirror):
    out = []
    for f in board.GetFootprints():
        if f.IsFlipped() != side_flipped:
            continue
        for p in f.Pads():
            bb = p.GetBoundingBox()
            x0, x1, y0, y1 = mm(bb.GetLeft()), mm(bb.GetRight()), mm(bb.GetTop()), mm(bb.GetBottom())
            if mirror:
                x0, x1 = -x1, -x0
            out.append((f.GetReference(), p.GetNumber(), x0, x1, y0, y1, p.GetShape() == pcbnew.PAD_SHAPE_CIRCLE))
    return out


def board_view(ax, board, bottom):
    m = -1 if bottom else 1
    xa, xb = sorted((m * X0, m * X1))
    ax.add_patch(Rectangle((xa, -HW), xb - xa, 2 * HW, fill=False, lw=1.5))
    # antenna strip (front 3.2 mm): no copper pour, keep clear
    ant = sorted((m * X0, m * 3.2))
    ax.add_patch(Rectangle((ant[0], -HW), ant[1] - ant[0], 2 * HW, facecolor="none", hatch="////", edgecolor="#9aa4b2", lw=0))
    for ref, num, x0, x1, y0, y1, circ in pads(board, bottom, bottom):
        if circ:
            ax.add_patch(Circle(((x0 + x1) / 2, (y0 + y1) / 2), (x1 - x0) / 2, color="#c8902a"))
        else:
            ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, color="#c8902a"))
    for f in board.GetFootprints():
        if f.IsFlipped() != bottom:
            continue
        ref = f.GetReference()
        c = f.GetPosition(); cx, cy = m * mm(c.x), mm(c.y)
        if ref == "U1":
            bb = f.GetBoundingBox(False, False)
            ux = sorted((m * mm(bb.GetLeft()), m * mm(bb.GetRight())))
            ax.add_patch(Rectangle((ux[0], mm(bb.GetTop())), ux[1] - ux[0], mm(bb.GetHeight()), fill=False, lw=1.2, ls="--", color="#1b4f9c"))
            p1 = next(p for p in f.Pads() if p.GetNumber() == "1").GetPosition()
            px, py = m * mm(p1.x), mm(p1.y)
            ax.add_patch(Circle((px, py), 0.45, fill=False, lw=2, color="#d0021b"))
            ax.annotate("U1 pin 1 (GND)", (px, py), (px + 2.2, py + 1.7), color="#d0021b", fontsize=8,
                        arrowprops=dict(arrowstyle="->", color="#d0021b"))
            ax.text(cx + 1.2, cy, "U1\nBC832\n(top)", ha="center", va="center", fontsize=9, color="#1b4f9c", weight="bold")
            ax.text(m * 1.4, -HW - 0.9, "ANTENNA END", ha="center", fontsize=8, color="#1b4f9c")
        elif ref == "Q1":
            ax.text(cx, cy, "Q1", ha="center", va="center", fontsize=8, weight="bold")
            for p in f.Pads():
                pp = p.GetPosition()
                ax.text(m * mm(pp.x), mm(pp.y), {"1": "G", "2": "S", "3": "D"}[p.GetNumber()], ha="center", va="center", fontsize=6, color="w", weight="bold")
        elif ref.startswith(("TP", "J")):
            ax.text(cx, cy, {"J1": "BAT+", "J2": "BAT-"}.get(ref, f.GetValue()), ha="center", va="center", fontsize=5.5, color="#222", rotation=90 if ref.startswith("J") else 0)
        else:
            ax.text(cx, cy, ref, ha="center", va="center", fontsize=7, weight="bold", color="#222")
    ax.set_xlim(min(m * X0, m * X1) - 1.5, max(m * X0, m * X1) + 1.5)
    ax.set_ylim(HW + 2, -HW - 2)           # KiCad view: Y down
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("BOTTOM side, viewed from below (mirrored)" if bottom else "TOP side, viewed from above", fontsize=10)


def main():
    single = pcbnew.LoadBoard(str(HERE / "smartpen.kicad_pcb"))
    panel = pcbnew.LoadBoard(str(HERE / "panel" / "sentorin_pen_panel.kicad_pcb"))
    aux = panel.GetDesignSettings().GetAuxOrigin()
    to_cpl = lambda v: (mm(v.x - aux.x), mm(aux.y - v.y))
    with PdfPages(OUT / "assembly_drawing.pdf") as pdf:
        fig, axs = plt.subplots(1, 2, figsize=(11.69, 8.27))
        board_view(axs[0], single, False); board_view(axs[1], single, True)
        fig.suptitle("Sentorin pen board rev 0.3 - assembly drawing (one board, 11.35 x 8.9 mm, scale approx. 8:1)", fontsize=12)
        fig.text(0.5, 0.12, NOTE, ha="center", fontsize=9, color="#b00020", wrap=True)
        fig.text(0.5, 0.05, "Hatched: antenna strip, keep clear. J1/J2 and TP pads are bare copper, no parts. "
                 "Q1 = AO3401A SOT-23, pin 1 gate, 2 source, 3 drain.", ha="center", fontsize=8)
        pdf.savefig(fig); fig.savefig(OUT / "renders" / "assembly_drawing_board.png", dpi=110); plt.close(fig)

        fig, ax = plt.subplots(figsize=(8.27, 11.69))
        ax.add_patch(Rectangle((0, 0), 70, 70, fill=False, lw=1.5))
        for f in panel.GetFootprints():
            name = str(f.GetFPID().GetLibItemName()); x, y = to_cpl(f.GetPosition())
            if name == "NPTH" and mm(f.Pads()[0].GetDrillSize().x) > 1:
                ax.add_patch(Circle((x, y), 1.0, color="k")); ax.text(x + 1.6, y, "tooling 2.0", fontsize=6, va="center")
            elif name == "NPTH":
                ax.add_patch(Circle((x, y), 0.3, color="#555"))
            elif "Fiducial" in name:
                ax.add_patch(Circle((x, y), 0.5 if not f.IsFlipped() else 0.8, fill=f.IsFlipped() is False, color="#c8902a", lw=1.2))
            elif f.GetReference().startswith("U1_"):
                n = f.GetReference().split("_")[1]
                # board outline relative to U1 centre (U1 centre is board x = 4.4, y = 0; board Y is flipped in CPL frame)
                ax.add_patch(Rectangle((x - 4.4 + X0, y - HW), X1 - X0, 2 * HW, fill=False, lw=1.2))
                ax.text(x + 1.2, y, f"board {n}\n(refs *_{n})", ha="center", va="center", fontsize=8)
                ax.add_patch(Rectangle((x - 4.4 + X0, y - HW), 3.2 - X0, 2 * HW, facecolor="none", hatch="////",
                                       edgecolor="#9aa4b2", lw=0))
        ax.text(35, 74, "Panel 70 x 70 mm, origin bottom-left (same as CPL and Gerbers)", ha="center", fontsize=11)
        ax.text(35, -5, "Hatched: antenna end of each board. Grey dots: mouse bites (short ends only). Fiducials: 3 top + 3 bottom, same positions.",
                ha="center", fontsize=8)
        ax.text(35, -9, NOTE, ha="center", fontsize=8, color="#b00020", wrap=True)
        ax.set_xlim(-3, 73); ax.set_ylim(-13, 77); ax.set_aspect("equal"); ax.axis("off")
        pdf.savefig(fig); fig.savefig(OUT / "renders" / "assembly_drawing_panel.png", dpi=90); plt.close(fig)
    print("written", OUT / "assembly_drawing.pdf")


if __name__ == "__main__":
    main()
