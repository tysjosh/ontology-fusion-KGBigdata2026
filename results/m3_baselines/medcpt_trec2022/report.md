# MedCPT query/article encoders, zero-shot — trec2022

**POST HOC: reviewer-requested baseline comparison, not preregistered; descriptive, uncorrected**

- Domain: trials; ontology: MeSH (hierarchy-aware overlap φ)
- Fusion: validation-file global z, w ∈ {0,…,0.5} by validation nDCG@10 (ties → smaller w)
- Bootstrap: query-level (patients), B = 2000, the paper's seeds and draw positions
- Score: dot product of [CLS] vectors
- Model `ncbi/MedCPT-Query-Encoder` @ `d83a36cc6b8e3a5c5e9d9d6ba156808c1643dcbc`
- Model `ncbi/MedCPT-Article-Encoder` @ `d05a736da4bb84ee4057b7f7999485be6ed85465`
- Command: `PYTHONHASHSEED=0 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 .venv/bin/python scripts/m3_baselines/trials_run.py --baseline medcpt`
- Seeds: bootstrap rng {"2022": [31415, 2022], "2021": [31415, 2021]}, B = 2000
- Queries: 50

## Metrics (test, mean over queries; Δ = fused − text, 95% CI)

| metric | text only | fused | Δ [95% CI] | p | n | CI excludes 0 | text − MPNet zero-shot [95% CI] | Δ − Δ(MPNet) [95% CI] |
|---|---|---|---|---|---|---|---|---|
| pooled AUC | 0.7371 | 0.7779 | +0.0409 [+0.0269, +0.0562] | 0.0010 | 50 | yes | -0.0581 [-0.0870, -0.0310] | +0.0290 [+0.0190, +0.0405] |
| hard AUC (2 vs 1) | 0.4965 | 0.5109 | +0.0145 [-0.0089, +0.0367] | 0.2179 | 50 | no | -0.0563 [-0.0851, -0.0264] | +0.0122 [-0.0067, +0.0286] |
| weak-vs-none AUC (1 vs 0) | 0.7790 | 0.8048 | +0.0258 [+0.0089, +0.0446] | 0.0050 | 50 | yes | -0.0204 [-0.0488, +0.0054] | +0.0185 [+0.0076, +0.0319] |
| AP | 0.2770 | 0.3115 | +0.0345 [+0.0137, +0.0576] | 0.0010 | 50 | yes | -0.0884 [-0.1333, -0.0463] | +0.0233 [+0.0066, +0.0407] |
| nDCG@10 | 0.4120 | 0.4260 | +0.0141 [-0.0339, +0.0660] | 0.5647 | 50 | no | -0.1387 [-0.2183, -0.0527] | +0.0217 [-0.0254, +0.0707] |
| P@10 | 0.3440 | 0.3560 | +0.0120 [-0.0300, +0.0560] | 0.5697 | 50 | no | -0.1220 [-0.2020, -0.0380] | +0.0360 [-0.0040, +0.0820] |
| MRR | 0.5161 | 0.5492 | +0.0331 [-0.0710, +0.1404] | 0.5577 | 50 | no | -0.1627 [-0.2914, -0.0218] | -0.0042 [-0.1288, +0.1210] |
| Recall@10 | 0.0583 | 0.0715 | +0.0132 [+0.0016, +0.0267] | 0.0300 | 50 | yes | -0.0420 [-0.0687, -0.0170] | +0.0159 [+0.0018, +0.0310] |

MPNet zero-shot reference on the same queries and draws: pooled AUC text 0.7952, Δ +0.0119 [+0.0057, +0.0188]; hard AUC (2 vs 1) text 0.5528, Δ +0.0023 [-0.0111, +0.0140]; AP text 0.3655, Δ +0.0111 [+0.0020, +0.0202]; nDCG@10 text 0.5507, Δ -0.0076 [-0.0338, +0.0178]

## Reading rule and strength tier (fixed before running)

- pooled AUC: **survives**
- AP: **survives**
- Strength tier: **not stronger** (trained MPNet head text pooled AUC reference 0.7814)

## Selected fusion weights (validation only)

- 2022/all: {"primary": 0.4, "C1_exact": 0.4, "C2_shuffled": 0.4, "C3ii_hier_w02": 0.2, "C3ii_exact_w02": 0.2, "sens_within_patient_z": 0.3}

## Controls (Δ, 95% CI)

- C1_exact: pooled AUC +0.0291 [+0.0169, +0.0433]; hard AUC (2 vs 1) +0.0096 [-0.0130, +0.0299]; AP +0.0251 [+0.0043, +0.0472]
- C2_shuffled: pooled AUC -0.0120 [-0.0219, -0.0029]; hard AUC (2 vs 1) +0.0027 [-0.0076, +0.0130]; AP -0.0378 [-0.0616, -0.0191]
- C3ii_hier_w02: pooled AUC +0.0234 [+0.0166, +0.0312]; hard AUC (2 vs 1) +0.0051 [-0.0058, +0.0158]; AP +0.0256 [+0.0150, +0.0374]
- C3ii_exact_w02: pooled AUC +0.0175 [+0.0111, +0.0249]; hard AUC (2 vs 1) +0.0041 [-0.0069, +0.0144]; AP +0.0212 [+0.0105, +0.0334]
- sens_within_patient_z: pooled AUC +0.0362 [+0.0237, +0.0497]; hard AUC (2 vs 1) +0.0096 [-0.0130, +0.0301]; AP +0.0305 [+0.0065, +0.0568]
- hier_minus_C2: pooled AUC +0.0528 [+0.0398, +0.0679]; hard AUC (2 vs 1) +0.0118 [-0.0092, +0.0320]; AP +0.0723 [+0.0474, +0.0998]
- C3i_hier_minus_exact: pooled AUC +0.0118 [+0.0052, +0.0203]; hard AUC (2 vs 1) +0.0048 [-0.0037, +0.0147]; AP +0.0094 [+0.0006, +0.0193]
- C3ii_hier_minus_exact_w02: pooled AUC +0.0059 [+0.0029, +0.0099]; hard AUC (2 vs 1) +0.0010 [-0.0039, +0.0065]; AP +0.0044 [+0.0002, +0.0089]

## Checks

- Smoke (integrity only, validation subset): {"finite": true, "length_equals_stored": true, "not_constant_within_query": true, "selected_w_in_grid": true, "pass": true}
- embeddings topics: device check {"device": "mps", "n": 64, "min_cosine": 0.9999998211860657, "pass": true}, encoder {"max_length": 512, "pooling": "[CLS] of last hidden state", "input": "text"}
- embeddings trials: device check {"device": "mps", "n": 64, "min_cosine": 0.9999998807907104, "pass": true}, encoder {"max_length": 512, "pooling": "[CLS] of last hidden state", "input": "[title, rest] pair"}
- Reruns: []
