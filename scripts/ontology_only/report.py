"""Per-cohort report.md for the ontology-only ranking baseline (POST HOC)."""
from __future__ import annotations

from typing import Any, Dict

LABELS = {
    "proteins": {"pooled": "pooled AUC (2 vs 0,1)", "hard": "hard AUC (2 vs 1)", "easy": "easy AUC (2 vs 0)",
                 "g1g0": "weak-vs-none AUC (1 vs 0)", "ap": "AP", "rr": "MRR", "ndcg10": "nDCG@10", "p10": "P@10"},
    "trials": {"pooled": "pooled AUC (2 vs 0,1)", "hard": "eligibility AUC (2 vs 1)", "g1g0": "relevance AUC (1 vs 0)",
               "ap": "AP", "rr": "MRR", "ndcg10": "nDCG@10", "p10": "P@10", "r10": "Recall@10"},
}
ORDER = {"proteins": ("pooled", "hard", "easy", "g1g0", "ap", "rr", "ndcg10", "p10"),
         "trials": ("pooled", "hard", "g1g0", "ap", "rr", "ndcg10", "p10", "r10")}


def ci(s: Dict[str, Any], signed: bool = False) -> str:
    lo, hi = s["ci95"]
    f = "{:+.4f}" if signed else "{:.4f}"
    return f"{f.format(s['point'])} [{f.format(lo)}, {f.format(hi)}]"


def render(res: Dict[str, Any], domain: str) -> str:
    L, order = LABELS[domain], ORDER[domain]
    n = res.get("n_anchors", res.get("n_patients"))
    unit = "anchors" if domain == "proteins" else "patients"
    out = [f"# Ontology-only ranking: {res['cohort_name']}", "", f"**{res['label']}**", "",
           f"- Score: {res['score']}.", f"- Test file: {res['test_file']}; {n} {unit}.",
           f"- Bootstrap: B = {res['bootstrap']['B']}, {res['bootstrap']['draws']}. {res['bootstrap']['note']}.",
           f"- Metric functions: {res['metric_functions']}.",
           "- Levels are means over defined queries with 95% bootstrap CIs; \"φ − MPNet\" is the paired per-query difference "
           "φ-only minus zero-shot MPNet text-only (same draws). p is the two-sided bootstrap p of that difference.", ""]
    for v, desc in res["phi_variants"].items():
        rows = res["levels"][v]
        out += [f"## φ = {v} ({desc})", "", "| metric | φ only | zero-shot MPNet text only | φ − MPNet | p | n |", "|---|---|---|---|---|---|"]
        for m in order:
            r = rows[m]
            out.append(f"| {L[m]} | {ci(r['level'])} | {ci(res['mpnet_zeroshot_text'][m])} | {ci(r['minus_mpnet_text'], True)} | "
                       f"{r['minus_mpnet_text']['p']:.4f} | {r['level']['n_defined']} |")
        out.append("")
    out += ["## Ties at φ = 0", "", "φ is 0 when either side has no annotation or the annotation sets do not overlap. "
            "AUCs give tied pairs half credit (rank average); AP, MRR, nDCG@10, P@10" + (", Recall@10" if domain == "trials" else "")
            + " order tied candidates by their position in the scored file (the paper's stable-sort rule).", "",
            "| φ | mean share of a query's candidates with φ = 0 | median | min–max | pooled share of pairs | queries with all φ = 0 | "
            "mean share of a query's grade-2 candidates with φ = 0 | pooled share by grade (0/1/2) | mean share of candidates in any tie |",
            "|---|---|---|---|---|---|---|---|---|"]
    for v, t in res["tie_shares"].items():
        bg = "/".join(f"{t['phi0_share_by_grade_pooled'].get(k, float('nan')):.3f}" for k in ("0", "1", "2"))
        g2 = t["phi0_share_of_grade2_mean_over_queries"]
        out.append(f"| {v} | {t['phi0_share_mean_over_queries']:.3f} | {t['phi0_share_median']:.3f} | "
                   f"{t['phi0_share_min']:.3f}–{t['phi0_share_max']:.3f} | {t['phi0_share_pooled_pairs']:.3f} | "
                   f"{t['queries_all_phi0']} / {t['n_queries']} | {g2:.3f} | {bg} | {t['tied_share_mean_over_queries']:.3f} |")
    key = "tie_order_sensitivity_phi_X" if domain == "proteins" else "tie_order_sensitivity_phi_hierarchy"
    sens = res[key]
    out += ["", "## Tie-order sensitivity of the ranking metrics (primary φ, point levels only)", "",
            "The same metric function is re-run on the file rows reordered: pessimistic = lower grades first within ties, "
            "optimistic = higher grades first, random = mean of five random file orders. AUCs must not move.", ""]

    def block(s, title):
        ms = [m for m in order if m in s["file_order_official"]]
        o = [f"**{title}** (max |ΔAUC| under reordering = {s['auc_max_abs_change_under_reordering']:.1e})", "",
             "| order | " + " | ".join(L[m] for m in ms) + " |", "|---|" + "---|" * len(ms)]
        for k in ("file_order_official", "pessimistic_low_grade_first", "random_file_order_mean_5", "optimistic_high_grade_first"):
            o.append(f"| {k} | " + " | ".join(f"{s[k][m]:.4f}" for m in ms) + " |")
        return o + [""]
    if "file_order_official" in sens:
        out += block(sens, "whole test file")
    else:
        for k, s in sens.items():
            if k != "note":
                out += block(s, k)
        out.append(f"_{sens['note']}_")
        out.append("")
    if "checks" in res:
        out += ["## Checks", ""] + [f"- {k}: {v}" for k, v in res["checks"].items()] + [""]
    if "exploratory_reference_not_for_paper" in res:
        e = res["exploratory_reference_not_for_paper"]
        out += ["## Exploratory reference (not for the paper)", "",
                f"Earlier exploratory φ-alone macro pooled AUC on TREC-CT 2022: hierarchy {e['hierarchy']}, exact {e['exact']}, "
                f"shuffled {e['shuffled']}; within-patient hard AUC {e['hard_hierarchy_within_patient']} ({e['source']}). "
                "See summary.md for the comparison.", ""]
    return "\n".join(out)
