"""Shared matplotlib style and data access for the OntologyFusion figures.

All plotted values come from fig_data.csv in this folder. Each CSV row carries
the provenance ID (column `pid`) of its value in
<internal-notes>/provenance.md
and a short pointer to the source file under
 (column `source`).
"""
import csv
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
COL_W = 3.5    # IEEE column width, inches
TEXT_W = 7.16  # IEEE text width, inches

# Two colours that stay distinct in grayscale.
DARK = "#1f3a5f"   # literature-curated / topical labels, trained encoder
LIGHT = "#d9822b"  # systematic screen, highlight
GREY = "#8c8c8c"

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Nimbus Roman", "Times New Roman", "Times", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "font.size": 7.5,
    "axes.labelsize": 7.5,
    "axes.titlesize": 7.5,
    "xtick.labelsize": 6.5,
    "ytick.labelsize": 7,
    "legend.fontsize": 6.5,
    "axes.linewidth": 0.6,
    "xtick.major.width": 0.6,
    "ytick.major.width": 0.6,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "savefig.dpi": 300,
})


def rows(figure):
    """Return the CSV rows of one figure, with numeric fields converted."""
    out = []
    with open(os.path.join(HERE, "fig_data.csv"), newline="") as fh:
        for r in csv.DictReader(fh):
            if r["figure"] != figure:
                continue
            r["row"] = int(r["row"])
            for k in ("estimate", "lo", "hi"):
                r[k] = float(r[k]) if r[k] else None
            out.append(r)
    return out


def save(fig, name):
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(HERE, f"{name}.{ext}"), bbox_inches="tight",
                    pad_inches=0.02)
    plt.close(fig)
