# ESM-2 150M sequence embedding, zero-shot — goppi_disjoint

**POST HOC: reviewer-requested baseline comparison, not preregistered; descriptive, uncorrected**

- Domain: proteins (GO/PPI); ontology: GO biological process (exact pruned term Jaccard φ = X)
- Fusion: AZ-X: per-anchor z, w ∈ {0,…,1} by validation global pooled AUC (ties → smaller w)
- Bootstrap: query-level (anchors), B = 2000, the paper's seeds and draw positions
- Score: cosine
- Model `facebook/esm2_t30_150M_UR50D` @ `a695f6045e2e32885fa60af20c13cb35398ce30c`
- Command: `PYTHONHASHSEED=0 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 .venv/bin/python scripts/m3_baselines/goppi_run.py --baseline esm2_150m`
- Seeds: bootstrap rng {"A": [31415, 1], "Bclean": [31415, 2], "huri": [31415, 3]}, B = 2000
- Queries: 4942

## Metrics (test, mean over queries; Δ = fused − text, 95% CI)

| metric | text only | fused | Δ [95% CI] | p | n | CI excludes 0 | text − MPNet zero-shot [95% CI] | Δ − Δ(MPNet) [95% CI] |
|---|---|---|---|---|---|---|---|---|
| pooled AUC | 0.6281 | 0.7761 | +0.1480 [+0.1380, +0.1583] | 0.0010 | 2691 | yes | -0.2209 [-0.2330, -0.2084] | +0.1259 [+0.1164, +0.1359] |
| hard AUC (2 vs 1) | 0.5852 | 0.7411 | +0.1559 [+0.1448, +0.1677] | 0.0010 | 2669 | yes | -0.2148 [-0.2288, -0.2009] | +0.1310 [+0.1204, +0.1419] |
| easy AUC (2 vs 0) | 0.6666 | 0.8081 | +0.1415 [+0.1312, +0.1519] | 0.0010 | 2691 | yes | -0.2290 [-0.2420, -0.2161] | +0.1232 [+0.1131, +0.1333] |
| weak-vs-none AUC (1 vs 0) | 0.6024 | 0.6197 | +0.0174 [+0.0137, +0.0207] | 0.0010 | 4887 | yes | -0.1060 [-0.1122, -0.0997] | +0.0091 [+0.0059, +0.0124] |
| AP | 0.3933 | 0.6154 | +0.2221 [+0.2082, +0.2365] | 0.0010 | 2691 | yes | -0.2791 [-0.2937, -0.2642] | +0.1867 [+0.1738, +0.1999] |
| MRR | 0.4455 | 0.6680 | +0.2225 [+0.2068, +0.2384] | 0.0010 | 2691 | yes | -0.2690 [-0.2851, -0.2522] | +0.1885 [+0.1735, +0.2033] |
| nDCG@10 | 0.6434 | 0.7136 | +0.0702 [+0.0657, +0.0748] | 0.0010 | 4909 | yes | -0.1343 [-0.1402, -0.1282] | +0.0565 [+0.0521, +0.0608] |
| P@10 | 0.0638 | 0.0747 | +0.0109 [+0.0098, +0.0120] | 0.0010 | 4942 | yes | -0.0178 [-0.0193, -0.0163] | +0.0091 [+0.0080, +0.0103] |

MPNet zero-shot reference on the same queries and draws: pooled AUC text 0.8490, Δ +0.0221 [+0.0183, +0.0259]; hard AUC (2 vs 1) text 0.8000, Δ +0.0249 [+0.0197, +0.0302]; AP text 0.6724, Δ +0.0354 [+0.0269, +0.0442]; nDCG@10 text 0.7777, Δ +0.0137 [+0.0117, +0.0159]

## Reading rule and strength tier (fixed before running)

- pooled AUC: **survives**
- AP: **survives**
- hard AUC (2 vs 1): **survives**
- Strength tier: **not stronger** (trained MPNet head text pooled AUC reference 0.8620)

## Selected fusion weights (validation only)

- B/fold_0: {"AZ-X": 0.8, "AZ-S": 0.0, "GZ-P": 0.8}
- B/fold_1: {"AZ-X": 0.8, "AZ-S": 0.2, "GZ-P": 0.8}
- B/fold_2: {"AZ-X": 0.8, "AZ-S": 0.1, "GZ-P": 0.8}
- B/fold_3: {"AZ-X": 1.0, "AZ-S": 0.2, "GZ-P": 0.9}
- B/fold_4: {"AZ-X": 0.9, "AZ-S": 0.3, "GZ-P": 0.8}

## Controls (Δ, 95% CI)

- AZ-S: pooled AUC +0.0007 [-0.0010, +0.0024]; hard AUC (2 vs 1) -0.0005 [-0.0027, +0.0018]; AP -0.0037 [-0.0072, -0.0001]
- AZX-GZP: pooled AUC -0.0390 [-0.0470, -0.0310]; hard AUC (2 vs 1) -0.0244 [-0.0337, -0.0151]; AP -0.0103 [-0.0211, -0.0002]
- GZ-P: pooled AUC +0.1870 [+0.1760, +0.1980]; hard AUC (2 vs 1) +0.1804 [+0.1677, +0.1929]; AP +0.2324 [+0.2184, +0.2475]
- X-S: pooled AUC +0.1473 [+0.1368, +0.1578]; hard AUC (2 vs 1) +0.1564 [+0.1449, +0.1678]; AP +0.2258 [+0.2120, +0.2406]

## Checks

- Smoke (integrity only, validation subset): {"finite": true, "length_equals_stored": true, "not_constant_within_query": true, "selected_w_in_grid": true, "pass": true}
- esm_timing: {"model": "facebook/esm2_t30_150M_UR50D", "revision": "a695f6045e2e32885fa60af20c13cb35398ce30c", "proteins": 15155, "sequences_found": 15155, "n_truncated_1022": 1945, "sample_seconds": 59.3, "projected_hours": 1.25, "limit_hours": 2.0, "pass": true, "device": "mps"}
- embeddings proteins: device check {"device": "mps", "n": 64, "min_cosine": 0.9999998807907104, "pass": true}, encoder {"max_residues": 1022, "pooling": "mean of last hidden layer over residues (BOS/EOS/pad excluded)", "token_budget": 8192}
- Reruns: []
