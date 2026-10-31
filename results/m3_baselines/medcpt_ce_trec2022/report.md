# MedCPT cross-encoder, zero-shot — trec2022

**POST HOC: reviewer-requested baseline comparison, not preregistered; descriptive, uncorrected**

- Domain: trials; ontology: MeSH (hierarchy-aware overlap φ)
- Fusion: validation-file global z, w ∈ {0,…,0.5} by validation nDCG@10 (ties → smaller w)
- Bootstrap: query-level (patients), B = 2000, the paper's seeds and draw positions
- Score: cross-encoder relevance logit of [patient view, trial title. rest], max_length 512
- Model `ncbi/MedCPT-Cross-Encoder` @ `71caf65d4927987813984f54c284405a13fcca49`
- Command: `PYTHONHASHSEED=0 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 .venv/bin/python scripts/m3_baselines/medcpt_ce_run.py --baseline medcpt_ce`
- Seeds: bootstrap rng {"2022": [31415, 2022], "2021": [31415, 2021]}, B = 2000
- Queries: 50

## Metrics (test, mean over queries; Δ = fused − text, 95% CI)

| metric | text only | fused | Δ [95% CI] | p | n | CI excludes 0 | text − MPNet zero-shot [95% CI] | Δ − Δ(MPNet) [95% CI] |
|---|---|---|---|---|---|---|---|---|
| pooled AUC | 0.7677 | 0.7677 | +0.0000 [+0.0000, +0.0000] | 1.0000 | 50 | no | -0.0275 [-0.0563, +0.0007] | -0.0119 [-0.0188, -0.0057] |
| hard AUC (2 vs 1) | 0.5852 | 0.5852 | +0.0000 [+0.0000, +0.0000] | 1.0000 | 50 | no | +0.0324 [+0.0001, +0.0640] | -0.0023 [-0.0140, +0.0111] |
| weak-vs-none AUC (1 vs 0) | 0.7103 | 0.7103 | +0.0000 [+0.0000, +0.0000] | 1.0000 | 50 | no | -0.0891 [-0.1246, -0.0533] | -0.0073 [-0.0147, +0.0009] |
| AP | 0.3618 | 0.3618 | +0.0000 [+0.0000, +0.0000] | 1.0000 | 50 | no | -0.0037 [-0.0344, +0.0263] | -0.0111 [-0.0202, -0.0020] |
| nDCG@10 | 0.5732 | 0.5732 | +0.0000 [+0.0000, +0.0000] | 1.0000 | 50 | no | +0.0225 [-0.0357, +0.0814] | +0.0076 [-0.0178, +0.0338] |
| P@10 | 0.4760 | 0.4760 | +0.0000 [+0.0000, +0.0000] | 1.0000 | 50 | no | +0.0100 [-0.0500, +0.0700] | +0.0240 [-0.0060, +0.0540] |
| MRR | 0.6708 | 0.6708 | +0.0000 [+0.0000, +0.0000] | 1.0000 | 50 | no | -0.0079 [-0.1134, +0.1042] | -0.0373 [-0.1142, +0.0375] |
| Recall@10 | 0.1028 | 0.1028 | +0.0000 [+0.0000, +0.0000] | 1.0000 | 50 | no | +0.0025 [-0.0140, +0.0186] | +0.0027 [-0.0075, +0.0129] |

MPNet zero-shot reference on the same queries and draws: pooled AUC text 0.7952, Δ +0.0119 [+0.0057, +0.0188]; hard AUC (2 vs 1) text 0.5528, Δ +0.0023 [-0.0111, +0.0140]; AP text 0.3655, Δ +0.0111 [+0.0020, +0.0202]; nDCG@10 text 0.5507, Δ -0.0076 [-0.0338, +0.0178]

## Reading rule and strength tier (fixed before running)

- pooled AUC: **vanishes**
- AP: **vanishes**
- Strength tier: **not stronger** (trained MPNet head text pooled AUC reference 0.7814)

## Selected fusion weights (validation only)

- 2022/all: {"primary": 0.0, "C1_exact": 0.5, "C2_shuffled": 0.2, "C3ii_hier_w02": 0.2, "C3ii_exact_w02": 0.2, "sens_within_patient_z": 0.0}

## Controls (Δ, 95% CI)

- C1_exact: pooled AUC +0.0173 [-0.0006, +0.0379]; hard AUC (2 vs 1) -0.0082 [-0.0301, +0.0102]; AP -0.0108 [-0.0344, +0.0132]
- C2_shuffled: pooled AUC +0.0010 [-0.0093, +0.0167]; hard AUC (2 vs 1) -0.0015 [-0.0081, +0.0050]; AP -0.0104 [-0.0224, +0.0036]
- C3ii_hier_w02: pooled AUC +0.0280 [+0.0172, +0.0405]; hard AUC (2 vs 1) -0.0023 [-0.0149, +0.0080]; AP +0.0176 [+0.0055, +0.0309]
- C3ii_exact_w02: pooled AUC +0.0179 [+0.0087, +0.0291]; hard AUC (2 vs 1) -0.0032 [-0.0152, +0.0062]; AP +0.0091 [-0.0026, +0.0215]
- sens_within_patient_z: pooled AUC +0.0000 [+0.0000, +0.0000]; hard AUC (2 vs 1) +0.0000 [+0.0000, +0.0000]; AP +0.0000 [+0.0000, +0.0000]
- hier_minus_C2: pooled AUC -0.0010 [-0.0167, +0.0093]; hard AUC (2 vs 1) +0.0015 [-0.0050, +0.0081]; AP +0.0104 [-0.0036, +0.0224]
- C3i_hier_minus_exact: pooled AUC -0.0173 [-0.0379, +0.0006]; hard AUC (2 vs 1) +0.0082 [-0.0102, +0.0301]; AP +0.0108 [-0.0132, +0.0344]
- C3ii_hier_minus_exact_w02: pooled AUC +0.0100 [+0.0060, +0.0146]; hard AUC (2 vs 1) +0.0009 [-0.0023, +0.0040]; AP +0.0085 [+0.0048, +0.0125]

## Checks

- Smoke (integrity only, validation subset): {"finite": true, "length_equals_stored": true, "not_constant_within_query": true, "selected_w_in_grid": true, "pass": true}
- device: {"device": "mps", "n": 64, "max_abs_logit_diff": 0.0010603666305541992, "pearson": 0.9999999984508647, "rule": "max |cpu - mps| <= 0.05 and Pearson >= 0.9999", "pass": true}
- Reruns: []
