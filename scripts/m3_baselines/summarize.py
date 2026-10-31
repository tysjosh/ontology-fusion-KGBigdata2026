#!/usr/bin/env python3
"""Build results/m3_baselines/summary.md (and the report/JSON consistency list for VERIFICATION.md)
from the per-run analysis.json files. POST HOC, descriptive."""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import OUT, POST_HOC_LABEL  # noqa: E402
import report  # noqa: E402

ORDER = ["bm25", "medcpt", "spubmedbert", "esm2_150m", "esm2_35m"]
COH = ["trec2022", "trec2021cv", "goppi_published", "goppi_disjoint", "goppi_huri"]
COH_NAME = {"trec2022": "TREC-CT 2022", "trec2021cv": "TREC-CT 2021 (5-fold CV)", "goppi_published": "Proteins, published split",
            "goppi_disjoint": "Proteins, protein-disjoint", "goppi_huri": "Proteins, HuRI"}
BL_NAME = {"bm25": "BM25", "medcpt": "MedCPT", "spubmedbert": "S-PubMedBert", "esm2_150m": "ESM-2 150M", "esm2_35m": "ESM-2 35M",
           "mpnet": "MPNet zero-shot (existing)"}


def runs():
    out = []
    for b in ORDER:
        for c in COH:
            d = OUT / f"{b}_{c}"
            if (d / "analysis.json").exists():
                out.append((b, c, d))
    return out


def ci(s, nd=3):
    lo, hi = s["ci95"]
    return f"{s['point']:+.{nd}f} [{lo:+.{nd}f}, {hi:+.{nd}f}]"


def wstr(res):
    ws = []
    for g, w in res["selected_w"].items():
        ws.append(str(w.get("primary", w.get("AZ-X"))))
    return ws[0] if len(set(ws)) == 1 else "/".join(ws)


def mpnet_rows():
    rows = {}
    t = json.loads((OUT / "mpnet_reproduction/trials/analysis.json").read_text())
    g = json.loads((OUT / "mpnet_reproduction/goppi/analysis.json").read_text())
    for y, slug in (("2022", "trec2022"), ("2021", "trec2021cv")):
        rows[slug] = t["cohorts"][y]
    for c, slug in (("A", "goppi_published"), ("Bclean", "goppi_disjoint"), ("huri", "goppi_huri")):
        rows[slug] = g["cohorts"][c]
    return rows, t, g


SRC = {"trec2022": "trials `analysis.json` cohorts/2022/zeroshot/primary; levels `trials_rank_extra.json` 2022/zeroshot",
       "trec2021cv": "trials `analysis.json` cohorts/2021/zeroshot/primary; levels `trials_rank_extra.json` 2021/zeroshot",
       "goppi_published": "`results/go_ppi_fusion_confirm/analysis.json` cohorts/A/zeroshot/estimates/AZ-X",
       "goppi_disjoint": "`results/go_ppi_fusion_confirm/analysis.json` cohorts/Bclean/zeroshot/estimates/AZ-X",
       "goppi_huri": "`results/go_ppi_fusion_confirm/analysis.json` cohorts/huri/zeroshot/estimates/AZ-X"}


def row(name, c, res, contrast=True):
    m = res["metrics"]
    ex = lambda s: "yes" if (s["ci95"][0] > 0 or s["ci95"][1] < 0) else "no"
    cells = [name, COH_NAME[c],
             f"{m['pooled']['text']:.3f}", f"{m['pooled']['fused']:.3f}", ci(m["pooled"]["delta"]), ex(m["pooled"]["delta"]),
             f"{m['ap']['text']:.3f}", f"{m['ap']['fused']:.3f}", ci(m["ap"]["delta"]), ex(m["ap"]["delta"]),
             f"{m['ndcg10']['text']:.3f}", f"{m['ndcg10']['fused']:.3f}", ci(m["ndcg10"]["delta"]), ex(m["ndcg10"]["delta"]),
             wstr(res)]
    if contrast:
        cells += [ci(m["pooled"]["text_minus_mpnet"]), ci(m["pooled"]["delta_minus_mpnet_delta"]),
                  ", ".join(f"{k} {v}" for k, v in res["reading_rule"].items()), res["strength_tier"]]
    else:
        cells += ["—", "—", "—", "reference"]
    return "| " + " | ".join(cells) + " |"


def main():
    rs = runs()
    mp, t, g = mpnet_rows()
    L = ["# M3 stronger text baselines: summary", "", f"**{POST_HOC_LABEL}.** None of these runs is part of the preregistered "
         "confirmatory analysis. Every test set was evaluated once per baseline × cohort, after validation-only weight selection.", "",
         "Δ = fused − text-only on the same baseline (95% bootstrap CI, query-level resampling, B = 2000, the paper's seeds). "
         "Text − MPNet = baseline text-only level minus MPNet zero-shot text-only level (paired, same draws). "
         "Δ − Δ(MPNet) = fusion gain over the baseline minus fusion gain over MPNet zero-shot. "
         "w = validation-selected fusion weight (primary arm; trials: MeSH hierarchy φ, one w per fold for 2021; "
         "proteins: AZ-X, one w per fold for the protein-disjoint cohort, HuRI uses the published-split validation w).", "",
         "## All baselines × cohorts (pooled AUC, AP, nDCG@10)", "",
         "| baseline | cohort | pooled text | pooled fused | Δ pooled [95% CI] | excl. 0 | AP text | AP fused | Δ AP [95% CI] | excl. 0 | "
         "nDCG@10 text | nDCG@10 fused | Δ nDCG@10 [95% CI] | excl. 0 | w | text − MPNet pooled [95% CI] | Δ − Δ(MPNet) pooled [95% CI] | "
         "reading rule | strength tier |", "|" + "---|" * 19]
    for c in COH:
        L.append(row(BL_NAME["mpnet"], c, mp[c], contrast=False))
        for b, cc, d in rs:
            if cc == c:
                L.append(row(BL_NAME[b], c, json.loads((d / "analysis.json").read_text())))
    L += ["", "MPNet zero-shot rows are recomputed through the same pipeline and match the stored confirmatory results "
          "exactly (max |diff| 0 over every compared value; see `sanity/report.md`). Their sources: "]
    L += [f"- {COH_NAME[c]}: {SRC[c]}" for c in COH]
    L += ["", "## Further metrics (Δ fused − text [95% CI]; text-only level in parentheses)", ""]
    hdr = {"trials": ["hard", "g1g0", "p10", "rr", "r10"], "goppi": ["hard", "easy", "g1g0", "rr", "p10"]}
    for dom, mets in hdr.items():
        L += [f"### {'Trials' if dom == 'trials' else 'Proteins'}", "",
              "| baseline | cohort | " + " | ".join(report.LABEL[m] for m in mets) + " |", "|" + "---|" * (len(mets) + 2)]
        for c in [x for x in COH if x.startswith("trec" if dom == "trials" else "goppi")]:
            items = [("mpnet", mp[c])] + [(b, json.loads((d / "analysis.json").read_text())) for b, cc, d in rs if cc == c]
            for b, res in items:
                L.append(f"| {BL_NAME[b]} | {COH_NAME[c]} | " + " | ".join(
                    f"{ci(res['metrics'][m]['delta'])} ({res['metrics'][m]['text']:.3f})" for m in mets) + " |")
        L.append("")
    # 52 unexposed
    L += ["### TREC-CT 2021: 52 closed-unexposed patients (descriptive)", "",
          "| baseline | Δ pooled [95% CI] | Δ AP [95% CI] | Δ − Δ(MPNet) pooled [95% CI] |", "|---|---|---|---|"]
    mu = mp["trec2021cv"]["sensitivity_unexposed52"]
    L.append(f"| {BL_NAME['mpnet']} | {ci(mu['delta']['primary']['pooled'])} | {ci(mu['delta']['primary']['ap'])} | — |")
    for b, cc, d in rs:
        if cc == "trec2021cv":
            u = json.loads((d / "analysis.json").read_text())["sensitivity_unexposed52"]
            L.append(f"| {BL_NAME[b]} | {ci(u['delta']['primary']['pooled'])} | {ci(u['delta']['primary']['ap'])} | "
                     f"{ci(u['delta_minus_mpnet_delta']['primary']['pooled'])} |")
    L += ["", "## Shuffled-ontology controls (Δ pooled AUC [95% CI])", "", "| baseline | cohort | shuffled control | real − shuffled |",
          "|---|---|---|---|"]
    for b, c, d in rs:
        res = json.loads((d / "analysis.json").read_text())
        if c.startswith("trec"):
            s, x = res["controls"]["C2_shuffled"]["pooled"], res["controls"]["hier_minus_C2"]["pooled"]
        else:
            s, x = res["controls"]["AZ-S"]["pooled"], res["controls"]["X-S"]["pooled"]
        L.append(f"| {BL_NAME[b]} | {COH_NAME[c]} | {ci(s)} | {ci(x)} |")
    ans = HERE / "summary_answer.md"
    if ans.exists():   # hand-written plain answer, inserted after the header paragraphs
        L[5:5] = ans.read_text(encoding="utf-8").rstrip("\n").split("\n") + [""]
    (OUT / "summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    # consistency of report.md with JSON
    cons = []
    for b, c, d in rs:
        res = json.loads((d / "analysis.json").read_text())
        ri = json.loads((d / "run_info.json").read_text())
        same = (d / "report.md").read_text() == report.render(res, ri)
        cons.append((f"{b}_{c}", same))
    (OUT / "_report_consistency.json").write_text(json.dumps(cons, indent=1))
    print("\n".join(L))
    print(cons)


if __name__ == "__main__":
    main()
