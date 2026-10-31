# S-PubMedBert-MS-MARCO, zero-shot — goppi_huri

**POST HOC: reviewer-requested baseline comparison, not preregistered; descriptive, uncorrected**

- Domain: proteins (GO/PPI); ontology: GO biological process (exact pruned term Jaccard φ = X)
- Fusion: AZ-X: per-anchor z, w ∈ {0,…,1} by validation global pooled AUC (ties → smaller w); HuRI uses the cohort-A validation weight
- Bootstrap: query-level (anchors), B = 2000, the paper's seeds and draw positions
- Score: cosine
- Model `pritamdeka/S-PubMedBert-MS-MARCO` @ `96786c7024f95c5aac7f2b9a18086c7b97b23036`
- Command: `PYTHONHASHSEED=0 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 .venv/bin/python scripts/m3_baselines/goppi_run.py --baseline spubmedbert`
- Seeds: bootstrap rng {"A": [31415, 1], "Bclean": [31415, 2], "huri": [31415, 3]}, B = 2000
- Queries: 768

## Metrics (test, mean over queries; Δ = fused − text, 95% CI)

| metric | text only | fused | Δ [95% CI] | p | n | CI excludes 0 | text − MPNet zero-shot [95% CI] | Δ − Δ(MPNet) [95% CI] |
|---|---|---|---|---|---|---|---|---|
| pooled AUC | 0.5838 | 0.5836 | -0.0003 [-0.0035, +0.0034] | 0.8796 | 768 | no | +0.0035 [-0.0124, +0.0187] | +0.0003 [-0.0020, +0.0028] |
| hard AUC (2 vs 1) | 0.4296 | 0.4232 | -0.0064 [-0.0171, +0.0047] | 0.2509 | 395 | no | -0.0006 [-0.0301, +0.0283] | +0.0025 [-0.0068, +0.0125] |
| easy AUC (2 vs 0) | 0.5995 | 0.6001 | +0.0006 [-0.0026, +0.0043] | 0.7646 | 768 | no | +0.0032 [-0.0132, +0.0189] | +0.0000 [-0.0022, +0.0025] |
| weak-vs-none AUC (1 vs 0) | 0.6924 | 0.6982 | +0.0059 [+0.0009, +0.0110] | 0.0160 | 395 | yes | +0.0018 [-0.0170, +0.0211] | +0.0026 [-0.0013, +0.0069] |
| AP | 0.3430 | 0.3397 | -0.0033 [-0.0108, +0.0042] | 0.3488 | 768 | no | +0.0049 [-0.0084, +0.0187] | -0.0024 [-0.0084, +0.0036] |
| MRR | 0.4262 | 0.4162 | -0.0100 [-0.0229, +0.0029] | 0.1279 | 768 | no | +0.0162 [-0.0048, +0.0368] | -0.0089 [-0.0198, +0.0015] |
| nDCG@10 | 0.4566 | 0.4551 | -0.0016 [-0.0071, +0.0041] | 0.5717 | 768 | no | +0.0088 [-0.0047, +0.0221] | -0.0005 [-0.0046, +0.0038] |
| P@10 | 0.1596 | 0.1599 | +0.0003 [-0.0016, +0.0021] | 0.8206 | 768 | no | -0.0003 [-0.0064, +0.0060] | +0.0014 [-0.0004, +0.0033] |

MPNet zero-shot reference on the same queries and draws: pooled AUC text 0.5803, Δ -0.0006 [-0.0040, +0.0033]; hard AUC (2 vs 1) text 0.4303, Δ -0.0089 [-0.0202, +0.0021]; AP text 0.3382, Δ -0.0009 [-0.0085, +0.0063]; nDCG@10 text 0.4478, Δ -0.0011 [-0.0063, +0.0041]

## Reading rule and strength tier (fixed before running)

- pooled AUC: **vanishes**
- AP: **vanishes**
- hard AUC (2 vs 1): **inconclusive**
- Strength tier: **not stronger** (trained MPNet head text pooled AUC reference 0.5750)

## Selected fusion weights (validation only)

- huri/all (weights from A validation): {"AZ-X": 0.4, "AZ-S": 0.0, "GZ-P": 0.3}

## Controls (Δ, 95% CI)

- AZ-S: pooled AUC +0.0000 [+0.0000, +0.0000]; hard AUC (2 vs 1) +0.0000 [+0.0000, +0.0000]; AP +0.0000 [+0.0000, +0.0000]
- AZX-GZP: pooled AUC -0.0020 [-0.0062, +0.0021]; hard AUC (2 vs 1) +0.0010 [-0.0098, +0.0113]; AP -0.0065 [-0.0136, +0.0002]
- GZ-P: pooled AUC +0.0018 [-0.0018, +0.0056]; hard AUC (2 vs 1) -0.0074 [-0.0174, +0.0025]; AP +0.0032 [-0.0033, +0.0099]
- X-S: pooled AUC -0.0003 [-0.0035, +0.0034]; hard AUC (2 vs 1) -0.0064 [-0.0171, +0.0047]; AP -0.0033 [-0.0108, +0.0042]

## Checks

- Smoke (integrity only, validation subset): {"finite": true, "length_equals_stored": true, "not_constant_within_query": true, "selected_w_in_grid": true, "pass": true}
- embeddings proteins: device check {"device": "mps", "n": 64, "min_cosine": 0.9999998807907104, "pass": true}, encoder {"max_seq_length": 350, "pooling": "sentence-transformers modules (mean)", "normalised": false}
- Reruns: []
