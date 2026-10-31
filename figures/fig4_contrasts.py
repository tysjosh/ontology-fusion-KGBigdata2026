"""Fig. 4: change in AUC from fusion per grade contrast, 95% CIs, with the
+/-0.01 equivalence margin shaded.

Values (fig_data.csv, figure == "fig4"); IDs refer to
<internal-notes>/provenance.md.
Proteins replication hard / easy / weak vs none: P028, P029, P030
  (Fusion results.pdf p.3).
Proteins HuRI hard / easy / weak vs none: P042, P043, P044 (same, p.3).
TREC-CT relevance (excluded vs not relevant) 2022 / 2021: P310 (p.8).
TREC-CT eligibility (eligible vs excluded) 2022 / 2021: P308, P309 (p.8).
Equivalence margin 0.01: P336
  (<internal-notes>/results_synthesis.md B2).
All GO values use the primary exact-overlap fusion with the trained encoder.
"""
import matplotlib.pyplot as plt

from fig_style import COL_W, DARK, LIGHT, rows, save


def main():
    data = rows("fig4")
    margin = [d["estimate"] for d in data if d["pid"] == "P336"][0]
    pts = sorted((d for d in data if d["row"] > 0), key=lambda d: d["row"])
    fig, ax = plt.subplots(figsize=(COL_W, 2.1))
    ax.axvspan(-margin, margin, color="#e6e6e6", lw=0, zorder=0)
    ax.axvline(0, color="black", lw=0.5, ls="--", zorder=1)
    for d in pts:
        col = LIGHT if "HuRI" in d["label"] else DARK
        ax.errorbar(d["estimate"], d["row"],
                    xerr=[[d["estimate"] - d["lo"]], [d["hi"] - d["estimate"]]],
                    fmt="o", ms=3.2, color=col, mew=0.8, elinewidth=0.8,
                    capsize=0, zorder=2)
    for yb in (3.5, 6.5, 8.5):
        ax.axhline(yb, color="#bbbbbb", lw=0.5)
    ax.set_yticks([d["row"] for d in pts])
    ax.set_yticklabels([d["label"] for d in pts], fontsize=6.8)
    ax.set_ylim(10.6, 0.4)
    ax.set_xlabel("Change in AUC from fusion", labelpad=1)
    ax.tick_params(axis="x", length=2, pad=1)
    ax.tick_params(axis="y", length=0)
    for s in ("right", "top"):
        ax.spines[s].set_visible(False)
    save(fig, "fig4_contrasts")


if __name__ == "__main__":
    main()
