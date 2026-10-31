# MedCPT query/article encoders, zero-shot — trec2021cv

**POST HOC: reviewer-requested baseline comparison, not preregistered; descriptive, uncorrected**

- Domain: trials; ontology: MeSH (hierarchy-aware overlap φ)
- Fusion: validation-file global z, w ∈ {0,…,0.5} by validation nDCG@10 (ties → smaller w)
- Bootstrap: query-level (patients), B = 2000, the paper's seeds and draw positions
- Score: dot product of [CLS] vectors
- Model `ncbi/MedCPT-Query-Encoder` @ `d83a36cc6b8e3a5c5e9d9d6ba156808c1643dcbc`
- Model `ncbi/MedCPT-Article-Encoder` @ `d05a736da4bb84ee4057b7f7999485be6ed85465`
- Command: `PYTHONHASHSEED=0 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 .venv/bin/python scripts/m3_baselines/trials_run.py --baseline medcpt`
- Seeds: bootstrap rng {"2022": [31415, 2022], "2021": [31415, 2021]}, B = 2000
- Queries: 75

## Metrics (test, mean over queries; Δ = fused − text, 95% CI)

| metric | text only | fused | Δ [95% CI] | p | n | CI excludes 0 | text − MPNet zero-shot [95% CI] | Δ − Δ(MPNet) [95% CI] |
|---|---|---|---|---|---|---|---|---|
| pooled AUC | 0.7111 | 0.7451 | +0.0340 [+0.0235, +0.0458] | 0.0010 | 75 | yes | -0.0613 [-0.0808, -0.0435] | +0.0305 [+0.0202, +0.0421] |
| hard AUC (2 vs 1) | 0.4549 | 0.4784 | +0.0234 [+0.0132, +0.0344] | 0.0010 | 75 | yes | -0.0530 [-0.0776, -0.0282] | +0.0192 [+0.0096, +0.0295] |
| weak-vs-none AUC (1 vs 0) | 0.7997 | 0.8162 | +0.0165 [+0.0058, +0.0278] | 0.0040 | 75 | yes | -0.0401 [-0.0578, -0.0228] | +0.0148 [+0.0044, +0.0257] |
| AP | 0.2873 | 0.3244 | +0.0371 [+0.0233, +0.0538] | 0.0010 | 75 | yes | -0.0950 [-0.1198, -0.0716] | +0.0350 [+0.0220, +0.0509] |
| nDCG@10 | 0.4057 | 0.4432 | +0.0375 [+0.0046, +0.0709] | 0.0260 | 75 | yes | -0.1771 [-0.2258, -0.1318] | +0.0423 [+0.0082, +0.0754] |
| P@10 | 0.2773 | 0.3107 | +0.0333 [-0.0000, +0.0693] | 0.0580 | 75 | no | -0.1640 [-0.2133, -0.1173] | +0.0400 [+0.0040, +0.0773] |
| MRR | 0.4446 | 0.4814 | +0.0368 [-0.0383, +0.1111] | 0.3558 | 75 | no | -0.2355 [-0.3289, -0.1416] | +0.0388 [-0.0449, +0.1238] |
| Recall@10 | 0.0537 | 0.0696 | +0.0159 [+0.0020, +0.0341] | 0.0140 | 75 | yes | -0.0398 [-0.0610, -0.0224] | +0.0159 [+0.0016, +0.0348] |

MPNet zero-shot reference on the same queries and draws: pooled AUC text 0.7723, Δ +0.0035 [+0.0016, +0.0057]; hard AUC (2 vs 1) text 0.5079, Δ +0.0042 [+0.0015, +0.0074]; AP text 0.3823, Δ +0.0021 [-0.0007, +0.0050]; nDCG@10 text 0.5828, Δ -0.0049 [-0.0143, +0.0038]

## Reading rule and strength tier (fixed before running)

- pooled AUC: **survives**
- AP: **survives**
- Strength tier: **not stronger** (trained MPNet head text pooled AUC reference 0.7698)

## Selected fusion weights (validation only)

- 2021/fold_0: {"primary": 0.1, "C1_exact": 0.2, "C2_shuffled": 0.0, "C3ii_hier_w02": 0.2, "C3ii_exact_w02": 0.2, "sens_within_patient_z": 0.0}
- 2021/fold_1: {"primary": 0.5, "C1_exact": 0.5, "C2_shuffled": 0.1, "C3ii_hier_w02": 0.2, "C3ii_exact_w02": 0.2, "sens_within_patient_z": 0.5}
- 2021/fold_2: {"primary": 0.3, "C1_exact": 0.4, "C2_shuffled": 0.3, "C3ii_hier_w02": 0.2, "C3ii_exact_w02": 0.2, "sens_within_patient_z": 0.5}
- 2021/fold_3: {"primary": 0.5, "C1_exact": 0.5, "C2_shuffled": 0.0, "C3ii_hier_w02": 0.2, "C3ii_exact_w02": 0.2, "sens_within_patient_z": 0.5}
- 2021/fold_4: {"primary": 0.4, "C1_exact": 0.4, "C2_shuffled": 0.0, "C3ii_hier_w02": 0.2, "C3ii_exact_w02": 0.2, "sens_within_patient_z": 0.3}

## Controls (Δ, 95% CI)

- C1_exact: pooled AUC +0.0350 [+0.0239, +0.0471]; hard AUC (2 vs 1) +0.0254 [+0.0134, +0.0380]; AP +0.0447 [+0.0283, +0.0633]
- C2_shuffled: pooled AUC -0.0033 [-0.0067, -0.0009]; hard AUC (2 vs 1) +0.0005 [-0.0016, +0.0029]; AP -0.0030 [-0.0078, +0.0011]
- C3ii_hier_w02: pooled AUC +0.0235 [+0.0176, +0.0297]; hard AUC (2 vs 1) +0.0133 [+0.0079, +0.0193]; AP +0.0277 [+0.0184, +0.0379]
- C3ii_exact_w02: pooled AUC +0.0222 [+0.0163, +0.0281]; hard AUC (2 vs 1) +0.0134 [+0.0070, +0.0202]; AP +0.0277 [+0.0182, +0.0385]
- sens_within_patient_z: pooled AUC +0.0340 [+0.0211, +0.0477]; hard AUC (2 vs 1) +0.0266 [+0.0148, +0.0387]; AP +0.0390 [+0.0235, +0.0573]
- hier_minus_C2: pooled AUC +0.0374 [+0.0269, +0.0493]; hard AUC (2 vs 1) +0.0229 [+0.0123, +0.0345]; AP +0.0401 [+0.0254, +0.0585]
- C3i_hier_minus_exact: pooled AUC -0.0009 [-0.0063, +0.0049]; hard AUC (2 vs 1) -0.0020 [-0.0069, +0.0031]; AP -0.0076 [-0.0134, -0.0025]
- C3ii_hier_minus_exact_w02: pooled AUC +0.0013 [-0.0010, +0.0039]; hard AUC (2 vs 1) -0.0000 [-0.0029, +0.0028]; AP -0.0000 [-0.0024, +0.0025]

## 52 closed-unexposed patients (descriptive, n = 52)

- pooled AUC: Δ +0.0399 [+0.0255, +0.0550]; text − MPNet -0.0598 [-0.0843, -0.0381]; Δ − Δ(MPNet) +0.0354 [+0.0220, +0.0504]
- AP: Δ +0.0352 [+0.0215, +0.0500]; text − MPNet -0.0851 [-0.1082, -0.0627]; Δ − Δ(MPNet) +0.0328 [+0.0199, +0.0471]

Pre-test exposure: trials smoke and selection use 2021 topics that are 2021-CV test patients (protocol §0 exposed_topics)

## Checks

- Smoke (integrity only, validation subset): {"finite": true, "length_equals_stored": true, "not_constant_within_query": true, "selected_w_in_grid": true, "pass": true}
- embeddings topics: device check {"device": "mps", "n": 64, "min_cosine": 0.9999998211860657, "pass": true}, encoder {"max_length": 512, "pooling": "[CLS] of last hidden state", "input": "text"}
- embeddings trials: device check {"device": "mps", "n": 64, "min_cosine": 0.9999998807907104, "pass": true}, encoder {"max_length": 512, "pooling": "[CLS] of last hidden state", "input": "[title, rest] pair"}
- Reruns: []
