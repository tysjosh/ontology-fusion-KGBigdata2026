#!/usr/bin/env python3
"""2x2 summary across domains, read only from the analysis JSONs: summary.json, summary.md and
report_consistency.json (every report.md re-rendered from its analysis.json and compared byte for byte).

POST HOC: complementarity of inference-time fusion with ontology-guided training negatives.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import INPUTS, OUT, POST_HOC_LABEL, TRIALS_PRIMARY_O, read_json, utc, write_json  # noqa: E402
import report  # noqa: E402

SKIPPED = [
    {"item": "Trials, TREC-CT 2021 cross-validation cohort", "reason": "not leak-free: 60 of its 75 test patients are the "
     "decomposition models' training patients and the other 15 their validation patients"},
    {"item": "Trials, MeSH soft-sampling folds (clinical-trial/mesh_soft_sampling/folds_3)", "reason": "different training "
     "data per fold, only seed 42 evaluated, development-only; not part of the clean contrast"},
    {"item": "Proteins, protein-disjoint replication cohort", "reason": "not leak-free: 4,541 of its 4,942 anchors are "
     "training-partition proteins of the published split"},
    {"item": "Proteins, GO-ordinal heads scored on masked protein text", "reason": "the heads were trained on unmasked "
     "text; masked input would change their input distribution and confound the cells"},
    {"item": "checkpoint_epoch_14.pt of every run", "reason": "not the validation-selected checkpoint; best_checkpoint.pt "
     "is used everywhere"},
    {"item": "Folders of an unrelated study (orca/, ordinal/, oscar/)", "reason": "out of scope"},
    {"item": "A-pub reference on HuRI", "reason": "no stored unmasked HuRI arrays for the 15 published heads; the A-pub "
     "reference is published split only (summary only, not a paper row)"},
]


def pick(s):
    return {"point": s["point"], "ci95": s["ci95"], "ci90": s.get("ci90"), "p": s.get("p"), "n_defined": s.get("n_defined")}


def cell(blockR, blockO, con, labels, mets, extra=None):
    out = {}
    for m in mets:
        out[m] = {"random_negatives": {"text": pick(blockR["text"][m]), "fused": pick(blockR["fused"][m]),
                                       "delta_fusion": pick(blockR["delta"][m])},
                  "ontology_negatives": {"text": pick(blockO["text"][m]), "fused": pick(blockO["fused"][m]),
                                         "delta_fusion": pick(blockO["delta"][m])},
                  "difference_of_deltas_I": pick(con["I"][m]), "text_level_difference_L": pick(con["L"][m]),
                  "fused_level_difference_F": pick(con["F"][m])}
        if m in labels:
            out[m]["label"] = labels[m]["label"]
            out[m]["text_level_change"] = labels[m]["text_level_change"]
    return out


def w_info(b):
    w = b["selected_w_primary"]
    return {"values": w["values"], "share_w0": w["share_w0"], "n_models": w["n_models"]}


def main():
    tr = read_json(OUT / "_analysis" / "trials_trec2022.json")
    pr = read_json(OUT / "_analysis" / "proteins.json")
    S = {"post_hoc": True, "label": POST_HOC_LABEL, "created_utc": utc(), "gate": read_json(OUT / "gate.json"),
         "framing": "complementarity: does inference-time ontology fusion still add on top of encoders trained with "
                    "ontology-guided negatives? Not a placement comparison.", "domains": {}, "skipped": SKIPPED}
    # trials
    P, C, Lb = tr["populations"], tr["contrasts_vs_randwin"], tr["labels"]
    mets = tr["metrics"]
    t = {"cohort": "trec2022", "cohort_description": tr["cohort_description"], "fusion": tr["fusion"],
         "bootstrap": tr["bootstrap"], "coprimary": tr["coprimary"],
         "primary": {"random_negatives": "randwin, 5 seeds", "ontology_negatives": f"{TRIALS_PRIMARY_O}, 5 seeds",
                     "cells": cell(P["randwin"], P[TRIALS_PRIMARY_O], C[TRIALS_PRIMARY_O], Lb[TRIALS_PRIMARY_O], mets),
                     "pairing": C[TRIALS_PRIMARY_O]["pairing"],
                     "selected_w": {"random_negatives": w_info(P["randwin"]), "ontology_negatives": w_info(P[TRIALS_PRIMARY_O])},
                     "shuffled_control_delta": {"random_negatives": {m: pick(P["randwin"]["controls"]["C2_shuffled"][m]) for m in tr["coprimary"]},
                                                "ontology_negatives": {m: pick(P[TRIALS_PRIMARY_O]["controls"]["C2_shuffled"][m]) for m in tr["coprimary"]}},
                     "n_models": {"random_negatives": 5, "ontology_negatives": 5}},
         "secondary_pooled": {"ontology_negatives": "all 6 MeSH-guided arms, 30 models",
                              "cells": cell(P["randwin"], P["meshpooled"], C["meshpooled"], Lb["meshpooled"], tr["coprimary"]),
                              "pairing": C["meshpooled"]["pairing"], "selected_w": w_info(P["meshpooled"])},
         "per_arm": {arm: {"rule": tr["arm_rules"][arm], "text": {m: pick(P[arm]["text"][m]) for m in tr["coprimary"]},
                           "delta_fusion": {m: pick(P[arm]["delta"][m]) for m in tr["coprimary"]},
                           "I": {m: pick(C[arm]["I"][m]) for m in tr["coprimary"]} if arm in C else None,
                           "labels": Lb.get(arm), "selected_w": w_info(P[arm]),
                           "patients_without_descriptors": tr["coverage"].get(arm, {}).get("n_without_descriptors")}
                     for arm in ["randwin"] + [k for k in P if k.startswith("disease_")]},
         "reference_paper_f100_infonce": {"note": "the paper's own 2022 InfoNCE f100 models (5 seeds), uniform random "
                                                  "negatives over the whole pool; reference only",
                                          "text": {m: pick(P["paperf100"]["text"][m]) for m in tr["coprimary"]},
                                          "delta_fusion": {m: pick(P["paperf100"]["delta"][m]) for m in tr["coprimary"]}},
         "G4": {"max_abs_diff": tr["G4"]["max_abs_diff"], "old_mean_delta_pooled_auc": tr["G4"]["old_mean_delta_pooled_auc"]},
         "seeds": [13, 21, 42, 87, 123]}
    S["domains"]["trials"] = {"trec2022": t}
    # proteins
    S["domains"]["proteins"] = {"loss_and_text_note": pr["loss_and_text_note"],
                                "go_arm_selected_on_validation": pr["go_arm_selected_on_validation"]}
    for c, cc in pr["cohorts"].items():
        P, C, Lb = cc["populations"], cc["contrasts_vs_randwin"], cc["labels"]
        d = {"cohort": c, "cohort_description": cc["cohort_description"], "fusion": pr["fusion"], "bootstrap": cc["bootstrap"],
             "coprimary": pr["coprimary"], "n_anchors": cc["n_anchors"],
             "primary": {"random_negatives": "randwin, 5 seeds", "ontology_negatives": "12 GO-guided arms pooled, 60 models",
                         "cells": cell(P["randwin"], P["gopooled"], C["gopooled"], Lb["gopooled"], pr["metrics"]),
                         "pairing": C["gopooled"]["pairing"],
                         "selected_w": {"random_negatives": w_info(P["randwin"]), "ontology_negatives": w_info(P["gopooled"])},
                         "shuffled_control_delta": {"random_negatives": {m: pick(P["randwin"]["controls"]["AZ-S"][m]) for m in pr["coprimary"]},
                                                    "ontology_negatives": {m: pick(P["gopooled"]["controls"]["AZ-S"][m]) for m in pr["coprimary"]}},
                         "n_models": {"random_negatives": 5, "ontology_negatives": 60}},
             "secondary_selected": {"arm": pr["go_arm_selected_on_validation"],
                                    "cells": cell(P["randwin"], P["goselected"], C["goselected"], Lb["goselected"], pr["coprimary"]),
                                    "pairing": C["goselected"]["pairing"]},
             "per_arm": {arm: {"rule": pr["arm_rules"][arm],
                               "unannotated_anchor_share": pr["coverage"].get(arm, {}).get("share"),
                               "text": {m: pick(P[arm]["text"][m]) for m in pr["coprimary"]},
                               "delta_fusion": {m: pick(P[arm]["delta"][m]) for m in pr["coprimary"]},
                               "I": {m: pick(C[arm]["I"][m]) for m in pr["coprimary"]} if arm in C else None,
                               "labels": Lb.get(arm), "selected_w": w_info(P[arm])}
                         for arm in ["randwin"] + [k for k in P if k.startswith("go_")]}}
        if "apub" in P:
            d["reference_apub"] = {"note": "15 published unmasked InfoNCE heads, five training fractions; summary only",
                                   "text": {m: pick(P["apub"]["text"][m]) for m in pr["coprimary"]},
                                   "delta_fusion": {m: pick(P["apub"]["delta"][m]) for m in pr["coprimary"]},
                                   "f100_only": {"models": P["apub"]["f100_only"]["models"],
                                                 "text": {m: pick(P["apub"]["f100_only"]["text"][m]) for m in pr["coprimary"]},
                                                 "delta_fusion": {m: pick(P["apub"]["f100_only"]["delta"][m]) for m in pr["coprimary"]}}}
        S["domains"]["proteins"][c] = d
    S["domains"]["proteins"]["G4"] = {"max_abs_diff": pr["G4"]["max_abs_diff"]}
    write_json(OUT / "summary.json", S)
    (OUT / "summary.md").write_text(render(S), encoding="utf-8")
    # report consistency
    cons = {"checked": 0, "mismatches": []}
    for d in sorted(OUT.glob("*_*_*/analysis.json")):
        rep = d.parent / "report.md"
        cons["checked"] += 1
        if rep.read_text(encoding="utf-8") != report.render(read_json(d)):
            cons["mismatches"].append(str(d.parent.name))
    md = (OUT / "summary.md").read_text(encoding="utf-8")
    cons["summary_md_equals_render_of_summary_json"] = md == render(read_json(OUT / "summary.json"))
    cons["passed"] = not cons["mismatches"] and cons["summary_md_equals_render_of_summary_json"]
    write_json(OUT / "report_consistency.json", cons)
    print(f"summary written; report consistency {cons}")


def ci(s, sign=True):
    return report.ci(s, sign)


def render(S) -> str:
    L = ["# CDCLRES: inference-time fusion over encoders trained with ontology-guided negatives", "",
         f"**{S['label']}**", "", f"Framing: {S['framing']}", "",
         f"Gate: passed = {S['gate']['passed']} (primary G1 target {S['gate']['target']}, reproduced "
         f"{S['gate']['reproduced']}, |Δ| {S['gate']['abs_diff']:.2e}; all gates {S['gate']['all_gates_passed']})", "",
         "Prior test exposure: trials randwin and the validation-selected MeSH arm (10 checkpoints) had a stored global "
         "2022 AUC; all 65 protein heads had a stored global published-split test AUC. Nothing was selected on test; "
         "every test set was evaluated once per arm and cohort.", ""]

    def two_by_two(cells, mets, Rn, On, title):
        out = [f"### {title}", "", f"Random-window negatives: {Rn}; ontology-guided negatives: {On}.", "",
               "| metric | text, random | Δ fusion, random | text, ontology | Δ fusion, ontology | I = Δ_O − Δ_R | "
               "L = text_O − text_R | label |", "|---|---|---|---|---|---|---|---|"]
        for m in mets:
            x = cells[m]
            out.append(f"| {m} | {ci(x['random_negatives']['text'], False)} | {ci(x['random_negatives']['delta_fusion'])} | "
                       f"{ci(x['ontology_negatives']['text'], False)} | {ci(x['ontology_negatives']['delta_fusion'])} | "
                       f"{ci(x['difference_of_deltas_I'])} | {ci(x['text_level_difference_L'])} | "
                       f"{x.get('label', '')}{'; text level: ' + x['text_level_change'] if 'label' in x else ''} |")
        return out

    t = S["domains"]["trials"]["trec2022"]
    L += ["## Trials (MeSH), TREC-CT 2022", "", f"- {t['cohort_description']}", f"- Fusion: {t['fusion']}",
          f"- Bootstrap: {t['bootstrap']}", ""]
    L += two_by_two(t["primary"]["cells"], list(t["primary"]["cells"]), t["primary"]["random_negatives"],
                    t["primary"]["ontology_negatives"], "Primary 2x2 (" + t["primary"]["pairing"] + ")")
    sw = t["primary"]["selected_w"]
    L += ["", f"Selected w: random {sw['random_negatives']['values']}; ontology {sw['ontology_negatives']['values']}.",
          "Shuffled-MeSH control Δ: " + "; ".join(
              f"{m} random {ci(t['primary']['shuffled_control_delta']['random_negatives'][m])}, ontology "
              f"{ci(t['primary']['shuffled_control_delta']['ontology_negatives'][m])}" for m in t["coprimary"]), ""]
    L += two_by_two(t["secondary_pooled"]["cells"], t["coprimary"], "randwin, 5 seeds",
                    t["secondary_pooled"]["ontology_negatives"], "Secondary: pooled MeSH arms (" +
                    t["secondary_pooled"]["pairing"] + ")")
    L += ["", "### Per arm (descriptive)", "", "| arm | rule | text pooled | Δ pooled | I pooled | text AP | Δ AP | I AP | w |",
          "|---|---|---|---|---|---|---|---|---|"]
    for arm, x in t["per_arm"].items():
        L.append(f"| {arm} | {x['rule']['rule']} | {ci(x['text']['pooled'], False)} | {ci(x['delta_fusion']['pooled'])} | "
                 f"{ci(x['I']['pooled']) if x['I'] else '—'} | {ci(x['text']['ap'], False)} | {ci(x['delta_fusion']['ap'])} | "
                 f"{ci(x['I']['ap']) if x['I'] else '—'} | {x['selected_w']['values']} |")
    r = t["reference_paper_f100_infonce"]
    L += ["", f"Reference ({r['note']}): " + "; ".join(f"{m} text {ci(r['text'][m], False)}, Δ {ci(r['delta_fusion'][m])}"
                                                       for m in t["coprimary"]),
          f"G4 integrity: max |Δ| {t['G4']['max_abs_diff']:.2e}; old seed-paired mean global-AUC difference "
          f"{t['G4']['old_mean_delta_pooled_auc']['stored']:+.6f} recomputed {t['G4']['old_mean_delta_pooled_auc']['recomputed']:+.6f}", ""]
    pr = S["domains"]["proteins"]
    L += ["## Proteins (GO)", "", f"- {pr['loss_and_text_note']}",
          f"- GO arm selected on validation (secondary): {pr['go_arm_selected_on_validation']}",
          f"- G4 integrity (65 heads, published test global AUC): max |Δ| {pr['G4']['max_abs_diff']:.2e}", ""]
    for c in ("published", "huri"):
        d = pr[c]
        L += [f"### Cohort: {c}", "", f"- {d['cohort_description']}", f"- Fusion: {d['fusion']}", f"- Bootstrap: {d['bootstrap']}", ""]
        L += two_by_two(d["primary"]["cells"], list(d["primary"]["cells"]), d["primary"]["random_negatives"],
                        d["primary"]["ontology_negatives"], f"Primary 2x2, {c} (" + d["primary"]["pairing"] + ")")
        sw = d["primary"]["selected_w"]
        L += ["", f"Selected AZ-X w: random {sw['random_negatives']['values']}; ontology share w = 0: "
              f"{sw['ontology_negatives']['share_w0']:.2f} of {sw['ontology_negatives']['n_models']}.",
              "Shuffled-GO control Δ (AZ-S): " + "; ".join(
                  f"{m} random {ci(d['primary']['shuffled_control_delta']['random_negatives'][m])}, ontology "
                  f"{ci(d['primary']['shuffled_control_delta']['ontology_negatives'][m])}" for m in d["coprimary"]), ""]
        L += two_by_two(d["secondary_selected"]["cells"], d["coprimary"], "randwin, 5 seeds",
                        f"{d['secondary_selected']['arm']}, 5 seeds", f"Secondary: validation-selected GO arm, {c} (" +
                        d["secondary_selected"]["pairing"] + ")")
        L += ["", f"#### Per arm, {c} (descriptive)", "",
              "| arm | rule | unannotated share | text pooled | Δ pooled | I pooled | text hard | Δ hard | I hard |",
              "|---|---|---|---|---|---|---|---|---|"]
        for arm, x in d["per_arm"].items():
            sh = "—" if x["unannotated_anchor_share"] is None else f"{x['unannotated_anchor_share']:.3f}"
            L.append(f"| {arm} | {x['rule']['rule']} | {sh} | {ci(x['text']['pooled'], False)} | "
                     f"{ci(x['delta_fusion']['pooled'])} | {ci(x['I']['pooled']) if x['I'] else '—'} | "
                     f"{ci(x['text']['hard'], False)} | {ci(x['delta_fusion']['hard'])} | {ci(x['I']['hard']) if x['I'] else '—'} |")
        if "reference_apub" in d:
            r = d["reference_apub"]
            L += ["", f"Reference ({r['note']}): " + "; ".join(
                f"{m} text {ci(r['text'][m], False)}, Δ {ci(r['delta_fusion'][m])}" for m in d["coprimary"]),
                  f"Reference f100 only ({', '.join(r['f100_only']['models'])}): " + "; ".join(
                f"{m} text {ci(r['f100_only']['text'][m], False)}, Δ {ci(r['f100_only']['delta_fusion'][m])}"
                for m in d["coprimary"])]
        L.append("")
    L += ["## Skipped items", ""] + [f"- {s['item']}: {s['reason']}" for s in S["skipped"]]
    cov = read_json(INPUTS / "go_arm_coverage.json")
    L += ["", "Negative-rule coverage: GO arms give anchors without an annotation in their branch full-pool random "
          f"negatives (MF {cov['go_F_exact']['n_unannotated']}/{cov['go_F_exact']['n_anchors']}, CC "
          f"{cov['go_C_exact']['n_unannotated']}/{cov['go_C_exact']['n_anchors']}, BP and all-branch 0); 2 of the 60 "
          "trials training patients have no MeSH disease descriptor and take the control rule."]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    main()
