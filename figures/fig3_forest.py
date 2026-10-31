"""Fig. 3: change from fusion in (a) pooled AUC and (b) AP per cohort, 95% CIs.

Values (fig_data.csv, figure == "fig3"); all IDs refer to
<internal-notes>/provenance.md.
Trained pooled AUC: P010, P026, P040 (results_go_ppi_fusion_confirm.md §2 L37),
  P104, P106 (results_trials_fusion.md L22).
Trained AP: P011, P027, P041 (results_go_ppi_fusion_confirm.md §2 L38),
  P105, P107 (results_trials_fusion.md L23).
Zero-shot pooled AUC: P063, P060, P070 (Fusion results.pdf pp.4-5), P311
  (Fusion results.pdf p.9), P113 (results_trials_fusion.md L27).
Zero-shot AP: P065, P061, P072 (Fusion results.pdf p.5), P312 (p.9), P114
  (results_trials_fusion.md L27).
Source folder: <internal-notes>/
and Fusion results.pdf. 4-decimal sources
rounded half-up to 3 decimals.
"""
import matplotlib.pyplot as plt

from fig_style import COL_W, DARK, rows, save

LABELS = ["Proteins, published", "Proteins, replication",
          "Proteins, HuRI", "TREC-CT 2022", "TREC-CT 2021"]


def main():
    data = rows("fig3")
    fig, axes = plt.subplots(1, 2, figsize=(COL_W, 1.85), sharey=True)
    for ax, panel, title in zip(axes, ("a", "b"),
                                ("(a) change in pooled AUC", "(b) change in AP")):
        for d in (d for d in data if d["panel"] == panel):
            zs = d["encoder"] == "zero-shot"
            y = d["row"] + (0.17 if zs else -0.17)
            ax.errorbar(d["estimate"], y,
                        xerr=[[d["estimate"] - d["lo"]], [d["hi"] - d["estimate"]]],
                        fmt="o", ms=3.2, color=DARK, mfc="white" if zs else DARK,
                        mew=0.8, elinewidth=0.8, capsize=0)
        ax.axvline(0, color="black", lw=0.5, ls="--")
        ax.axhline(3.5, color="#bbbbbb", lw=0.5)
        ax.set_title(title, fontsize=7, pad=2)
        ax.tick_params(axis="x", length=2, pad=1)
        ax.tick_params(axis="y", length=0)
        ax.xaxis.set_major_locator(plt.MaxNLocator(4))
        for s in ("right", "top"):
            ax.spines[s].set_visible(False)
    axes[0].set_yticks(range(1, 6))
    axes[0].set_yticklabels(LABELS)
    axes[0].set_ylim(5.6, 0.4)
    axes[0].errorbar([], [], fmt="o", ms=3.2, color=DARK, label="trained")
    axes[0].errorbar([], [], fmt="o", ms=3.2, color=DARK, mfc="white",
                     label="zero-shot")
    fig.legend(loc="lower center", ncol=2, frameon=False,
               bbox_to_anchor=(0.62, -0.02), handletextpad=0.2)
    fig.subplots_adjust(wspace=0.12, bottom=0.22)
    save(fig, "fig3_forest")


if __name__ == "__main__":
    main()
