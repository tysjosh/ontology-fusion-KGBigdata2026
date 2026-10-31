# S-PubMedBert-MS-MARCO, zero-shot — goppi_published

**POST HOC: reviewer-requested baseline comparison, not preregistered; descriptive, uncorrected**

- Domain: proteins (GO/PPI); ontology: GO biological process (exact pruned term Jaccard φ = X)
- Fusion: AZ-X: per-anchor z, w ∈ {0,…,1} by validation global pooled AUC (ties → smaller w)
- Bootstrap: query-level (anchors), B = 2000, the paper's seeds and draw positions
- Score: cosine
- Model `pritamdeka/S-PubMedBert-MS-MARCO` @ `96786c7024f95c5aac7f2b9a18086c7b97b23036`
- Command: `PYTHONHASHSEED=0 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 .venv/bin/python scripts/m3_baselines/goppi_run.py --baseline spubmedbert`
- Seeds: bootstrap rng {"A": [31415, 1], "Bclean": [31415, 2], "huri": [31415, 3]}, B = 2000
- Queries: 1396

## Metrics (test, mean over queries; Δ = fused − text, 95% CI)

| metric | text only | fused | Δ [95% CI] | p | n | CI excludes 0 | text − MPNet zero-shot [95% CI] | Δ − Δ(MPNet) [95% CI] |
|---|---|---|---|---|---|---|---|---|
| pooled AUC | 0.8265 | 0.8612 | +0.0347 [+0.0258, +0.0438] | 0.0010 | 735 | yes | -0.0032 [-0.0151, +0.0089] | +0.0052 [-0.0010, +0.0116] |
| hard AUC (2 vs 1) | 0.7597 | 0.8041 | +0.0444 [+0.0325, +0.0566] | 0.0010 | 729 | yes | -0.0156 [-0.0315, +0.0001] | +0.0092 [-0.0002, +0.0188] |
| easy AUC (2 vs 0) | 0.8841 | 0.9098 | +0.0256 [+0.0185, +0.0332] | 0.0010 | 735 | yes | +0.0070 [-0.0060, +0.0201] | +0.0027 [-0.0034, +0.0085] |
| weak-vs-none AUC (1 vs 0) | 0.7148 | 0.7189 | +0.0041 [+0.0022, +0.0059] | 0.0010 | 1381 | yes | +0.0140 [+0.0057, +0.0223] | -0.0009 [-0.0027, +0.0007] |
| AP | 0.6349 | 0.6876 | +0.0527 [+0.0358, +0.0703] | 0.0010 | 735 | yes | -0.0107 [-0.0276, +0.0066] | +0.0051 [-0.0081, +0.0194] |
| MRR | 0.6871 | 0.7342 | +0.0470 [+0.0289, +0.0655] | 0.0010 | 735 | yes | -0.0048 [-0.0231, +0.0132] | +0.0045 [-0.0103, +0.0199] |
| nDCG@10 | 0.7735 | 0.7880 | +0.0145 [+0.0107, +0.0182] | 0.0010 | 1387 | yes | +0.0052 [-0.0018, +0.0121] | -0.0003 [-0.0033, +0.0028] |
| P@10 | 0.0757 | 0.0775 | +0.0018 [+0.0010, +0.0027] | 0.0010 | 1396 | yes | +0.0010 [-0.0005, +0.0024] | -0.0002 [-0.0010, +0.0005] |

MPNet zero-shot reference on the same queries and draws: pooled AUC text 0.8297, Δ +0.0295 [+0.0214, +0.0376]; hard AUC (2 vs 1) text 0.7753, Δ +0.0352 [+0.0242, +0.0464]; AP text 0.6456, Δ +0.0476 [+0.0319, +0.0640]; nDCG@10 text 0.7683, Δ +0.0148 [+0.0111, +0.0185]

## Reading rule and strength tier (fixed before running)

- pooled AUC: **survives**
- AP: **survives**
- hard AUC (2 vs 1): **survives**
- Strength tier: **not stronger** (trained MPNet head text pooled AUC reference 0.8410)

## Selected fusion weights (validation only)

- A/all: {"AZ-X": 0.4, "AZ-S": 0.0, "GZ-P": 0.3}

## Controls (Δ, 95% CI)

- AZ-S: pooled AUC +0.0000 [+0.0000, +0.0000]; hard AUC (2 vs 1) +0.0000 [+0.0000, +0.0000]; AP +0.0000 [+0.0000, +0.0000]
- AZX-GZP: pooled AUC +0.0007 [-0.0057, +0.0074]; hard AUC (2 vs 1) +0.0079 [-0.0024, +0.0183]; AP +0.0107 [-0.0035, +0.0249]
- GZ-P: pooled AUC +0.0340 [+0.0261, +0.0421]; hard AUC (2 vs 1) +0.0365 [+0.0263, +0.0473]; AP +0.0420 [+0.0288, +0.0559]
- X-S: pooled AUC +0.0347 [+0.0258, +0.0438]; hard AUC (2 vs 1) +0.0444 [+0.0325, +0.0566]; AP +0.0527 [+0.0358, +0.0703]

## Checks

- Smoke (integrity only, validation subset): {"finite": true, "length_equals_stored": true, "not_constant_within_query": true, "selected_w_in_grid": true, "pass": true}
- embeddings proteins: device check {"device": "mps", "n": 64, "min_cosine": 0.9999998807907104, "pass": true}, encoder {"max_seq_length": 350, "pooling": "sentence-transformers modules (mean)", "normalised": false}
- Reruns: []
