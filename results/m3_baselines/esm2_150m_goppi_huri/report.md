# ESM-2 150M sequence embedding, zero-shot — goppi_huri

**POST HOC: reviewer-requested baseline comparison, not preregistered; descriptive, uncorrected**

- Domain: proteins (GO/PPI); ontology: GO biological process (exact pruned term Jaccard φ = X)
- Fusion: AZ-X: per-anchor z, w ∈ {0,…,1} by validation global pooled AUC (ties → smaller w); HuRI uses the cohort-A validation weight
- Bootstrap: query-level (anchors), B = 2000, the paper's seeds and draw positions
- Score: cosine
- Model `facebook/esm2_t30_150M_UR50D` @ `a695f6045e2e32885fa60af20c13cb35398ce30c`
- Command: `PYTHONHASHSEED=0 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 .venv/bin/python scripts/m3_baselines/goppi_run.py --baseline esm2_150m`
- Seeds: bootstrap rng {"A": [31415, 1], "Bclean": [31415, 2], "huri": [31415, 3]}, B = 2000
- Queries: 768

## Metrics (test, mean over queries; Δ = fused − text, 95% CI)

| metric | text only | fused | Δ [95% CI] | p | n | CI excludes 0 | text − MPNet zero-shot [95% CI] | Δ − Δ(MPNet) [95% CI] |
|---|---|---|---|---|---|---|---|---|
| pooled AUC | 0.5605 | 0.5660 | +0.0055 [-0.0007, +0.0129] | 0.0920 | 768 | no | -0.0198 [-0.0420, +0.0039] | +0.0061 [+0.0009, +0.0120] |
| hard AUC (2 vs 1) | 0.4623 | 0.4491 | -0.0132 [-0.0285, +0.0032] | 0.1119 | 395 | no | +0.0320 [-0.0107, +0.0714] | -0.0043 [-0.0184, +0.0120] |
| easy AUC (2 vs 0) | 0.5699 | 0.5780 | +0.0081 [+0.0018, +0.0154] | 0.0130 | 768 | yes | -0.0264 [-0.0483, -0.0024] | +0.0075 [+0.0025, +0.0133] |
| weak-vs-none AUC (1 vs 0) | 0.6144 | 0.6380 | +0.0236 [+0.0147, +0.0329] | 0.0010 | 395 | yes | -0.0762 [-0.1017, -0.0492] | +0.0203 [+0.0121, +0.0283] |
| AP | 0.3264 | 0.3287 | +0.0023 [-0.0074, +0.0133] | 0.6407 | 768 | no | -0.0118 [-0.0322, +0.0095] | +0.0032 [-0.0055, +0.0123] |
| MRR | 0.4124 | 0.4089 | -0.0034 [-0.0193, +0.0128] | 0.6667 | 768 | no | +0.0023 [-0.0254, +0.0304] | -0.0023 [-0.0157, +0.0121] |
| nDCG@10 | 0.4215 | 0.4312 | +0.0097 [+0.0013, +0.0188] | 0.0280 | 768 | yes | -0.0263 [-0.0460, -0.0049] | +0.0108 [+0.0040, +0.0181] |
| P@10 | 0.1551 | 0.1572 | +0.0021 [-0.0003, +0.0047] | 0.0930 | 768 | no | -0.0048 [-0.0124, +0.0034] | +0.0033 [+0.0007, +0.0060] |

MPNet zero-shot reference on the same queries and draws: pooled AUC text 0.5803, Δ -0.0006 [-0.0040, +0.0033]; hard AUC (2 vs 1) text 0.4303, Δ -0.0089 [-0.0202, +0.0021]; AP text 0.3382, Δ -0.0009 [-0.0085, +0.0063]; nDCG@10 text 0.4478, Δ -0.0011 [-0.0063, +0.0041]

## Reading rule and strength tier (fixed before running)

- pooled AUC: **inconclusive**
- AP: **inconclusive**
- hard AUC (2 vs 1): **inconclusive**
- Strength tier: **not stronger** (trained MPNet head text pooled AUC reference 0.5750)

## Selected fusion weights (validation only)

- huri/all (weights from A validation): {"AZ-X": 0.9, "AZ-S": 0.0, "GZ-P": 0.7}

## Controls (Δ, 95% CI)

- AZ-S: pooled AUC +0.0000 [+0.0000, +0.0000]; hard AUC (2 vs 1) +0.0000 [+0.0000, +0.0000]; AP +0.0000 [+0.0000, +0.0000]
- AZX-GZP: pooled AUC -0.0088 [-0.0188, +0.0007]; hard AUC (2 vs 1) +0.0223 [+0.0004, +0.0446]; AP +0.0032 [-0.0076, +0.0145]
- GZ-P: pooled AUC +0.0143 [+0.0038, +0.0262]; hard AUC (2 vs 1) -0.0356 [-0.0595, -0.0100]; AP -0.0008 [-0.0138, +0.0129]
- X-S: pooled AUC +0.0055 [-0.0007, +0.0129]; hard AUC (2 vs 1) -0.0132 [-0.0285, +0.0032]; AP +0.0023 [-0.0074, +0.0133]

## Checks

- Smoke (integrity only, validation subset): {"finite": true, "length_equals_stored": true, "not_constant_within_query": true, "selected_w_in_grid": true, "pass": true}
- esm_timing: {"model": "facebook/esm2_t30_150M_UR50D", "revision": "a695f6045e2e32885fa60af20c13cb35398ce30c", "proteins": 15155, "sequences_found": 15155, "n_truncated_1022": 1945, "sample_seconds": 59.3, "projected_hours": 1.25, "limit_hours": 2.0, "pass": true, "device": "mps"}
- embeddings proteins: device check {"device": "mps", "n": 64, "min_cosine": 0.9999998807907104, "pass": true}, encoder {"max_residues": 1022, "pooling": "mean of last hidden layer over residues (BOS/EOS/pad excluded)", "token_budget": 8192}
- Reruns: []
