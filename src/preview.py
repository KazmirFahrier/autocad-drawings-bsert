"""Render each DXF to PNG for visual QA (not the AutoCAD output)."""
import sys, ezdxf, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
src, dst = Path(sys.argv[1]), Path(sys.argv[2]); dst.mkdir(exist_ok=True, parents=True)
for f in sorted(src.glob("*.dxf")):
    doc = ezdxf.readfile(f)
    fig = plt.figure(figsize=(18, 12)); ax = fig.add_axes([0, 0, 1, 1])
    Frontend(RenderContext(doc), MatplotlibBackend(ax)).draw_layout(doc.modelspace())
    fig.savefig(dst / (f.stem + ".png"), dpi=110, facecolor="black"); plt.close(fig)
    print("preview", f.stem)
