# Okapi BM25 (k1 0.9, b 0.4) — trec2022

**POST HOC: reviewer-requested baseline comparison, not preregistered; descriptive, uncorrected**

- Domain: trials; ontology: MeSH (hierarchy-aware overlap φ)
- Fusion: validation-file global z, w ∈ {0,…,0.5} by validation nDCG@10 (ties → smaller w)
- Bootstrap: query-level (patients), B = 2000, the paper's seeds and draw positions
- Score: BM25
- Command: `PYTHONHASHSEED=0 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 .venv/bin/python scripts/m3_baselines/trials_run.py --baseline bm25`
- Seeds: bootstrap rng {"2022": [31415, 2022], "2021": [31415, 2021]}, B = 2000
- Queries: 50

## Metrics (test, mean over queries; Δ = fused − text, 95% CI)

| metric | text only | fused | Δ [95% CI] | p | n | CI excludes 0 | text − MPNet zero-shot [95% CI] | Δ − Δ(MPNet) [95% CI] |
|---|---|---|---|---|---|---|---|---|
| pooled AUC | 0.6252 | 0.7070 | +0.0818 [+0.0585, +0.1075] | 0.0010 | 50 | yes | -0.1700 [-0.2062, -0.1363] | +0.0700 [+0.0495, +0.0929] |
| hard AUC (2 vs 1) | 0.4601 | 0.4891 | +0.0290 [+0.0063, +0.0525] | 0.0150 | 50 | yes | -0.0927 [-0.1303, -0.0582] | +0.0268 [+0.0089, +0.0463] |
| weak-vs-none AUC (1 vs 0) | 0.6914 | 0.7481 | +0.0567 [+0.0319, +0.0822] | 0.0010 | 50 | yes | -0.1080 [-0.1430, -0.0755] | +0.0494 [+0.0285, +0.0710] |
| AP | 0.2101 | 0.2575 | +0.0474 [+0.0241, +0.0730] | 0.0010 | 50 | yes | -0.1554 [-0.1994, -0.1167] | +0.0363 [+0.0159, +0.0581] |
| nDCG@10 | 0.3470 | 0.3760 | +0.0289 [-0.0247, +0.0819] | 0.2689 | 50 | no | -0.2036 [-0.2744, -0.1363] | +0.0366 [-0.0196, +0.0908] |
| P@10 | 0.2600 | 0.2960 | +0.0360 [-0.0140, +0.0840] | 0.1429 | 50 | no | -0.2060 [-0.2760, -0.1400] | +0.0600 [+0.0040, +0.1120] |
| MRR | 0.5238 | 0.4719 | -0.0519 [-0.1476, +0.0379] | 0.2799 | 50 | no | -0.1549 [-0.2876, -0.0217] | -0.0892 [-0.2087, +0.0264] |
| Recall@10 | 0.0442 | 0.0564 | +0.0122 [-0.0059, +0.0328] | 0.2139 | 50 | no | -0.0561 [-0.0845, -0.0306] | +0.0149 [-0.0084, +0.0365] |

MPNet zero-shot reference on the same queries and draws: pooled AUC text 0.7952, Δ +0.0119 [+0.0057, +0.0188]; hard AUC (2 vs 1) text 0.5528, Δ +0.0023 [-0.0111, +0.0140]; AP text 0.3655, Δ +0.0111 [+0.0020, +0.0202]; nDCG@10 text 0.5507, Δ -0.0076 [-0.0338, +0.0178]

## Reading rule and strength tier (fixed before running)

- pooled AUC: **survives**
- AP: **survives**
- Strength tier: **not stronger** (trained MPNet head text pooled AUC reference 0.7814)

## Selected fusion weights (validation only)

- 2022/all: {"primary": 0.4, "C1_exact": 0.5, "C2_shuffled": 0.1, "C3ii_hier_w02": 0.2, "C3ii_exact_w02": 0.2, "sens_within_patient_z": 0.3}

## Controls (Δ, 95% CI)

- C1_exact: pooled AUC +0.0584 [+0.0366, +0.0831]; hard AUC (2 vs 1) +0.0241 [-0.0004, +0.0503]; AP +0.0325 [+0.0118, +0.0560]
- C2_shuffled: pooled AUC +0.0021 [-0.0025, +0.0071]; hard AUC (2 vs 1) +0.0025 [-0.0021, +0.0069]; AP -0.0064 [-0.0136, -0.0003]
- C3ii_hier_w02: pooled AUC +0.0476 [+0.0344, +0.0626]; hard AUC (2 vs 1) +0.0119 [-0.0006, +0.0245]; AP +0.0279 [+0.0160, +0.0407]
- C3ii_exact_w02: pooled AUC +0.0338 [+0.0215, +0.0478]; hard AUC (2 vs 1) +0.0084 [-0.0034, +0.0204]; AP +0.0237 [+0.0130, +0.0353]
- sens_within_patient_z: pooled AUC +0.0570 [+0.0411, +0.0746]; hard AUC (2 vs 1) +0.0180 [+0.0039, +0.0325]; AP +0.0345 [+0.0172, +0.0530]
- hier_minus_C2: pooled AUC +0.0797 [+0.0570, +0.1049]; hard AUC (2 vs 1) +0.0265 [+0.0048, +0.0493]; AP +0.0539 [+0.0299, +0.0791]
- C3i_hier_minus_exact: pooled AUC +0.0234 [+0.0085, +0.0410]; hard AUC (2 vs 1) +0.0049 [-0.0073, +0.0170]; AP +0.0149 [+0.0049, +0.0263]
- C3ii_hier_minus_exact_w02: pooled AUC +0.0138 [+0.0074, +0.0213]; hard AUC (2 vs 1) +0.0034 [-0.0032, +0.0097]; AP +0.0042 [-0.0008, +0.0101]

Literature context (descriptive only): Kusa et al. 2023 BM25+ all fields {"2022": {"ndcg10": 0.437, "p10": 0.312}, "2021": {"ndcg10": 0.462, "p10": 0.276}}. full-corpus retrieval with TREC gains 0/1/2; ours re-ranks the judged pool with gains 0/1/3, so literature values are a lower plausibility bound.

## Checks

- Smoke (integrity only, validation subset): {"finite": true, "length_equals_stored": true, "not_constant_within_query": true, "selected_w_in_grid": true, "pass": true}
- bm25_known_item: {"n": 200, "rng": "np.random.default_rng(0).choice(48714, 200, replace=False)", "rank1_rate": 0.92, "pass_threshold": 0.9, "pass": true, "rank1_tied_share": 0.0, "mean_zero_score_fraction": 0.0, "mean_tied_share": 0.5481421152030217, "median_rank": 1.0, "frozen_after_check": true, "tokeniser_fix": null}
- determinism: {"pass": true, "check": "BM25 2022 scored twice; validation_text and test_text byte-identical (np.array_equal and sha256 of tobytes)"}
- Reruns: []
