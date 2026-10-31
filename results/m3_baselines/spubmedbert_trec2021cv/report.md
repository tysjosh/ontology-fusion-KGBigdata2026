# S-PubMedBert-MS-MARCO, zero-shot — trec2021cv

**POST HOC: reviewer-requested baseline comparison, not preregistered; descriptive, uncorrected**

- Domain: trials; ontology: MeSH (hierarchy-aware overlap φ)
- Fusion: validation-file global z, w ∈ {0,…,0.5} by validation nDCG@10 (ties → smaller w)
- Bootstrap: query-level (patients), B = 2000, the paper's seeds and draw positions
- Score: cosine
- Model `pritamdeka/S-PubMedBert-MS-MARCO` @ `96786c7024f95c5aac7f2b9a18086c7b97b23036`
- Command: `PYTHONHASHSEED=0 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 .venv/bin/python scripts/m3_baselines/trials_run.py --baseline spubmedbert`
- Seeds: bootstrap rng {"2022": [31415, 2022], "2021": [31415, 2021]}, B = 2000
- Queries: 75

## Metrics (test, mean over queries; Δ = fused − text, 95% CI)

| metric | text only | fused | Δ [95% CI] | p | n | CI excludes 0 | text − MPNet zero-shot [95% CI] | Δ − Δ(MPNet) [95% CI] |
|---|---|---|---|---|---|---|---|---|
| pooled AUC | 0.7180 | 0.7489 | +0.0309 [+0.0217, +0.0400] | 0.0010 | 75 | yes | -0.0543 [-0.0710, -0.0392] | +0.0274 [+0.0183, +0.0365] |
| hard AUC (2 vs 1) | 0.4650 | 0.4904 | +0.0254 [+0.0164, +0.0353] | 0.0010 | 75 | yes | -0.0429 [-0.0669, -0.0201] | +0.0211 [+0.0128, +0.0306] |
| weak-vs-none AUC (1 vs 0) | 0.8085 | 0.8215 | +0.0130 [+0.0048, +0.0210] | 0.0020 | 75 | yes | -0.0314 [-0.0465, -0.0178] | +0.0113 [+0.0031, +0.0191] |
| AP | 0.3072 | 0.3342 | +0.0270 [+0.0150, +0.0399] | 0.0010 | 75 | yes | -0.0751 [-0.1031, -0.0507] | +0.0248 [+0.0131, +0.0379] |
| nDCG@10 | 0.4907 | 0.5050 | +0.0143 [-0.0209, +0.0526] | 0.3998 | 75 | no | -0.0920 [-0.1458, -0.0449] | +0.0191 [-0.0174, +0.0574] |
| P@10 | 0.3533 | 0.3813 | +0.0280 [-0.0040, +0.0640] | 0.0960 | 75 | no | -0.0880 [-0.1427, -0.0360] | +0.0347 [-0.0027, +0.0734] |
| MRR | 0.5905 | 0.5756 | -0.0149 [-0.0815, +0.0562] | 0.6807 | 75 | no | -0.0897 [-0.2030, +0.0109] | -0.0129 [-0.0926, +0.0681] |
| Recall@10 | 0.0672 | 0.0753 | +0.0081 [-0.0010, +0.0188] | 0.1009 | 75 | no | -0.0262 [-0.0453, -0.0112] | +0.0080 [-0.0017, +0.0190] |

MPNet zero-shot reference on the same queries and draws: pooled AUC text 0.7723, Δ +0.0035 [+0.0016, +0.0057]; hard AUC (2 vs 1) text 0.5079, Δ +0.0042 [+0.0015, +0.0074]; AP text 0.3823, Δ +0.0021 [-0.0007, +0.0050]; nDCG@10 text 0.5828, Δ -0.0049 [-0.0143, +0.0038]

## Reading rule and strength tier (fixed before running)

- pooled AUC: **survives**
- AP: **survives**
- Strength tier: **not stronger** (trained MPNet head text pooled AUC reference 0.7698)

## Selected fusion weights (validation only)

- 2021/fold_0: {"primary": 0.5, "C1_exact": 0.5, "C2_shuffled": 0.0, "C3ii_hier_w02": 0.2, "C3ii_exact_w02": 0.2, "sens_within_patient_z": 0.5}
- 2021/fold_1: {"primary": 0.4, "C1_exact": 0.5, "C2_shuffled": 0.1, "C3ii_hier_w02": 0.2, "C3ii_exact_w02": 0.2, "sens_within_patient_z": 0.4}
- 2021/fold_2: {"primary": 0.2, "C1_exact": 0.1, "C2_shuffled": 0.0, "C3ii_hier_w02": 0.2, "C3ii_exact_w02": 0.2, "sens_within_patient_z": 0.1}
- 2021/fold_3: {"primary": 0.2, "C1_exact": 0.5, "C2_shuffled": 0.1, "C3ii_hier_w02": 0.2, "C3ii_exact_w02": 0.2, "sens_within_patient_z": 0.5}
- 2021/fold_4: {"primary": 0.3, "C1_exact": 0.2, "C2_shuffled": 0.0, "C3ii_hier_w02": 0.2, "C3ii_exact_w02": 0.2, "sens_within_patient_z": 0.2}

## Controls (Δ, 95% CI)

- C1_exact: pooled AUC +0.0275 [+0.0176, +0.0378]; hard AUC (2 vs 1) +0.0231 [+0.0127, +0.0341]; AP +0.0215 [+0.0097, +0.0335]
- C2_shuffled: pooled AUC -0.0001 [-0.0014, +0.0013]; hard AUC (2 vs 1) +0.0001 [-0.0012, +0.0014]; AP -0.0024 [-0.0044, -0.0006]
- C3ii_hier_w02: pooled AUC +0.0229 [+0.0178, +0.0279]; hard AUC (2 vs 1) +0.0134 [+0.0084, +0.0186]; AP +0.0229 [+0.0148, +0.0327]
- C3ii_exact_w02: pooled AUC +0.0223 [+0.0169, +0.0278]; hard AUC (2 vs 1) +0.0131 [+0.0071, +0.0193]; AP +0.0232 [+0.0153, +0.0326]
- sens_within_patient_z: pooled AUC +0.0264 [+0.0171, +0.0356]; hard AUC (2 vs 1) +0.0257 [+0.0164, +0.0362]; AP +0.0192 [+0.0055, +0.0337]
- hier_minus_C2: pooled AUC +0.0310 [+0.0218, +0.0403]; hard AUC (2 vs 1) +0.0253 [+0.0162, +0.0351]; AP +0.0294 [+0.0171, +0.0426]
- C3i_hier_minus_exact: pooled AUC +0.0034 [-0.0015, +0.0080]; hard AUC (2 vs 1) +0.0023 [-0.0045, +0.0094]; AP +0.0055 [-0.0007, +0.0121]
- C3ii_hier_minus_exact_w02: pooled AUC +0.0006 [-0.0012, +0.0024]; hard AUC (2 vs 1) +0.0003 [-0.0023, +0.0030]; AP -0.0003 [-0.0028, +0.0021]

## 52 closed-unexposed patients (descriptive, n = 52)

- pooled AUC: Δ +0.0315 [+0.0207, +0.0421]; text − MPNet -0.0571 [-0.0785, -0.0353]; Δ − Δ(MPNet) +0.0270 [+0.0172, +0.0375]
- AP: Δ +0.0226 [+0.0102, +0.0366]; text − MPNet -0.0783 [-0.1157, -0.0471]; Δ − Δ(MPNet) +0.0201 [+0.0081, +0.0339]

Pre-test exposure: trials smoke and selection use 2021 topics that are 2021-CV test patients (protocol §0 exposed_topics)

## Checks

- Smoke (integrity only, validation subset): {"finite": true, "length_equals_stored": true, "not_constant_within_query": true, "selected_w_in_grid": true, "pass": true}
- embeddings topics: device check {"device": "mps", "n": 64, "min_cosine": 0.9999998211860657, "pass": true}, encoder {"max_seq_length": 350, "pooling": "sentence-transformers modules (mean)", "normalised": false}
- embeddings trials: device check {"device": "mps", "n": 64, "min_cosine": 0.9999998807907104, "pass": true}, encoder {"max_seq_length": 350, "pooling": "sentence-transformers modules (mean)", "normalised": false}
- Reruns: []
