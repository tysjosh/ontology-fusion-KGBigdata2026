"""Camera-ready reviewer request (R1): patient MeSH extraction with negation handling.

POST HOC, reviewer-requested; descriptive. The plan, fixed before running, is
results/additional_experiments/plan_exp17_negation.md.

Only the patient MeSH descriptor sets change: a descriptor is dropped when every mention
lies in a NegEx-style negation scope. Text scores, trial descriptors, models, splits,
fusion, weight grid, selection rule, shuffle mappings and bootstrap are the confirmatory
ones, run through the confirmatory code unchanged.

Usage:
    PYTHONHASHSEED=0 .venv/bin/python scripts/additional_experiments/trials_negation.py \
        --scores results/additional_experiments/_inputs/trials_confirm/results/trials_fusion_confirm/scores \
        --pins results/m3_baselines/_inputs/trials/pins_r2.json \
        --confirmatory results/additional_experiments/_inputs/trials_confirm/results/trials_fusion_confirm/analysis.json \
        --out results/additional_experiments/trials_negation
"""
from __future__ import annotations

import argparse
import ast
import importlib.util
import json
import re
import shutil
import sys
import time
from pathlib import Path
from typing import Dict, List, Sequence, Set, Tuple

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from trials_domain import concept_extractor as ce  # noqa: E402
from trials_domain import fusion_confirm as fc  # noqa: E402
from trials_domain.data_converter import CONDITION_BRANCHES, INTERVENTION_BRANCHES  # noqa: E402

LABEL = "POST HOC: reviewer-requested negation-aware patient MeSH extraction; not preregistered; descriptive"
GROUPS = ["2022/all"] + [f"2021/fold_{k}" for k in range(5)]
VARIANTS = ("hierarchy", "exact", "shuffled")
METRICS_OUT = ("pooled", "hard", "g1g0", "ap", "ndcg10")
SCOPE = 6

PRE = ["no evidence of", "no history of", "no signs of", "no sign of", "negative for", "free of",
       "absence of", "rules out", "ruled out", "rule out", "no", "not", "denies", "denied", "deny",
       "denying", "without", "never", "none", "absent", "nor"]
POST = ["was ruled out", "were ruled out", "is ruled out", "is negative", "was negative", "were negative",
        "not seen", "not present", "unlikely"]
TERMINATE = {"but", "however", "although", "though", "except", "aside", "apart", "which", "who", "yet",
             "still", "while", "whereas"}
_SENT = re.compile(r"[.;?!\n]")


def _load(rel: str, name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


an = _load("scripts/trials_fusion_confirm/analyze.py", "an_tr")
score = _load("scripts/trials_fusion_confirm/score.py", "score_tr")


# --------------------------------------------------------------------------- extraction
def tokens_with_context(text: str):
    """The study tokenizer (same regex, same de-identification strip), plus each token's
    sentence id and clause id (clauses split at commas) from character offsets."""
    cleaned = ce._DEID.sub(" ", text or "")
    toks, sent, clause = [], [], []
    for m in ce._TOKEN.finditer(cleaned):
        before = cleaned[:m.start()]
        toks.append(m.group(0).lower())
        sent.append(len(_SENT.findall(before)))
        clause.append(len(_SENT.findall(before)) * 100000 + before.count(","))
    return toks, sent, clause


def spans(text: str, index, restrict) -> List[Tuple[int, int, str]]:
    """``extract_concepts`` with every accepted match kept as (start, size, ui).
    Same longest-first, non-overlapping scan, guards and branch filter."""
    tokens = ce._tokenize(text)
    n = len(tokens)
    consumed = [False] * n
    found = []
    keep = tuple(restrict) if restrict else None
    for size in range(min(ce.MAX_NGRAM, n), 0, -1):
        for start in range(0, n - size + 1):
            if any(consumed[start:start + size]):
                continue
            surface = " ".join(tokens[start:start + size])
            ui = index.term_to_ui.get(ce.normalize_term(surface))
            if ui is None or not ce._acceptable(surface, size):
                continue
            if keep is not None and not index.in_subtree(ui, keep):
                continue
            for i in range(start, start + size):
                consumed[i] = True
            found.append((start, size, ui))
    return found


def ordered_uis(found) -> List[str]:
    out, seen = [], set()
    for _s, _z, ui in sorted(found, key=lambda t: t[0]):
        if ui not in seen:
            seen.add(ui)
            out.append(ui)
    return out


def negated_mask(toks: List[str], sent: List[int], clause: List[int]) -> List[bool]:
    n = len(toks)
    neg = [False] * n

    def match(i, phrase):
        w = phrase.split()
        return toks[i:i + len(w)] == w, len(w)

    for i in range(n):
        for p in PRE:
            ok, L = match(i, p)
            if ok:
                j, k = i + L, 0
                while j < n and k < SCOPE and clause[j] == clause[i + L - 1] and toks[j] not in TERMINATE:
                    neg[j] = True
                    j += 1
                    k += 1
                break
        for p in POST:
            ok, L = match(i, p)
            if ok:
                j, k = i - 1, 0
                while j >= 0 and k < SCOPE and clause[j] == clause[i] and toks[j] not in TERMINATE:
                    neg[j] = True
                    j -= 1
                    k += 1
                break
    return neg


def patient_sets(topics, index, negation: bool):
    out, dropped = {}, {}
    for t in topics:
        text = t["narrative"]
        toks, sent, clause = tokens_with_context(text)
        if toks != ce._tokenize(text):
            raise SystemExit(f"tokenizer mismatch for {t['topic_id']}")
        neg = negated_mask(toks, sent, clause) if negation else [False] * len(toks)
        sets = []
        for restrict in (CONDITION_BRANCHES, INTERVENTION_BRANCHES):
            f = spans(text, index, restrict)
            keep_ui = {ui for s, z, ui in f if not all(neg[s:s + z])}
            gone = sorted({ui for _s, _z, ui in f} - keep_ui)
            dropped.setdefault(t["topic_id"], []).extend(gone)
            sets.append([u for u in ordered_uis(f) if u in keep_ui])
        out[t["topic_id"]] = list(dict.fromkeys(sets[0] + sets[1]))
    return out, dropped


# --------------------------------------------------------------------------- phi
def phi_group(d, sel, patient_uris, trial_uris, matchers):
    new = {}
    for split in ("validation", "test"):
        q = d[f"{split}_patients"].astype(str)
        ncts = d[f"{split}_nct_ids"].astype(str)
        tu = [patient_uris[p] for p in q]
        ru = [trial_uris[c] for c in ncts]
        new[f"{split}_phi_hierarchy"] = fc.phi_scores(matchers["hierarchy"], tu, ru)
        new[f"{split}_phi_exact"] = fc.phi_scores(matchers["exact"], tu, ru)
        shuf = fc.shuffled_topic_uris(q, tu, sel["shuffle_mapping"][split])
        new[f"{split}_phi_shuffled"] = fc.phi_scores(matchers["hierarchy"], shuf, ru)
    return new


def build_tree(scores: Path, dst: Path, patient_uris, trial_uris, matchers, grid, check_equal: bool):
    report = {}
    for g in GROUPS:
        src = scores / g
        sel = json.loads((src / "selected_w.json").read_text())
        (dst / g).mkdir(parents=True, exist_ok=True)
        cache = None
        for name, rec in sel["models"].items():
            with np.load(src / f"{name}.npz", allow_pickle=False) as z:
                d = {k: z[k] for k in z.files}
            if cache is None:
                cache = phi_group(d, sel, patient_uris, trial_uris, matchers)
                if check_equal:
                    bad = [k for k, v in cache.items() if not np.array_equal(v, d[k])]
                    if bad:
                        raise SystemExit(f"gate 3 failed in {g}: {bad}")
                report[g] = {k: {"changed_pairs": int(np.sum(cache[k] != d[k]))} for k in cache}
            for k in cache:
                if len(cache[k]) != len(d[k]):
                    raise SystemExit(f"length mismatch {g} {name} {k}")
                d[k] = cache[k]
            np.savez(dst / g / f"{name}.npz", **d)
            prep = {"grades": d["validation_grades"], "queries": d["validation_patients"]}
            for v in rec["variants"]:
                rec["variants"][v] = score.selection_record(d["validation_text"], d[f"validation_phi_{v}"], prep, grid)
        (dst / g / "selected_w.json").write_text(json.dumps(fc.json_safe(sel), indent=2) + "\n")
    return report


def analyse(tree: Path, pins, grid):
    a = pins["analysis"]
    res = {}
    c22 = an.assemble_2022(tree, grid)
    res["2022"] = an.cohort_analysis("2022", an.D_2022(c22, c22["trained"]), an.D_2022(c22, ["zeroshot"]),
                                     c22["patients"], c22["patients"], {"trained": c22["trained"]}, pins, a["B"],
                                     c22["condition_signal"], fractions=c22["fractions"])
    cv = pins["cohort2021"]
    c21 = an.assemble_2021(tree, grid, cv["seeds"], cv["n_folds"])
    res["2021"] = an.cohort_analysis("2021", c21["D_trained"], c21["D_zeroshot"], c21["trained_patients"],
                                     c21["zeroshot_patients"], {"trained": c21["trained"]}, pins, a["B"],
                                     c21["condition_signal"])
    w = {}
    for g in GROUPS:
        s = json.loads((tree / g / "selected_w.json").read_text())
        w[g] = {n: r["variants"]["hierarchy"]["global_z"]["w"] for n, r in s["models"].items()}
    return an.strip(res), w


def table(res):
    return {f"{y}/{k}": {m: {"point": c[k]["primary"][m]["point"], "ci95": c[k]["primary"][m]["ci95"]}
                         for m in METRICS_OUT} for y, c in res.items() for k in ("trained", "zeroshot")}


def main() -> int:
    fc.require_hashseed()
    ap = argparse.ArgumentParser()
    ap.add_argument("--scores", type=Path, required=True)
    ap.add_argument("--pins", type=Path, required=True)
    ap.add_argument("--confirmatory", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    if args.out.exists():
        raise SystemExit(f"{args.out} exists; refusing to overwrite")
    t0 = time.time()
    pins = json.loads(args.pins.read_text())
    grid = pins["analysis"]["weight_grid"]
    config = score.load_config()
    matchers = fc.build_matchers(config)
    index = matchers["hierarchy"].index if hasattr(matchers["hierarchy"], "index") else None
    if index is None:
        from trials_domain.mesh_ontology import MeshIndex
        index = MeshIndex.build_or_load(config.mesh_descriptor_path, config.mesh_index_cache)
    topics = [json.loads(l) for l in open(ROOT / "preprocess/trec_ct/topics.jsonl")]
    stored = {t["topic_id"]: ast.literal_eval(t["mesh_uris"]) if isinstance(t["mesh_uris"], str) else t["mesh_uris"]
              for t in topics}
    gates = {}
    # gate 1 and 2
    base = {t["topic_id"]: list(dict.fromkeys(
        ce.extract_concepts(t["narrative"], index, restrict_branches=CONDITION_BRANCHES) +
        ce.extract_concepts(t["narrative"], index, restrict_branches=INTERVENTION_BRANCHES))) for t in topics}
    gates["1_extractor_reproduces_stored_patient_sets"] = all(base[k] == stored[k] for k in stored)
    plain, _ = patient_sets(topics, index, negation=False)
    gates["2_span_extractor_equals_study_extractor"] = all(plain[k] == base[k] for k in base)
    if not all(gates.values()):
        raise SystemExit(f"gates failed: {gates}")
    trial_uris = {}
    with open(ROOT / "preprocess/trec_ct/trials.jsonl") as fh:
        for line in fh:
            r = json.loads(line)
            u = r["mesh_uris"]
            trial_uris[r["nct_id"]] = ast.literal_eval(u) if isinstance(u, str) else list(u)
    work = args.out / "_work"
    # gate 3 + 4: stored sets reproduce stored phi and the confirmatory analysis
    build_tree(args.scores, work / "stored_sets", stored, trial_uris, matchers, grid, check_equal=True)
    gates["3_phi_recomputed_equals_stored"] = True
    rep, _ = analyse(work / "stored_sets", pins, grid)
    conf = json.loads(args.confirmatory.read_text())["cohorts"]
    eq = all(rep[y][k]["primary"][m]["point"] == conf[y][k]["primary"][m]["point"] and
             list(rep[y][k]["primary"][m]["ci95"]) == list(conf[y][k]["primary"][m]["ci95"])
             for y in rep for k in ("trained", "zeroshot") for m in METRICS_OUT)
    gates["4_analysis_reproduces_confirmatory"] = eq
    if not eq:
        raise SystemExit("gate 4 failed")
    # negation run
    negset, dropped = patient_sets(topics, index, negation=True)
    changed = build_tree(args.scores, work / "negation", negset, trial_uris, matchers, grid, check_equal=False)
    res, weights = analyse(work / "negation", pins, grid)
    shutil.rmtree(work)
    names = {}
    for p, uis in dropped.items():
        names[p] = [index.ui_to_name.get(u, u) for u in uis]
    n_drop = sum(len(v) for v in dropped.values())
    out = {"label": LABEL, "post_hoc": True, "plan": "results/additional_experiments/plan_exp17_negation.md",
           "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "seconds": round(time.time() - t0, 1),
           "gates": gates,
           "extraction": {"n_topics": len(topics), "n_descriptors_stored": sum(len(v) for v in stored.values()),
                          "n_descriptors_dropped": n_drop,
                          "n_topics_affected": sum(1 for v in dropped.values() if v),
                          "dropped_by_topic": {p: v for p, v in names.items() if v}},
           "pairs_with_changed_phi": changed,
           "selected_w_hierarchy_global_z": weights,
           "confirmatory": table({y: conf[y] for y in ("2022", "2021")}),
           "negation": table(res)}
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "analysis.json").write_text(json.dumps(fc.json_safe(out), indent=2) + "\n")
    (args.out / "patient_mesh_negation.json").write_text(json.dumps(negset, indent=1) + "\n")
    print(json.dumps({"gates": gates, "extraction": {k: v for k, v in out["extraction"].items() if k != "dropped_by_topic"}}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
