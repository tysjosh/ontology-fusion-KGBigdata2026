"""Fig. 5: 2x2 interaction plot of pooled AUC for encoders trained with
random-window or ontology-guided negatives, text-only and fused with the ontology.

Values are read from fig_data.csv (figure == "fig5"); they are the pooled-AUC
cells of Table V. Parallel lines mean the same gain from fusion for both
training populations.
"""
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from fig_style import DARK, LIGHT, TEXT_W, rows, save

PANELS = [("a", "Proteins, published split", "GO-guided"),
          ("b", "Proteins, HuRI", "GO-guided"),
          ("c", "TREC-CT 2022", "MeSH-guided")]


def main():
    data = rows("fig5")
    fig, axes = plt.subplots(1, 3, figsize=(TEXT_W, 1.9))
    for ax, (p, title, oname) in zip(axes, PANELS):
        sub = {d["encoder"]: d["estimate"] for d in data if d["panel"] == p}
        ys = []
        for enc, col, ls, mk, lab in (("random", "#555555", "--", "s", "Random-window negatives"),
                                      ("ontology", DARK, "-", "o", f"Ontology-guided negatives")):
            y = [sub[enc + "_text"], sub[enc + "_fused"]]
            ys += y
            dx = -0.04 if enc == "random" else 0.04
            ax.plot([0 + dx, 1 + dx], y, color=col, ls=ls, lw=1.4, marker=mk, ms=5,
                    mfc="white" if enc == "random" else col, mec=col, mew=1.0, zorder=3)
            for x, v in zip((0, 1), y):
                ax.annotate(f"{v:.3f}", (x + dx, v), xytext=(-6 if x == 0 else 6, 3 if enc == "random" else -9),
                            textcoords="offset points", ha="right" if x == 0 else "left",
                            fontsize=6.3, color=col)
        lo, hi = min(ys), max(ys)
        pad = max(0.012, (hi - lo) * 0.35)
        ax.set_ylim(lo - pad, hi + pad)
        ax.set_xlim(-0.45, 1.45)
        ax.set_xticks([0, 1])
        ax.set_xticklabels(["Text only", "Text + ontology"])
        ax.set_title(title, fontsize=7.5, pad=3)
        ax.tick_params(axis="both", length=2, pad=1.5, labelsize=6.8)
        ax.grid(axis="y", color="#e6e6e6", lw=0.5, zorder=0)
        ax.set_axisbelow(True)
        for s in ("right", "top"):
            ax.spines[s].set_visible(False)
    axes[0].set_ylabel("Pooled AUC", labelpad=2)
    handles = [Line2D([], [], color="#555555", ls="--", marker="s", ms=5, mfc="white", mec="#555555",
                      label="Encoder trained with random-window negatives"),
               Line2D([], [], color=DARK, ls="-", marker="o", ms=5, mfc=DARK, mec=DARK,
                      label="Encoder trained with ontology-guided negatives")]
    fig.legend(handles=handles, loc="lower center", ncol=2, frameon=False,
               fontsize=6.8, bbox_to_anchor=(0.5, -0.04))
    fig.subplots_adjust(wspace=0.32, bottom=0.27, top=0.88)
    save(fig, "fig5_interaction")


if __name__ == "__main__":
    main()
