# MedCPT article encoder, zero-shot — goppi_huri

**POST HOC: reviewer-requested baseline comparison, not preregistered; descriptive, uncorrected**

- Domain: proteins (GO/PPI); ontology: GO biological process (exact pruned term Jaccard φ = X)
- Fusion: AZ-X: per-anchor z, w ∈ {0,…,1} by validation global pooled AUC (ties → smaller w); HuRI uses the cohort-A validation weight
- Bootstrap: query-level (anchors), B = 2000, the paper's seeds and draw positions
- Score: dot product of [CLS] vectors
- Model `ncbi/MedCPT-Article-Encoder` @ `d05a736da4bb84ee4057b7f7999485be6ed85465`
- Command: `PYTHONHASHSEED=0 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 .venv/bin/python scripts/m3_baselines/goppi_run.py --baseline medcpt`
- Seeds: bootstrap rng {"A": [31415, 1], "Bclean": [31415, 2], "huri": [31415, 3]}, B = 2000
- Queries: 768

## Metrics (test, mean over queries; Δ = fused − text, 95% CI)

| metric | text only | fused | Δ [95% CI] | p | n | CI excludes 0 | text − MPNet zero-shot [95% CI] | Δ − Δ(MPNet) [95% CI] |
|---|---|---|---|---|---|---|---|---|
| pooled AUC | 0.5891 | 0.5865 | -0.0026 [-0.0062, +0.0014] | 0.1869 | 768 | no | +0.0088 [-0.0053, +0.0234] | -0.0021 [-0.0046, +0.0006] |
| hard AUC (2 vs 1) | 0.4438 | 0.4378 | -0.0060 [-0.0166, +0.0050] | 0.2809 | 395 | no | +0.0136 [-0.0157, +0.0420] | +0.0029 [-0.0073, +0.0143] |
| easy AUC (2 vs 0) | 0.6051 | 0.6028 | -0.0023 [-0.0057, +0.0015] | 0.2329 | 768 | no | +0.0088 [-0.0054, +0.0233] | -0.0028 [-0.0053, -0.0003] |
| weak-vs-none AUC (1 vs 0) | 0.6883 | 0.6915 | +0.0031 [-0.0018, +0.0085] | 0.2239 | 395 | no | -0.0022 [-0.0188, +0.0155] | -0.0002 [-0.0044, +0.0042] |
| AP | 0.3494 | 0.3445 | -0.0049 [-0.0119, +0.0025] | 0.1799 | 768 | no | +0.0112 [-0.0031, +0.0258] | -0.0040 [-0.0104, +0.0024] |
| MRR | 0.4276 | 0.4196 | -0.0080 [-0.0211, +0.0057] | 0.2379 | 768 | no | +0.0175 [-0.0044, +0.0384] | -0.0068 [-0.0179, +0.0035] |
| nDCG@10 | 0.4582 | 0.4558 | -0.0024 [-0.0083, +0.0037] | 0.4288 | 768 | no | +0.0104 [-0.0035, +0.0242] | -0.0013 [-0.0056, +0.0032] |
| P@10 | 0.1620 | 0.1622 | +0.0003 [-0.0017, +0.0022] | 0.8286 | 768 | no | +0.0021 [-0.0036, +0.0082] | +0.0014 [-0.0004, +0.0033] |

MPNet zero-shot reference on the same queries and draws: pooled AUC text 0.5803, Δ -0.0006 [-0.0040, +0.0033]; hard AUC (2 vs 1) text 0.4303, Δ -0.0089 [-0.0202, +0.0021]; AP text 0.3382, Δ -0.0009 [-0.0085, +0.0063]; nDCG@10 text 0.4478, Δ -0.0011 [-0.0063, +0.0041]

## Reading rule and strength tier (fixed before running)

- pooled AUC: **vanishes**
- AP: **inconclusive**
- hard AUC (2 vs 1): **inconclusive**
- Strength tier: **not stronger** (trained MPNet head text pooled AUC reference 0.5750)

## Selected fusion weights (validation only)

- huri/all (weights from A validation): {"AZ-X": 0.5, "AZ-S": 0.0, "GZ-P": 0.3}

## Controls (Δ, 95% CI)

- AZ-S: pooled AUC +0.0000 [+0.0000, +0.0000]; hard AUC (2 vs 1) +0.0000 [+0.0000, +0.0000]; AP +0.0000 [+0.0000, +0.0000]
- AZX-GZP: pooled AUC -0.0065 [-0.0109, -0.0016]; hard AUC (2 vs 1) -0.0048 [-0.0163, +0.0070]; AP -0.0097 [-0.0171, -0.0023]
- GZ-P: pooled AUC +0.0039 [+0.0004, +0.0076]; hard AUC (2 vs 1) -0.0012 [-0.0109, +0.0097]; AP +0.0049 [-0.0012, +0.0108]
- X-S: pooled AUC -0.0026 [-0.0062, +0.0014]; hard AUC (2 vs 1) -0.0060 [-0.0166, +0.0050]; AP -0.0049 [-0.0119, +0.0025]

## Checks

- Smoke (integrity only, validation subset): {"finite": true, "length_equals_stored": true, "not_constant_within_query": true, "selected_w_in_grid": true, "pass": true}
- embeddings proteins: device check {"device": "mps", "n": 64, "min_cosine": 0.9999998211860657, "pass": true}, encoder {"max_length": 512, "pooling": "[CLS] of last hidden state", "input": "[title, rest] pair"}
- Reruns: []
