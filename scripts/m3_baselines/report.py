"""report.md for one M3 baseline × cohort, generated from its analysis.json and run_info.json only."""
from __future__ import annotations

import json
from typing import Any, Dict

LABEL = {"pooled": "pooled AUC", "hard": "hard AUC (2 vs 1)", "easy": "easy AUC (2 vs 0)", "g1g0": "weak-vs-none AUC (1 vs 0)",
         "ap": "AP", "rr": "MRR", "ndcg10": "nDCG@10", "p10": "P@10", "r10": "Recall@10"}


def ci(s: Dict[str, Any], k: str = "ci95") -> str:
    lo, hi = s[k]
    return f"{s['point']:+.4f} [{lo:+.4f}, {hi:+.4f}]"


def render(res: Dict[str, Any], ri: Dict[str, Any]) -> str:
    L = [f"# {res['description']} — {res['cohort']}", "",
         f"**{res['label']}**", "",
         f"- Domain: {res['domain']}; ontology: {res['ontology']}",
         f"- Fusion: {res['fusion']}",
         f"- Bootstrap: {res['bootstrap']}",
         f"- Score: {ri['score_function']}"]
    for k, m in ri.get("models", {}).items():
        L.append(f"- Model `{m['repo']}` @ `{m['revision']}`")
    L += [f"- Command: `{ri['command']}`",
          f"- Seeds: bootstrap rng {json.dumps(ri['seeds']['bootstrap_rng'])}, B = {ri['seeds']['B']}",
          f"- Queries: {res.get('n_patients', res.get('n_anchors'))}", ""]
    L += ["## Metrics (test, mean over queries; Δ = fused − text, 95% CI)", "",
          "| metric | text only | fused | Δ [95% CI] | p | n | CI excludes 0 | text − MPNet zero-shot [95% CI] | Δ − Δ(MPNet) [95% CI] |",
          "|---|---|---|---|---|---|---|---|---|"]
    for m, v in res["metrics"].items():
        d = v["delta"]
        L.append(f"| {LABEL.get(m, m)} | {v['text']:.4f} | {v['fused']:.4f} | {ci(d)} | {d['p']:.4f} | {d['n_defined']} | "
                 f"{'yes' if v['fused_minus_text_ci95_excludes_zero'] else 'no'} | {ci(v['text_minus_mpnet'])} | "
                 f"{ci(v['delta_minus_mpnet_delta'])} |")
    L += ["", "MPNet zero-shot reference on the same queries and draws: " + "; ".join(
        f"{LABEL.get(m, m)} text {v['mpnet_text']:.4f}, Δ {ci(v['mpnet_delta'])}" for m, v in res["metrics"].items()
        if m in ("pooled", "ap", "hard", "ndcg10")), ""]
    L += ["## Reading rule and strength tier (fixed before running)", ""]
    L += [f"- {LABEL.get(m, m)}: **{lab}**" for m, lab in res["reading_rule"].items()]
    L += [f"- Strength tier: **{res['strength_tier']}** (trained MPNet head text pooled AUC reference "
          f"{res['trained_mpnet_text_pooled_reference']:.4f})", ""]
    L += ["## Selected fusion weights (validation only)", ""]
    for g, w in res["selected_w"].items():
        L.append(f"- {g}: {json.dumps(w)}")
    L += ["", "## Controls (Δ, 95% CI)", ""]
    for c, mets in res["controls"].items():
        parts = [f"{LABEL.get(m, m)} {ci(s)}" for m, s in mets.items() if m in ("pooled", "ap", "hard")]
        L.append(f"- {c}: " + "; ".join(parts))
    if "sensitivity_unexposed52" in res:
        u = res["sensitivity_unexposed52"]
        L += ["", f"## 52 closed-unexposed patients (descriptive, n = {u['delta']['n']})", ""]
        for m in ("pooled", "ap"):
            L.append(f"- {LABEL[m]}: Δ {ci(u['delta']['primary'][m])}; text − MPNet {ci(u['text_minus_mpnet']['primary'][m])}; "
                     f"Δ − Δ(MPNet) {ci(u['delta_minus_mpnet_delta']['primary'][m])}")
    if res.get("pre_test_exposure"):
        L += ["", f"Pre-test exposure: {res['pre_test_exposure']}"]
    if res.get("literature_context"):
        lc = res["literature_context"]
        L += ["", "Literature context (descriptive only): Kusa et al. 2023 BM25+ all fields "
              f"{json.dumps(lc['kusa2023_bm25plus_all_fields'])}. {lc['caveat']}."]
    L += ["", "## Checks", "", f"- Smoke (integrity only, validation subset): {json.dumps(ri.get('smoke'))}"]
    for k in ("bm25_known_item", "determinism", "device", "esm_timing"):
        if k in ri:
            L.append(f"- {k}: {json.dumps(ri[k])}")
    if "embeddings" in ri:
        for side, e in ri["embeddings"].items():
            L.append(f"- embeddings {side}: device check {json.dumps(e.get('device_check'))}, encoder {json.dumps(e.get('encoder'))}")
    L.append(f"- Reruns: {json.dumps(ri.get('reruns', []))}")
    L.append("")
    return "\n".join(L)
