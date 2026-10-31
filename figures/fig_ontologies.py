"""Fig. 2: the two ontologies and how each similarity is computed.

(a) GO biological process: the real STRING pair MRPS23-GFM1 (grade 2, published
    split test file). Direct annotations, closures, IC and edges are read from
    the study's pinned files and asserted below.
(b) MeSH 2021: TREC-CT topic 2021_44 and trial NCT02995525 (qrels grade 2).

Sources (all under ):
  dataset/go_ppi/bulk/go-basic.obo                     GO DAG (names, is_a, part_of)
  preprocess/go_withholding/converted/go_index_P.pkl   pruned GO-BP index (direct, closure, ic)
  preprocess/go_withholding/splits/test.jsonl          MRPS23-GFM1 record
  embedding_cache/mesh2021_index.pkl                   MeSH 2021 names and tree numbers
  preprocess/trec_ct/{topics,trials,qrels}.jsonl       patient, trial, judgment
Similarity definitions follow go_ppi_domain/go_ontology.py (exact Jaccard,
simGIC) and trials_domain/mesh_ontology.py (tree hops, exp(-0.5 d), 12-hop
limit, symmetric best-match average; exact = mean share of shared descriptors).
Only layout coordinates are hand-set.
"""
import json
import math
import os
import pickle
import subprocess

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Patch

from fig_style import DARK, GREY, LIGHT, TEXT_W, save

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHARED_FC = "#dfe6ef"
ONLY_FC = "#f6dfc6"
FS = 6.2      # node text
FS_C = 6.4    # computation text
ALPHA, MAX_HOPS = 0.5, 12


# ---------------------------------------------------------------- data: GO
def parse_obo(path, wanted):
    """name, is_a and part_of parents of the wanted GO terms."""
    out, cur = {}, None
    with open(path) as fh:
        for line in fh:
            line = line.rstrip("\n")
            if line == "[Term]" or line.startswith("[Typedef]"):
                cur = None
                continue
            if line.startswith("id: "):
                tid = line[4:].strip()
                cur = tid if tid in wanted else None
                if cur:
                    out[cur] = {"name": None, "is_a": set(), "part_of": set()}
            elif cur is None:
                continue
            elif line.startswith("name: "):
                out[cur]["name"] = line[6:].strip()
            elif line.startswith("is_a: "):
                out[cur]["is_a"].add(line[6:].split()[0])
            elif line.startswith("relationship: part_of "):
                out[cur]["part_of"].add(line.split()[2])
    return out


def grep_record(path, needle_a, needle_b):
    res = subprocess.run(["grep", "-F", needle_a, path], capture_output=True,
                         text=True, check=True).stdout.splitlines()
    return [json.loads(l) for l in res if needle_b in l]


def go_data():
    idx = pickle.load(open(os.path.join(
        ROOT, "preprocess/go_withholding/converted/go_index_P.pkl"), "rb"))
    rec = grep_record(os.path.join(ROOT, "preprocess/go_withholding/splits/test.jsonl"),
                      '"protein_id": "MRPS23"', '"partner_id": "GFM1"')
    assert len(rec) == 1 and rec[0]["job"]["grade"] == 2
    A = frozenset(idx["direct"]["MRPS23"])
    B = frozenset(idx["direct"]["GFM1"])
    assert set(rec[0]["resume"]["skill_uris"]) == A
    assert set(rec[0]["job"]["skill_uris"]) == B
    assert A == {"GO:0032543"} and B == {"GO:0070125"}
    Ac, Bc = idx["closure"]["MRPS23"], idx["closure"]["GFM1"]
    ic = idx["ic"]
    N = idx["meta"]["genes_annotated"]
    assert N == 17648
    # IC(t) = -ln(n_t / N) with n_t = genes whose closure contains t
    for t in Ac | Bc:
        n = sum(1 for c in idx["closure"].values() if t in c)
        assert abs(ic[t] + math.log(n / N)) < 1e-9, t
    jac = len(A & B) / len(A | B)
    num = sum(ic[t] for t in Ac & Bc)
    den = sum(ic[t] for t in Ac | Bc)
    gic = num / den
    assert jac == 0.0 and abs(gic - 0.680) < 5e-4
    assert Ac <= Bc and len(Ac) == 13 and len(Bc) == 15
    obo = parse_obo(os.path.join(ROOT, "dataset/go_ppi/bulk/go-basic.obo"),
                    set(Ac | Bc))
    return dict(A=A, B=B, Ac=Ac, Bc=Bc, ic=ic, N=N, jac=jac, num=num,
                den=den, gic=gic, obo=obo)


# -------------------------------------------------------------- data: MeSH
def hops(p, q):
    """Tree hops through the lowest common prefix; letters joined by a root."""
    if p == q:
        return 0
    if p[0] != q[0]:
        return None
    pp, qq = p.split("."), q.split(".")
    s = 0
    for a, b in zip(pp, qq):
        if a != b:
            break
        s += 1
    return (len(pp) - s) + (len(qq) - s)


def mesh_data():
    m = pickle.load(open(os.path.join(ROOT, "embedding_cache/mesh2021_index.pkl"), "rb"))
    topic = grep_record(os.path.join(ROOT, "preprocess/trec_ct/topics.jsonl"),
                        '"2021_44"', '"topic_id": "2021_44"')[0]
    trial = grep_record(os.path.join(ROOT, "preprocess/trec_ct/trials.jsonl"),
                        '"NCT02995525"', '"nct_id": "NCT02995525"')[0]
    qrel = grep_record(os.path.join(ROOT, "preprocess/trec_ct/qrels.jsonl"),
                       '"2021_44"', '"NCT02995525"')
    assert len(qrel) == 1 and qrel[0]["grade"] == 2
    P, T = list(topic["mesh_uris"]), list(trial["mesh_uris"])
    assert P == ["D012600", "D001416"] and T == ["D012600", "D059350"]
    assert topic["intervention_uris"] == [] and trial["intervention_mesh_terms"] == []

    def dist(u, v):
        if u == v:
            return 0
        best = None
        for p in m["ui_to_trees"][u]:
            for q in m["ui_to_trees"][v]:
                h = hops(p, q)
                if h is not None and (best is None or h < best):
                    best = h
        return None if best is None or best > MAX_HOPS else best

    def credit(u, v):
        d = dist(u, v)
        return 0.0 if d is None else math.exp(-ALPHA * d)

    grid = {(u, v): (dist(u, v), credit(u, v)) for u in P for v in T}
    side = lambda X, Y: sum(max(credit(x, y) for y in Y) for x in X) / len(X)
    hier = 0.5 * (side(P, T) + side(T, P))
    ov = len(set(P) & set(T))
    exact = 0.5 * (ov / len(P) + ov / len(T))
    assert exact == 0.5 and abs(hier - 0.684) < 5e-4
    assert grid[("D001416", "D059350")][0] == 2
    assert grid[("D012600", "D059350")][0] == 10
    # every highlighted descriptor has exactly one tree number
    for u in set(P) | set(T):
        assert len(m["ui_to_trees"][u]) == 1, u
    return dict(m=m, P=P, T=T, grid=grid, hier=hier, exact=exact)


# ------------------------------------------------------------------ drawing
def node(ax, x, y, w, h, text, fc, ec, lw=0.7):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                                boxstyle="round,pad=0.003,rounding_size=0.008",
                                fc=fc, ec=ec, lw=lw))
    ax.text(x, y, text, ha="center", va="center", fontsize=FS,
            linespacing=1.12)


def edge(ax, p, q, rel, color=GREY):
    ls = "-" if rel == "is_a" else (0, (3, 2))
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=5,
                                 color=color, lw=0.7, linestyle=ls,
                                 shrinkA=0, shrinkB=0))


def tag(ax, x, y, text, color, ha="left"):
    ax.text(x, y, text, ha=ha, va="center", fontsize=FS, color="white",
            fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.18", fc=color, ec="none"))


def panel_go(ax, g):
    obo, ic = g["obo"], g["ic"]
    ax.text(0.005, 0.965, "(a) GO biological process: interacting proteins MRPS23 and GFM1",
            fontsize=7.5, fontweight="bold", va="center")

    W, H = 0.155, 0.112
    XL, XR = 0.232, 0.416
    Y = {1: 0.835, 2: 0.685, 3: 0.535, 4: 0.385}
    pos = {
        "GO:0010467": (XL, Y[1]),
        "GO:0160307": (XL, Y[2]),
        "GO:0140053": (XR, Y[2]),
        "GO:0006412": (XL, Y[3]),
        "GO:0032543": (XR, Y[3]),
        "GO:0006414": (XL, Y[4]),
        "GO:0070125": (XR, Y[4]),
    }
    wrap = {
        "GO:0160307": "protein biosynthetic\nprocess",
        "GO:0140053": "mitochondrial gene\nexpression",
        "GO:0070125": "mitochondrial translational\nelongation",
        "GO:0006414": "translational\nelongation",
        "GO:0032543": "mitochondrial\ntranslation",
    }
    collapsed = sorted(g["Ac"] - set(pos), key=lambda t: -ic[t])
    assert len(collapsed) == 8 and set(collapsed) <= g["Ac"]
    assert set(pos) | set(collapsed) == set(g["Bc"])

    # collapsed general ancestors (left, tall box)
    bx, bw = 0.077, 0.140
    by0, by1 = Y[4] - H / 2, Y[1] + H / 2
    ax.add_patch(FancyBboxPatch((bx - bw / 2, by0), bw, by1 - by0,
                                boxstyle="round,pad=0.003,rounding_size=0.008",
                                fc=SHARED_FC, ec=DARK, lw=0.7))
    csum = sum(ic[t] for t in collapsed)
    ax.text(bx, by1 - 0.010,
            f"{len(collapsed)} general ancestors\n(collapsed; IC)", ha="center",
            va="top", fontsize=FS, fontweight="bold", linespacing=1.12)
    wrap_c = {"macromolecule biosynthetic process": "macromolecule\n  biosynthetic process",
              "protein metabolic process": "protein metabolic\n  process",
              "macromolecule metabolic process": "macromolecule\n  metabolic process",
              "primary metabolic process": "primary metabolic\n  process"}
    yy, lh = by1 - 0.085, 0.0295
    xl, xr = bx - bw / 2 + 0.005, bx + bw / 2 - 0.004
    for t in collapsed:
        nm = obo[t]["name"]
        txt = wrap_c.get(nm, nm)
        nl = txt.count("\n") + 1
        ax.text(xl, yy, txt, ha="left", va="top", fontsize=5.9,
                linespacing=1.05)
        ax.text(xr, yy - (nl - 1) * lh, f"{abs(ic[t]):.2f}", ha="right",
                va="top", fontsize=5.9)
        yy -= nl * lh + 0.004
    ax.text(bx, by0 + 0.016, f"IC sum {csum:.2f}", ha="center", va="center",
            fontsize=FS, fontweight="bold")

    # nodes
    for t, (x, y) in pos.items():
        shared = t in g["Ac"]
        direct = t in g["A"] or t in g["B"]
        ec = DARK if shared else LIGHT
        nm = wrap.get(t, obo[t]["name"])
        node(ax, x, y, W, H, f"{nm}\n{t}  IC {ic[t]:.2f}",
             SHARED_FC if shared else ONLY_FC, ec, lw=1.8 if direct else 0.7)

    # edges child -> parent, checked against go-basic.obo
    drawn = set()

    def link(c, p, rel, a, b):
        assert p in obo[c][rel], (c, p, rel)
        drawn.add((c, p, rel))
        edge(ax, a, b, rel)

    h2 = H / 2
    link("GO:0160307", "GO:0010467", "part_of", (XL, Y[2] + h2), (XL, Y[1] - h2))
    link("GO:0006412", "GO:0160307", "part_of", (XL, Y[3] + h2), (XL, Y[2] - h2))
    link("GO:0006414", "GO:0006412", "part_of", (XL, Y[4] + h2), (XL, Y[3] - h2))
    link("GO:0032543", "GO:0140053", "part_of", (XR, Y[3] + h2), (XR, Y[2] - h2))
    link("GO:0070125", "GO:0032543", "part_of", (XR, Y[4] + h2), (XR, Y[3] - h2))
    link("GO:0140053", "GO:0010467", "is_a", (XR - W / 2, Y[2] + 0.02),
         (XL + W / 2, Y[1] - 0.02))
    link("GO:0032543", "GO:0006412", "is_a", (XR - W / 2, Y[3]), (XL + W / 2, Y[3]))
    link("GO:0070125", "GO:0006414", "is_a", (XR - W / 2, Y[4]), (XL + W / 2, Y[4]))
    # is_a edges into the collapsed box (one arrow per node)
    for t in ("GO:0010467", "GO:0160307", "GO:0006412", "GO:0006414"):
        targets = obo[t]["is_a"] & set(collapsed)
        assert targets, t
        for p in targets:
            drawn.add((t, p, "is_a"))
        y = pos[t][1]
        edge(ax, (XL - W / 2, y), (bx + bw / 2, y), "is_a")
    # every parent link among drawn terms is drawn
    for t in pos:
        for rel in ("is_a", "part_of"):
            for p in obo[t][rel]:
                if p in pos or p in collapsed:
                    assert (t, p, rel) in drawn, (t, p, rel)

    # entity tags
    tag(ax, XR + W / 2 + 0.008, Y[3], "MRPS23", DARK)
    tag(ax, XR + W / 2 + 0.008, Y[4], "GFM1", LIGHT)

    # legend in the empty top-right slot
    hnd = [Patch(fc=SHARED_FC, ec=DARK, lw=0.7, label="in both closures"),
           Patch(fc=ONLY_FC, ec=LIGHT, lw=0.7, label="in GFM1 closure only"),
           Patch(fc="white", ec="black", lw=1.8, label="direct annotation"),
           Line2D([], [], color=GREY, lw=0.7, label="is_a"),
           Line2D([], [], color=GREY, lw=0.7, ls=(0, (3, 2)), label="part_of")]
    ax.legend(handles=hnd, loc="upper left", bbox_to_anchor=(0.335, 0.925),
              ncol=2, fontsize=FS, frameon=False, handlelength=1.6,
              columnspacing=1.0, handletextpad=0.5, borderaxespad=0.0)

    # computation
    y0, dy = 0.265, 0.052
    rows = [
        r"Exact: Jaccard of the direct sets $A, B$:  $|A\cap B|\,/\,|A\cup B| = 0/2 = 0$",
        r"simGIC: closures $\hat{A}, \hat{B}$ (terms and all is_a / part_of ancestors), "
        r"weighted by IC:",
        r"$\Sigma\,\mathrm{IC}(\hat{A}\cap\hat{B})\;/\;\Sigma\,\mathrm{IC}(\hat{A}\cup\hat{B})"
        + rf" = {g['num']:.2f}\,/\,({g['num']:.2f} + {ic['GO:0006414']:.2f} + "
        + rf"{ic['GO:0070125']:.2f}) = {g['gic']:.3f}$",
        r"$\mathrm{IC}(t) = -\ln(n_t/N)$, $n_t$ = annotated human genes whose closure "
        + rf"contains $t$, $N$ = {g['N']:,}",
    ]
    for i, r in enumerate(rows):
        ax.text(0.012 + (0.02 if i == 2 else 0), y0 - i * dy, r, fontsize=FS_C,
                va="center")


def panel_mesh(ax, md):
    m = md["m"]
    x0 = 0.585
    ax.text(x0, 0.965, "(b) MeSH 2021: TREC-CT patient 2021-44 and an eligible trial",
            fontsize=7.5, fontweight="bold", va="center")
    name = lambda tn: m["ui_to_name"][m["tree_to_ui"][tn]]
    ui = lambda tn: m["tree_to_ui"][tn]
    tree = [
        ("C", 0), ("C05", 1), ("C05.116", 2), ("C05.116.900", 3),
        ("C05.116.900.800", 4), ("C05.116.900.800.875", 5),
        ("C23", 1), ("C23.888", 2), ("C23.888.592", 3), ("C23.888.592.612", 4),
        ("C23.888.592.612.107", 5), ("C23.888.592.612.274", 5),
    ]
    P, T = set(md["P"]), set(md["T"])
    assert {m["ui_to_trees"][u][0] for u in P | T} == {
        "C05.116.900.800.875", "C23.888.592.612.107", "C23.888.592.612.274"}
    dx, y_top, step = 0.017, 0.895, 0.045
    ys, xs = {}, {}
    for i, (tn, lev) in enumerate(tree):
        y = y_top - i * step
        x = x0 + 0.005 + lev * dx
        ys[tn], xs[tn] = y, x
        if tn == "C":
            label, bold = "C  Diseases (category; joins the C trees)", False
        else:
            assert tn.startswith(tn.rsplit(".", 1)[0]) and (
                lev == 1 or tn.rsplit(".", 1)[0] in m["tree_to_ui"])
            u = ui(tn)
            hit = u in P or u in T
            label = f"{tn}  {name(tn)}" + (f" ({u})" if hit else "")
            bold = hit
        ax.text(x, y, label, fontsize=FS, va="center",
                fontweight="bold" if bold else "normal")
    # elbow connectors
    parent = {}
    for tn, lev in tree:
        if lev == 0:
            continue
        parent[tn] = "C" if lev == 1 else tn.rsplit(".", 1)[0]
    hl = {"C23.888.592.612.107", "C23.888.592.612.274"}
    for tn, p in parent.items():
        xv = xs[p] + 0.004
        col, lw = (LIGHT, 1.6) if tn in hl else (GREY, 0.6)
        ax.plot([xv, xv, xs[tn] - 0.003], [ys[p] - 0.016, ys[tn], ys[tn]],
                color=col, lw=lw, solid_capstyle="butt", zorder=1 if tn not in hl else 2)
    # tags
    tx = 0.905
    for tn in ("C05.116.900.800.875", "C23.888.592.612.107", "C23.888.592.612.274"):
        u = ui(tn)
        if u in P:
            tag(ax, tx, ys[tn], "patient", DARK)
        if u in T:
            tag(ax, tx + 0.052, ys[tn], "trial", LIGHT)
    ax.text(xs["C23.888.592.612"] + 0.004 - 0.008, (ys["C23.888.592.612.107"]
            + ys["C23.888.592.612.274"]) / 2 - 0.002, "$d=2$", fontsize=FS,
            color=LIGHT, ha="right", va="center", fontweight="bold")

    # credit grid
    gy, gdy = 0.300, 0.046
    cx = [x0 + 0.005, x0 + 0.120, x0 + 0.225]
    ax.text(cx[0], gy, r"pair credit $e^{-0.5d}$", fontsize=FS_C, va="center",
            style="italic")
    cols = md["T"]
    rows_ = md["P"]
    for j, v in enumerate(cols):
        ax.text(cx[j + 1], gy, f"trial: {m['ui_to_name'][v]}", fontsize=FS_C,
                va="center", color=LIGHT, fontweight="bold")
    for i, u in enumerate(rows_):
        yy = gy - (i + 1) * gdy
        ax.text(cx[0], yy, f"patient: {m['ui_to_name'][u]}", fontsize=FS_C,
                va="center", color=DARK, fontweight="bold")
        best_v = max(cols, key=lambda v: md["grid"][(u, v)][1])
        for j, v in enumerate(cols):
            d, c = md["grid"][(u, v)]
            best_col = max(rows_, key=lambda w: md["grid"][(w, v)][1])
            best = (v == best_v) or (u == best_col)
            cs = "1" if c == 1 else f"{c:.3f}"
            ax.text(cx[j + 1], yy, f"$d={d}$: {cs}", fontsize=FS_C,
                    va="center", fontweight="bold" if best else "normal")
    yb = gy - 3 * gdy - 0.012
    best_bp = md["grid"][("D001416", "D059350")][1]
    lines = [
        r"Exact: mean share of shared descriptors per side:"
        + rf"  $\frac{{1}}{{2}}\,(\frac{{1}}{{2}}+\frac{{1}}{{2}}) = {md['exact']:.2f}$",
        r"Hierarchy-credited: each descriptor takes its best credit (bold), 0 beyond 12 hops:",
        rf"$\frac{{1}}{{2}}\,[\,(1+{best_bp:.3f})/2 + (1+{best_bp:.3f})/2\,] = {md['hier']:.3f}$",
    ]
    for i, r in enumerate(lines):
        ax.text(x0 + 0.005 + (0.02 if i == 2 else 0), yb - i * 0.052, r,
                fontsize=FS_C, va="center")


def main():
    g = go_data()
    md = mesh_data()
    fig = plt.figure(figsize=(TEXT_W, 3.05))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    panel_go(ax, g)
    ax.plot([0.572, 0.572], [0.02, 0.985], color=GREY, lw=0.5)
    panel_mesh(ax, md)
    save(fig, "fig_ontologies")
    print(f"Jaccard {g['jac']:.3f} simGIC {g['gic']:.4f} "
          f"MeSH exact {md['exact']:.3f} hierarchy {md['hier']:.5f}")


if __name__ == "__main__":
    main()
