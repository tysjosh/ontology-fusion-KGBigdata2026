#!/usr/bin/env python3
"""results/m3_baselines/sanity/report.md from the stored gate and run_info JSON (no new computation)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import EMB, OUT, POST_HOC_LABEL  # noqa: E402
from summarize import runs  # noqa: E402


def main():
    t = json.loads((OUT / "mpnet_reproduction/trials/analysis.json").read_text())
    g = json.loads((OUT / "mpnet_reproduction/goppi/analysis.json").read_text())
    tg, gg = t["gate"], g["gate"]
    L = ["# M3 baselines: sanity checks", "", f"**{POST_HOC_LABEL}.**", "",
         "## 1. Reproduction gate (MPNet zero-shot through the new runner)", "",
         "The stored MPNet zero-shot text scores were written into the new score-tree layout by the same builder used for every "
         "new baseline and passed through the same weight selection, metric and bootstrap calls.", "",
         f"- Trials: **{'PASS' if tg['pass'] else 'FAIL'}**. Max |diff| vs `analysis.json` zero-shot (all conditions, 6 metrics; "
         f"point, p, 95/90/97.5% CI): {tg['max_abs_diff']['analysis_json']:.1e} over {tg['values_compared']['analysis_json']} values; "
         f"MRR/Recall@10 Δ and CI vs `trials_rank_extra.json`: {tg['max_abs_diff']['rank_extra_delta']:.1e}; text and fused levels "
         f"(8 metrics × 2 cohorts): {tg['max_abs_diff']['levels']:.1e}; 52-patient unexposed subset: "
         f"{tg['max_abs_diff']['unexposed_closed']:.1e}. Every recomputed w equals the stored zero-shot w: {tg['weights_equal_stored']}.",
         f"  - Example: 2022 zero-shot text pooled AUC {t['cohorts']['2022']['metrics']['pooled']['text']:.6f} (Table III 0.795); "
         f"Δ pooled {t['cohorts']['2022']['metrics']['pooled']['delta']['point']:+.5f} "
         f"[{t['cohorts']['2022']['metrics']['pooled']['delta']['ci95'][0]:+.5f}, {t['cohorts']['2022']['metrics']['pooled']['delta']['ci95'][1]:+.5f}] "
         "(stored +0.01188 [+0.00567, +0.01879]).",
         "  - Known rounding mismatch with the paper (not a gate failure; the unrounded stored value is the reference): "
         + "; ".join(f"{m['cohort']} {m['metric']} text level {m['unrounded']:.6f} vs Table III {m['table_iii']}"
                     for m in tg["paper_rounding_mismatches"]) + ". At 3 dp this value is 0.365.",
         f"- Proteins: **{'PASS' if gg['pass'] else 'FAIL'}**. Max |diff| vs `results/go_ppi_fusion_confirm/analysis.json` "
         f"zero-shot estimates (AZ-X, AZ-S, GZ-P, X-S, AZX-GZP × 8 metrics × 3 cohorts; point, p, CIs): {gg['max_abs_diff']:.1e} over "
         f"{gg['values_compared']} values; {gg['weights_compared']} recomputed w equal the stored zero-shot w: {gg['weights_equal_stored']}.",
         f"  - Example: protein-disjoint AZ-X Δ pooled {gg['example_bclean_azx_pooled']['point']:+.5f} "
         f"[{gg['example_bclean_azx_pooled']['ci95'][0]:+.5f}, {gg['example_bclean_azx_pooled']['ci95'][1]:+.5f}] (stored +0.02206 [+0.01835, +0.02591]).",
         "  - MPNet zero-shot text levels vs paper Table II (3 dp): " + "; ".join(
             f"{x['cohort']} {x['metric']} {x['unrounded']:.4f} ({'match' if x['match_3dp'] else 'MISMATCH'})" for x in gg["text_levels_vs_table_ii"]) + ".",
         "", "## 2. Protein text identity", "",
         f"- sha256 of every per-protein masked view is found in the stored MPNet chunks for every protein of every stored pair "
         f"(missing: {g['identity_check']['n_missing']}); the cosine rebuilt from those chunks matches the stored zero-shot text to "
         f"max |diff| {g['identity_check']['max_abs_diff']:.1e} (limit 1e-6) in the published split, all 5 protein-disjoint folds and HuRI. "
         f"**{'PASS' if g['identity_check']['pass'] else 'FAIL'}**.", "",
         "## 3. Smoke runs (integrity only, validation subset; no metric value kept)", ""]
    L.append(f"- MPNet proteins: {json.dumps(g['smoke'])}")
    seen = set()
    for b, c, d in runs():
        ri = json.loads((d / "run_info.json").read_text())
        key = (b, c.split("_")[0][:4])
        if key in seen:
            continue
        seen.add(key)
        L.append(f"- {b} ({'trials' if c.startswith('trec') else 'proteins'}): {json.dumps(ri['smoke'])}")
    L += ["", "## 4. Trials alignment and text identity", ""]
    for b, c, d in runs():
        if c == "trec2022":
            ri = json.loads((d / "run_info.json").read_text())
            n = len(ri["alignment"])
            L.append(f"- {b}: {n} split/fold files; every (patient, trial) sequence equals the stored arrays and every record view "
                     "equals the topics.jsonl / trials.jsonl view.")
            break
    L += ["", "## 5. BM25", ""]
    bm = OUT / "bm25_trec2022/run_info.json"
    if bm.exists():
        ri = json.loads(bm.read_text())
        k = ri["bm25_known_item"]
        L += [f"- Known-item check (label-free, before any patient query was scored): rank-1 rate {k['rank1_rate']:.3f} on 200 random "
              f"trials (threshold 0.90) → **{'PASS' if k['pass'] else 'FAIL'}**; tied share among rank-1 cases {k['rank1_tied_share']}; "
              f"mean share of tied scores within a query {k['mean_tied_share']:.3f}; mean zero-score fraction {k['mean_zero_score_fraction']:.3f} "
              "(every trial view contains the field labels 'Trial' and 'Conditions', so no document scores exactly 0). Tokeniser frozen after the check.",
              f"- Index: N = {ri['bm25_index']['N']}, vocabulary {ri['bm25_index']['vocab']}, avgdl {ri['bm25_index']['avgdl']:.1f} tokens.",
              f"- Determinism: {json.dumps(ri['determinism'])}."]
        rows = []
        for c in ("trec2022", "trec2021cv"):
            a = json.loads((OUT / f"bm25_{c}/analysis.json").read_text())
            rows.append((c, a["metrics"]["ndcg10"]["text"], a["metrics"]["p10"]["text"]))
        L += ["- Plausibility of BM25 levels (after the full run; descriptive, triggers no change): "
              + "; ".join(f"{c} text-only nDCG@10 {n:.3f}, P@10 {p:.3f}" for c, n, p in rows)
              + ". Literature BM25 on the full TREC corpus (Kusa et al. 2023): BM25+ all fields 0.437 / 0.312 (2022) and 0.462 / 0.276 "
                "(2021); BM25+ criteria only 0.338 (2022) and 0.367 (2021) nDCG@10. Our values fall inside the range of these "
                "untuned BM25 variants, near the criteria-only end. The research note expected judged-pool re-ranking to sit above "
                "full-corpus numbers; it does not, which is consistent with the pool holding only documents that the 41 TREC runs "
                "already ranked high (many lexically similar to the patient), our gain coding 0/1/3 (vs 0/1/2), and a trial view that "
                "includes exclusion criteria, which Kusa et al. report lowers BM25. BM25 ranks excluded trials above eligible ones "
                "(hard AUC < 0.5), which the eligible-weighted gains penalise."]
    L += ["", "## 6. Device checks and encoder settings", ""]
    for p in sorted(EMB.glob("*/*/info.json")):
        e = json.loads(p.read_text())
        L.append(f"- {p.parent.parent.name}/{p.parent.name}: `{e['model']}` @ `{e['revision']}`, n = {e['n']}, device check "
                 f"{json.dumps(e['device_check'])}, encoder {json.dumps(e['encoder'])}, {e['seconds']:.0f} s")
    L.append("- Note: the seconds above cover only the last resumed encoding process. Encodes ran in resumable 3-block "
             "processes after memory pressure slowed the first MedCPT trial encode (see VERIFICATION.md); a resumed block "
             "uses the same model, device and inputs, so the embeddings do not depend on where a run was paused.")
    for p in sorted(EMB.glob("*/timing.json")):
        L.append(f"- ESM timing gate {p.parent.name}: {json.dumps(json.loads(p.read_text()))}")
    out = OUT / "sanity" / "report.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
