"""report.md for one <domain>_<population>_<cohort> directory, rendered only from its analysis.json
(so every number in the report equals the JSON; summarize.py re-renders and compares)."""
from __future__ import annotations

from typing import Any, Dict


def f(x, nd=4, sign=False) -> str:
    if x is None:
        return "n/a"
    return f"{x:+.{nd}f}" if sign else f"{x:.{nd}f}"


def ci(s: Dict[str, Any], sign=True) -> str:
    lo, hi = s["ci95"]
    return f"{f(s['point'], sign=sign)} [{f(lo, sign=sign)}, {f(hi, sign=sign)}]"


def render(a: Dict[str, Any]) -> str:
    b = a["block"]
    L = [f"# {a['domain']} · {a['population']} · {a['cohort']}", "", f"**{a['label']}**", "",
         f"- Cohort: {a['cohort_description']}", f"- Fusion: {a['fusion']}", f"- Bootstrap: {a['bootstrap']}",
         f"- Negative rule: {a['rule'].get('rule') if isinstance(a['rule'], dict) else a['rule']}"]
    if a.get("coverage_note"):
        L.append(f"- Coverage: {a['coverage_note']}")
    w = b["selected_w_primary"]
    L += [f"- Selected primary w (validation only): {w['values']} (share w = 0: {f(w['share_w0'], 2)}; "
          f"{w['n_models']} models)", "",
          "## Levels and fusion gain (95% CI)", "",
          "| metric | text only | fused | Δ fused − text |", "|---|---|---|---|"]
    for m in a["metrics"]:
        L.append(f"| {m} | {ci(b['text'][m], False)} | {ci(b['fused'][m], False)} | {ci(b['delta'][m])} |")
    L += ["", "## Controls (Δ, 95% CI)", "", "| control | " + " | ".join(a["metrics"]) + " |",
          "|---|" + "---|" * len(a["metrics"])]
    for c, mets in b["controls"].items():
        L.append(f"| {c} | " + " | ".join(ci(mets[m]) for m in a["metrics"]) + " |")
    if "contrast_vs_randwin" in a:
        k = a["contrast_vs_randwin"]
        L += ["", f"## Contrast with the random-window control ({k['pairing']})", "",
              "| metric | I = Δ − Δ_random | L = text − text_random | F = fused − fused_random |", "|---|---|---|---|"]
        for m in a["metrics"]:
            L.append(f"| {m} | {ci(k['I'][m])} | {ci(k['L'][m])} | {ci(k['F'][m])} |")
        rb = a["randwin_block"]
        L += ["", "Random-window control: " + "; ".join(
            f"{m} text {ci(rb['text'][m], False)}, Δ {ci(rb['delta'][m])}" for m in a["coprimary"])]
    if "labels" in a:
        L += ["", "## Reading rule (plan §8.4, per co-primary metric)", ""]
        for m, v in a["labels"].items():
            L.append(f"- {m}: {v['label']}; ontology-guided negatives and the text-only level: {v['text_level_change']}")
    return "\n".join(L) + "\n"
