"""Fig. 2: inference-time fusion and the control analyses (schematic).

No result numbers. The method definitions follow
<internal-notes>/results_synthesis.md
section (a) and positioning.md section 7 (III) and section 8 (Fig. 2).
"""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from fig_style import DARK, GREY, LIGHT, TEXT_W, save


def box(ax, x, y, w, h, text, fc="white", ec=DARK, color="black", fs=6.5,
        bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h,
                                boxstyle="round,pad=0.004,rounding_size=0.012",
                                fc=fc, ec=ec, lw=0.7))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            color=color, fontweight="bold" if bold else "normal",
            linespacing=1.15)


def arrow(ax, p, q, color=DARK):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=6,
                                 color=color, lw=0.7, shrinkA=0, shrinkB=0))


def main():
    fig = plt.figure(figsize=(TEXT_W, 2.3))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # ---- left: fusion pipeline -------------------------------------------
    ax.text(0.01, 0.95, "Inference-time fusion", fontsize=7.5, fontweight="bold",
            va="center")
    box(ax, 0.01, 0.52, 0.11, 0.30, "query $q$\n+\ncandidate $c$\n(texts and\nannotation sets)")
    box(ax, 0.16, 0.66, 0.15, 0.16,
        "frozen MPNet encoder\n(trained head or zero-shot)")
    box(ax, 0.16, 0.44, 0.15, 0.16,
        "ontology similarity\n(GO biological process\nor MeSH)")
    box(ax, 0.35, 0.66, 0.08, 0.16, "standardize\ntext score")
    box(ax, 0.35, 0.44, 0.08, 0.16, "standardize\nsimilarity")
    box(ax, 0.47, 0.52, 0.13, 0.22,
        "$(1-w)\\,$text $+\\, w\\,$ontology\n\n$w$ chosen on validation\ndata ($w=0$ allowed)",
        fc="#eef2f7")
    box(ax, 0.64, 0.56, 0.07, 0.14, "ranked\ncandidates")
    arrow(ax, (0.12, 0.70), (0.16, 0.74))
    arrow(ax, (0.12, 0.62), (0.16, 0.52))
    arrow(ax, (0.31, 0.74), (0.35, 0.74))
    arrow(ax, (0.31, 0.52), (0.35, 0.52))
    arrow(ax, (0.43, 0.74), (0.47, 0.68))
    arrow(ax, (0.43, 0.52), (0.47, 0.58))
    arrow(ax, (0.60, 0.63), (0.64, 0.63))
    ax.text(0.235, 0.89, "no ontology in training", ha="center", fontsize=6.3,
            style="italic", color=LIGHT)
    arrow(ax, (0.235, 0.875), (0.235, 0.825), color=LIGHT)

    # ---- right: controls ---------------------------------------------------
    ax.text(0.745, 0.95, "Controls (question; where run)", fontsize=7.5,
            fontweight="bold", va="center")
    controls = [
        ("Shuffled annotations", "Is the signal query-specific?", "both domains"),
        ("Exact vs hierarchy-aware", "Does the hierarchy matter?", "both domains"),
        ("Publication-count prior", "Is the gain study bias?", "proteins"),
        ("Leak removal", "Is the gain leakage?", "proteins"),
        ("Literature-independent labels", "Does it need shared evidence?", "proteins"),
    ]
    y = 0.80
    for name, q, where in controls:
        col = DARK if where == "both domains" else GREY
        box(ax, 0.745, y, 0.245, 0.105, "", ec=col)
        ax.text(0.752, y + 0.072, name, fontsize=6.3, fontweight="bold",
                va="center")
        ax.text(0.752, y + 0.030, f"{q}  [{where}]", fontsize=6.0,
                va="center")
        y -= 0.125

    # ---- bottom strip: label sources --------------------------------------
    ax.text(0.01, 0.30, "Domains and label sources", fontsize=7.5,
            fontweight="bold", va="center")
    strips = [
        ("Proteins (GO)", "STRING interactions (literature-curated)\nHuRI screen (literature-independent)"),
        ("Clinical trials (MeSH)", "TREC relevance and eligibility\njudgments (eligible / excluded / not relevant)"),
    ]
    x = 0.01
    for title, body in strips:
        box(ax, x, 0.03, 0.345, 0.21, "", ec=GREY)
        ax.text(x + 0.008, 0.195, title, fontsize=6.5, fontweight="bold",
                va="center")
        ax.text(x + 0.008, 0.095, body, fontsize=6.0, va="center",
                linespacing=1.2)
        x += 0.36
    save(fig, "fig2_method")


if __name__ == "__main__":
    main()
