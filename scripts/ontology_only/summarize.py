#!/usr/bin/env python3
"""results/ontology_only/summary.md from the per-cohort analysis.json files and the two gate files (POST HOC)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import OUT, POST_HOC_LABEL  # noqa: E402
from report import LABELS, ORDER  # noqa: E402

PROT = {"goppi_published": "Proteins, published split (A, 1,396 anchors)",
        "goppi_disjoint": "Proteins, protein-disjoint (Bclean, 4,942 anchors, 5 folds)",
        "goppi_huri": "Proteins, HuRI (768 anchors)"}
TRI = {"trec2022": "Trials, TREC-CT 2022 (50 patients)", "trec2021cv": "Trials, TREC-CT 2021 5-fold CV (75 patients)"}


def c(s, signed=False, d=3):
    f = f"{{:+.{d}f}}" if signed else f"{{:.{d}f}}"
    return f"{f.format(s['point'])} [{f.format(s['ci95'][0])}, {f.format(s['ci95'][1])}]"


def load(slug):
    return json.loads((OUT / slug / "analysis.json").read_text())


def main():
    gp = json.loads((OUT / "gate_proteins.json").read_text())
    gt = json.loads((OUT / "gate_trials.json").read_text())
    R = {s: load(s) for s in list(PROT) + list(TRI)}
    o = ["# Ontology-only ranking baseline: summary", "", f"**{POST_HOC_LABEL}**", "",
         "Every candidate is ranked by the ontology similarity φ(q, c) alone, under the fusion's own normalisation "
         "(proteins: per-anchor z; trials: validation-file global z). Both are monotone maps of φ, so the ranking is "
         "φ's ranking, and it equals the fused score at w = 1. No text is used and no weight is fitted. Each test "
         "file was scored with the paper's per-query metric functions and the paper's query-level bootstrap "
         "(B = 2000, the zero-shot MPNet draws), so every \"φ − MPNet\" CI is paired.", "",
         "## Gate (run before any test scoring)", "",
         f"- φ reproduction, proteins (cohort-A validation file, {gp['phi']['records']} pairs, recomputed from the record "
         f"GO annotations with the confirmed matcher): max |diff| φ_X = {gp['phi']['phi_X_max_abs_diff']:.1e}, "
         f"φ_P = {gp['phi']['phi_P_max_abs_diff']:.1e}; file sha256 and pair order equal the stored export; the local "
         f"copies of the A/all score files have the same sha256 as the confirmed Hugging Face export. Pass: {gp['phi']['pass']}.",
         f"- φ reproduction, trials (TREC-CT 2022 validation file, {gt['phi']['records']} pairs, recomputed from the record "
         f"MeSH sets with the confirmed matchers): max |diff| hierarchy = {gt['phi']['phi_hierarchy_max_abs_diff']:.1e}, "
         f"exact = {gt['phi']['phi_exact_max_abs_diff']:.1e}. Pass: {gt['phi']['pass']}.",
         f"- Metric functions, trials: zero-shot MPNet text-only pooled AUC on TREC-CT 2022 reproduced "
         f"{gt['metric']['mpnet_text_pooled_reproduced']!r} vs stored {gt['metric']['mpnet_text_pooled_stored']!r} "
         f"(exact; Table III 0.795). Zero-shot primary Δ pooled AUC reproduced the confirmed analysis.json exactly "
         f"({gt['metric']['primary_delta_pooled_reproduced']['point']:.6f}, same 95% CI and p), which also checks the bootstrap draws.",
         f"- Metric functions, proteins: zero-shot MPNet text-only pooled AUC on cohort A reproduced "
         f"{gp['metric']['mpnet_text_pooled_reproduced']!r} vs stored {gp['metric']['mpnet_text_pooled_stored']!r} "
         f"(exact; Table II 0.830). Zero-shot AZ-X Δ pooled AUC reproduced the confirmed analysis.json exactly "
         f"({gp['metric']['azx_delta_pooled_reproduced']['point']:.6f}, same 95% CI and p; w = {gp['metric']['w']}).", "",
         "## Headline (primary φ: proteins exact GO-BP Jaccard X; trials hierarchy MeSH)", "",
         "| cohort | pooled AUC | hard AUC | AP | φ − MPNet pooled AUC | φ − MPNet AP | φ = 0 share (mean over queries) |",
         "|---|---|---|---|---|---|---|"]
    for s, name in {**PROT, **TRI}.items():
        r = R[s]
        v = r["primary_phi"]
        L = r["levels"][v]
        t = r["tie_shares"][v]
        o.append(f"| {name} | {c(L['pooled']['level'])} | {c(L['hard']['level'])} | {c(L['ap']['level'])} | "
                 f"{c(L['pooled']['minus_mpnet_text'], True)} | {c(L['ap']['minus_mpnet_text'], True)} | "
                 f"{t['phi0_share_mean_over_queries']:.3f} |")
    o += ["", "Hard AUC: proteins grade 2 vs 1; trials eligibility (eligible vs excluded).", ""]
    for dom, cohorts in (("proteins", PROT), ("trials", TRI)):
        Lb, order = LABELS[dom], ORDER[dom]
        for v in (("X", "P", "S") if dom == "proteins" else ("hierarchy", "exact", "shuffled")):
            role = R[next(iter(cohorts))]["phi_variants"][v]
            o += [f"## {dom.capitalize()}: φ = {v} ({role}), all table metrics", "",
                  "| cohort | " + " | ".join(Lb[m] for m in order) + " |", "|---|" + "---|" * len(order)]
            for s, name in cohorts.items():
                o.append(f"| {name} | " + " | ".join(c(R[s]["levels"][v][m]["level"]) for m in order) + " |")
            for s, name in cohorts.items():
                o.append(f"| {name}: φ − MPNet | " + " | ".join(c(R[s]["levels"][v][m]["minus_mpnet_text"], True) for m in order) + " |")
            o.append("")
        o += [f"## {dom.capitalize()}: zero-shot MPNet text only (same draws, for reference)", "",
              "| cohort | " + " | ".join(Lb[m] for m in order) + " |", "|---|" + "---|" * len(order)]
        for s, name in cohorts.items():
            o.append(f"| {name} | " + " | ".join(c(R[s]["mpnet_zeroshot_text"][m]) for m in order) + " |")
        o.append("")
    o += ["## Ties", "",
          "| cohort | φ | φ = 0 share, mean over queries | median | pooled share of pairs | queries with all φ = 0 | "
          "grade-2 candidates with φ = 0 (mean over queries) | share by grade 0/1/2 (pooled) |", "|---|---|---|---|---|---|---|---|"]
    for s, name in {**PROT, **TRI}.items():
        for v, t in R[s]["tie_shares"].items():
            bg = "/".join(f"{t['phi0_share_by_grade_pooled'].get(k, float('nan')):.3f}" for k in ("0", "1", "2"))
            o.append(f"| {name} | {v} | {t['phi0_share_mean_over_queries']:.3f} | {t['phi0_share_median']:.3f} | "
                     f"{t['phi0_share_pooled_pairs']:.3f} | {t['queries_all_phi0']} / {t['n_queries']} | "
                     f"{t['phi0_share_of_grade2_mean_over_queries']:.3f} | {bg} |")
    o += ["", "AUCs give tied candidates half credit (rank average), so they do not depend on how ties are ordered "
          "(checked: max |ΔAUC| = 0 under every reordering). AP, MRR, nDCG@10, P@10 and Recall@10 order tied "
          "candidates by file position (the paper's stable sort). The table below re-runs the same metric function "
          "with the file rows reordered (primary φ; point levels; Bclean and TREC-CT 2021 are per-fold means).", "",
          "| cohort | metric | file order (reported) | random order, mean of 5 | pessimistic (low grades first) | optimistic (high grades first) |",
          "|---|---|---|---|---|---|"]
    for s, name in {**PROT, **TRI}.items():
        key = "tie_order_sensitivity_phi_X" if s in PROT else "tie_order_sensitivity_phi_hierarchy"
        sens = R[s][key]
        blocks = [sens] if "file_order_official" in sens else [v for k, v in sens.items() if k != "note"]
        for m in blocks[0]["file_order_official"]:
            vals = {k: sum(b[k][m] for b in blocks) / len(blocks) for k in
                    ("file_order_official", "random_file_order_mean_5", "pessimistic_low_grade_first", "optimistic_high_grade_first")}
            o.append(f"| {name} | {m} | {vals['file_order_official']:.3f} | {vals['random_file_order_mean_5']:.3f} | "
                     f"{vals['pessimistic_low_grade_first']:.3f} | {vals['optimistic_high_grade_first']:.3f} |")
    e = R["trec2022"]["exploratory_reference_not_for_paper"]
    h22 = R["trec2022"]["levels"]
    o += ["", "## Sanity comparison with the exploratory numbers (not for the paper)", "",
          f"- TREC-CT 2022 φ-alone pooled AUC: hierarchy {h22['hierarchy']['pooled']['level']['point']:.4f} (exploratory {e['hierarchy']}), "
          f"exact {h22['exact']['pooled']['level']['point']:.4f} ({e['exact']}), shuffled {h22['shuffled']['pooled']['level']['point']:.4f} "
          f"({e['shuffled']}). Hierarchy and exact agree to 3 dp: same 50 test patients, same per-patient macro AUC, so there "
          "is no normalisation or subset gap. The shuffled control is a different random reassignment: the stored C2 φ uses the "
          "confirmed protocol's group-aware cyclic shift (paraphrase groups never map to each other), the exploratory control "
          "an earlier plain shuffle. Both are near chance, which is what the control is for.",
          f"- TREC-CT 2022 hard (eligibility) AUC: {h22['hierarchy']['hard']['level']['point']:.4f} here vs {e['hard_hierarchy_within_patient']} "
          "exploratory. The exploratory number is the within-patient part of a global (pair-pooled) hard AUC, which weights "
          "patients by their number of eligible × excluded pairs; this run uses the paper's per-patient macro mean. "
          "Both say φ alone barely separates eligible from excluded trials of one patient.",
          "- Proteins: the exploratory global simGIC AUC (0.674 on Lit-BM, 0.548 on HuRI, whole interactome) uses another "
          "metric and cohort. Here simGIC (φ = P) gives per-anchor pooled AUC "
          f"{R['goppi_published']['levels']['P']['pooled']['level']['point']:.3f} (A), "
          f"{R['goppi_disjoint']['levels']['P']['pooled']['level']['point']:.3f} (Bclean) and "
          f"{R['goppi_huri']['levels']['P']['pooled']['level']['point']:.3f} (HuRI); the same direction (much weaker on HuRI).", "",
          "## Reading (descriptive, for the paper team)", "",
          "- On pooled AUC and AP, ontology-only ranking is below zero-shot MPNet text-only in every cohort, with every paired "
          "95% CI below 0 (primary φ). It is far above the shuffled-ontology control (pooled AUC 0.50–0.54) everywhere "
          "except HuRI, where φ_X alone is near chance (0.518).",
          "- Proteins: simGIC (φ = P) ranks closer to text than exact Jaccard (A pooled AUC 0.811 vs MPNet 0.830, paired "
          "difference −0.019 [−0.039, +0.000]). About 90% of a protein anchor's candidates share no pruned GO-BP term with "
          "it (φ_X = 0), against 15% for φ_P.",
          "- Hard / eligibility AUC: ontology-only beats MPNet only where MPNet is at or below chance: HuRI hard AUC "
          "(φ_X 0.487 vs MPNet 0.430) and TREC-CT 2021 eligibility AUC (0.541 vs 0.508, +0.034 [+0.006, +0.061]). On "
          "TREC-CT 2022 the eligibility difference is −0.024 [−0.065, +0.017].",
          "- AP, MRR, nDCG@10, P@10 and Recall@10 of ontology-only ranking depend on how ties are ordered (table above). "
          "The reported file-order values are within 0.03 of the random-order mean in every cohort and metric (largest "
          "gaps on trials: TREC-CT 2022 MRR +0.026, P@10 +0.020; TREC-CT 2021 P@10 −0.018), so file order does not "
          "systematically favour either grade; the pessimistic and optimistic orders bound what tie handling can do.", "",
          "## Run record", "",
          "- Commands: `PYTHONHASHSEED=0 .venv/bin/python scripts/ontology_only/trials.py`, "
          "`PYTHONHASHSEED=0 .venv/bin/python scripts/ontology_only/proteins.py`, then `scripts/ontology_only/summarize.py`.",
          "- One recorded re-run (run_info_*.json `rerun_reason`): the first run ranked raw φ. Raw trials hierarchy φ has "
          "floating-point near-ties (differences about 2e-18) that raw φ orders arbitrarily and the fusion's z merges. "
          "The score was redefined as the fusion's normalised φ (the exact w = 1 end) before any result was used; "
          "levels moved by at most 1.5e-5 (see `checks.raw_phi_minus_phi_only_max_abs_level`). Nothing was tuned.",
          "- Checks per cohort (`checks` in each analysis.json): the fused score at w = 1 gives the same per-query "
          "metrics as the ontology-only score (max |diff| 0).",
          "- Files: `results/ontology_only/<cohort>/{analysis.json, report.md}` for goppi_published, goppi_disjoint, "
          "goppi_huri, trec2022, trec2021cv; `gate_proteins.json`, `gate_trials.json`, `run_info_proteins.json`, "
          "`run_info_trials.json`.", ""]
    (OUT / "summary.md").write_text("\n".join(o), encoding="utf-8")
    print("\n".join(o))


if __name__ == "__main__":
    main()
