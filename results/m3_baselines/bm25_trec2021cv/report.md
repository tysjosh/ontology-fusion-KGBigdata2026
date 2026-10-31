# Okapi BM25 (k1 0.9, b 0.4) — trec2021cv

**POST HOC: reviewer-requested baseline comparison, not preregistered; descriptive, uncorrected**

- Domain: trials; ontology: MeSH (hierarchy-aware overlap φ)
- Fusion: validation-file global z, w ∈ {0,…,0.5} by validation nDCG@10 (ties → smaller w)
- Bootstrap: query-level (patients), B = 2000, the paper's seeds and draw positions
- Score: BM25
- Command: `PYTHONHASHSEED=0 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 .venv/bin/python scripts/m3_baselines/trials_run.py --baseline bm25`
- Seeds: bootstrap rng {"2022": [31415, 2022], "2021": [31415, 2021]}, B = 2000
- Queries: 75

## Metrics (test, mean over queries; Δ = fused − text, 95% CI)

| metric | text only | fused | Δ [95% CI] | p | n | CI excludes 0 | text − MPNet zero-shot [95% CI] | Δ − Δ(MPNet) [95% CI] |
|---|---|---|---|---|---|---|---|---|
| pooled AUC | 0.6163 | 0.6925 | +0.0762 [+0.0604, +0.0923] | 0.0010 | 75 | yes | -0.1560 [-0.1811, -0.1318] | +0.0727 [+0.0569, +0.0885] |
| hard AUC (2 vs 1) | 0.4155 | 0.4566 | +0.0412 [+0.0280, +0.0552] | 0.0010 | 75 | yes | -0.0925 [-0.1142, -0.0708] | +0.0370 [+0.0245, +0.0502] |
| weak-vs-none AUC (1 vs 0) | 0.7432 | 0.7874 | +0.0442 [+0.0287, +0.0609] | 0.0010 | 75 | yes | -0.0967 [-0.1218, -0.0697] | +0.0424 [+0.0271, +0.0589] |
| AP | 0.2322 | 0.2873 | +0.0551 [+0.0400, +0.0719] | 0.0010 | 75 | yes | -0.1500 [-0.1811, -0.1206] | +0.0529 [+0.0381, +0.0695] |
| nDCG@10 | 0.3430 | 0.4289 | +0.0859 [+0.0503, +0.1233] | 0.0010 | 75 | yes | -0.2397 [-0.2972, -0.1844] | +0.0907 [+0.0528, +0.1296] |
| P@10 | 0.2120 | 0.2893 | +0.0773 [+0.0413, +0.1133] | 0.0010 | 75 | yes | -0.2293 [-0.2813, -0.1773] | +0.0840 [+0.0480, +0.1187] |
| MRR | 0.4411 | 0.4859 | +0.0448 [-0.0388, +0.1299] | 0.2899 | 75 | no | -0.2390 [-0.3359, -0.1383] | +0.0468 [-0.0431, +0.1379] |
| Recall@10 | 0.0394 | 0.0588 | +0.0194 [+0.0085, +0.0320] | 0.0020 | 75 | yes | -0.0541 [-0.0758, -0.0358] | +0.0193 [+0.0080, +0.0322] |

MPNet zero-shot reference on the same queries and draws: pooled AUC text 0.7723, Δ +0.0035 [+0.0016, +0.0057]; hard AUC (2 vs 1) text 0.5079, Δ +0.0042 [+0.0015, +0.0074]; AP text 0.3823, Δ +0.0021 [-0.0007, +0.0050]; nDCG@10 text 0.5828, Δ -0.0049 [-0.0143, +0.0038]

## Reading rule and strength tier (fixed before running)

- pooled AUC: **survives**
- AP: **survives**
- Strength tier: **not stronger** (trained MPNet head text pooled AUC reference 0.7698)

## Selected fusion weights (validation only)

- 2021/fold_0: {"primary": 0.2, "C1_exact": 0.2, "C2_shuffled": 0.1, "C3ii_hier_w02": 0.2, "C3ii_exact_w02": 0.2, "sens_within_patient_z": 0.3}
- 2021/fold_1: {"primary": 0.5, "C1_exact": 0.5, "C2_shuffled": 0.0, "C3ii_hier_w02": 0.2, "C3ii_exact_w02": 0.2, "sens_within_patient_z": 0.5}
- 2021/fold_2: {"primary": 0.5, "C1_exact": 0.5, "C2_shuffled": 0.5, "C3ii_hier_w02": 0.2, "C3ii_exact_w02": 0.2, "sens_within_patient_z": 0.5}
- 2021/fold_3: {"primary": 0.5, "C1_exact": 0.5, "C2_shuffled": 0.1, "C3ii_hier_w02": 0.2, "C3ii_exact_w02": 0.2, "sens_within_patient_z": 0.5}
- 2021/fold_4: {"primary": 0.4, "C1_exact": 0.4, "C2_shuffled": 0.0, "C3ii_hier_w02": 0.2, "C3ii_exact_w02": 0.2, "sens_within_patient_z": 0.4}

## Controls (Δ, 95% CI)

- C1_exact: pooled AUC +0.0690 [+0.0534, +0.0851]; hard AUC (2 vs 1) +0.0416 [+0.0259, +0.0578]; AP +0.0546 [+0.0398, +0.0710]
- C2_shuffled: pooled AUC -0.0057 [-0.0120, -0.0005]; hard AUC (2 vs 1) +0.0026 [-0.0010, +0.0070]; AP -0.0063 [-0.0171, +0.0012]
- C3ii_hier_w02: pooled AUC +0.0403 [+0.0320, +0.0491]; hard AUC (2 vs 1) +0.0145 [+0.0079, +0.0214]; AP +0.0251 [+0.0175, +0.0334]
- C3ii_exact_w02: pooled AUC +0.0362 [+0.0279, +0.0456]; hard AUC (2 vs 1) +0.0152 [+0.0078, +0.0232]; AP +0.0253 [+0.0175, +0.0336]
- sens_within_patient_z: pooled AUC +0.0780 [+0.0611, +0.0956]; hard AUC (2 vs 1) +0.0427 [+0.0302, +0.0560]; AP +0.0592 [+0.0431, +0.0772]
- hier_minus_C2: pooled AUC +0.0820 [+0.0653, +0.0999]; hard AUC (2 vs 1) +0.0386 [+0.0251, +0.0529]; AP +0.0614 [+0.0433, +0.0831]
- C3i_hier_minus_exact: pooled AUC +0.0072 [+0.0006, +0.0143]; hard AUC (2 vs 1) -0.0004 [-0.0056, +0.0052]; AP +0.0005 [-0.0039, +0.0047]
- C3ii_hier_minus_exact_w02: pooled AUC +0.0041 [+0.0009, +0.0076]; hard AUC (2 vs 1) -0.0007 [-0.0044, +0.0029]; AP -0.0002 [-0.0027, +0.0019]

## 52 closed-unexposed patients (descriptive, n = 52)

- pooled AUC: Δ +0.0830 [+0.0628, +0.1032]; text − MPNet -0.1595 [-0.1902, -0.1291]; Δ − Δ(MPNet) +0.0784 [+0.0586, +0.0993]
- AP: Δ +0.0521 [+0.0358, +0.0707]; text − MPNet -0.1469 [-0.1823, -0.1131]; Δ − Δ(MPNet) +0.0496 [+0.0330, +0.0685]

Pre-test exposure: trials smoke and selection use 2021 topics that are 2021-CV test patients (protocol §0 exposed_topics)

Literature context (descriptive only): Kusa et al. 2023 BM25+ all fields {"2022": {"ndcg10": 0.437, "p10": 0.312}, "2021": {"ndcg10": 0.462, "p10": 0.276}}. full-corpus retrieval with TREC gains 0/1/2; ours re-ranks the judged pool with gains 0/1/3, so literature values are a lower plausibility bound.

## Checks

- Smoke (integrity only, validation subset): {"finite": true, "length_equals_stored": true, "not_constant_within_query": true, "selected_w_in_grid": true, "pass": true}
- bm25_known_item: {"n": 200, "rng": "np.random.default_rng(0).choice(48714, 200, replace=False)", "rank1_rate": 0.92, "pass_threshold": 0.9, "pass": true, "rank1_tied_share": 0.0, "mean_zero_score_fraction": 0.0, "mean_tied_share": 0.5481421152030217, "median_rank": 1.0, "frozen_after_check": true, "tokeniser_fix": null}
- determinism: {"pass": true, "check": "BM25 2022 scored twice; validation_text and test_text byte-identical (np.array_equal and sha256 of tobytes)"}
- Reruns: []
