"""Fig. 4: text only vs ontology only vs fused, within-query pooled AUC per
cohort and scorer.

Values (fig_data.csv, figure == "fig4"); IDs refer to
/Users/olukotunjosh/Downloads/CDCL/.agents/tasks/paper-ontology-fusion/provenance.md
and equal the pooled AUC cells of Tables II and III.
Panels: a published split, b protein-disjoint replication, c HuRI,
d TREC-CT 2022, e TREC-CT 2021.
Per scorer row (1..6): encoder "text" and "fused" give the two pooled AUCs;
encoder "change_above" / "change_ns" / "change_below" gives the change with
its paired 95% CI and the significance flag (CI above zero / includes zero /
below zero), matching the bold / plain / underlined table cells.
Row 0: "ontology_primary" (GO exact overlap, MeSH hierarchy-credited) and
"ontology_secondary" (GO simGIC, MeSH exact overlap) ontology-only pooled AUC.
"""
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from fig_style import DARK, GREY, LIGHT, TEXT_W, rows, save

TITLES = {
    "a": "Proteins: published split",
    "b": "Proteins: protein-disjoint replication",
    "c": "Proteins: HuRI",
    "d": "Trials: TREC-CT 2022",
    "e": "Trials: TREC-CT 2021",
}
XLIM = {"protein": (0.50, 0.90), "trial": (0.60, 0.82)}
XTICKS = {"protein": [0.5, 0.6, 0.7, 0.8, 0.9],
          "trial": [0.60, 0.65, 0.70, 0.75, 0.80]}
LINE = {
    "change_above": dict(color=DARK, lw=1.4, ls="-"),
    "change_below": dict(color=LIGHT, lw=1.4, ls="-"),
    "change_ns": dict(color="#505050", lw=1.2, ls=(0, (2.0, 1.2))),
}


def check(data):
    """The flag must follow from the CI, as in the tables."""
    for d in data:
        if d["encoder"].startswith("change"):
            flag = ("change_above" if d["lo"] > 0 else
                    "change_below" if d["hi"] < 0 else "change_ns")
            assert flag == d["encoder"], d


def panel(ax, data, p, show_labels):
    dom = "protein" if p in "abc" else "trial"
    sub = [d for d in data if d["panel"] == p]
    by = {}
    for d in sub:
        by.setdefault(d["row"], {})[d["encoder"].split("_")[0]
                                    if d["encoder"].startswith("change")
                                    else d["encoder"]] = d
    for d in sub:
        if d["encoder"] == "ontology_primary":
            ax.axvline(d["estimate"], color=LIGHT, lw=1.0, ls=(0, (4, 2)),
                       zorder=1)
        elif d["encoder"] == "ontology_secondary":
            ax.axvline(d["estimate"], color=LIGHT, lw=0.7, ls=(0, (1, 1.5)),
                       alpha=0.7, zorder=1)
    labels = {}
    for r in sorted(k for k in by if k > 0):
        t, f, c = by[r]["text"], by[r]["fused"], by[r]["change"]
        labels[r] = t["label"]
        ax.plot([t["estimate"], f["estimate"]], [r, r], zorder=2,
                solid_capstyle="butt", **LINE[c["encoder"]])
        ax.plot(t["estimate"], r, "o", ms=6.2, mfc="white", mec=DARK,
                mew=0.8, zorder=3)
        ax.plot(f["estimate"], r, "o", ms=4.4, mfc=DARK, mec="white",
                mew=0.7, zorder=4)
    ax.set_xlim(*XLIM[dom])
    ax.set_xticks(XTICKS[dom])
    ax.set_ylim(6.6, 0.4)
    ax.set_yticks(sorted(labels))
    if show_labels:
        ax.set_yticklabels([labels[k] for k in sorted(labels)])
    else:
        ax.set_yticklabels([])
    ax.set_title(TITLES[p], pad=3)
    ax.set_xlabel("Pooled AUC", labelpad=1)
    ax.grid(axis="x", color="#e6e6e6", lw=0.5, zorder=0)
    ax.set_axisbelow(True)
    ax.tick_params(axis="x", length=2, pad=1)
    ax.tick_params(axis="y", length=0, pad=2)
    for s in ("right", "top"):
        ax.spines[s].set_visible(False)


def main():
    data = rows("fig4")
    check(data)
    fig, axes = plt.subplots(2, 3, figsize=(TEXT_W, 3.0))
    for ax, p in zip(axes.flat, "abcde"):
        panel(ax, data, p, show_labels=p in "ad")
    leg = axes[1, 2]
    leg.axis("off")
    handles = [
        Line2D([], [], ls="none", marker="o", ms=6.2, mfc="white", mec=DARK,
               mew=0.8, label="Text only"),
        Line2D([], [], ls="none", marker="o", ms=4.4, mfc=DARK, mec="white",
               mew=0.7, label="Text + ontology, fused"),
        Line2D([], [], label="Change: 95% CI above zero",
               **LINE["change_above"]),
        Line2D([], [], label="Change: 95% CI includes zero",
               **LINE["change_ns"]),
        Line2D([], [], color=LIGHT, lw=1.0, ls=(0, (4, 2)),
               label="Ontology only: GO exact / MeSH hierarchy"),
        Line2D([], [], color=LIGHT, lw=0.7, ls=(0, (1, 1.5)), alpha=0.7,
               label="Ontology only: GO simGIC / MeSH exact"),
    ]
    if any(d["encoder"] == "change_below" for d in data):
        handles.insert(4, Line2D([], [], label="Change: 95% CI below zero",
                                 **LINE["change_below"]))
    leg.legend(handles=handles, loc="center left", frameon=False,
               handlelength=2.4, borderaxespad=0, labelspacing=0.7)
    fig.subplots_adjust(wspace=0.12, hspace=0.62)
    save(fig, "fig4_threeway")


if __name__ == "__main__":
    main()
