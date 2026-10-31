# ESM-2 150M sequence embedding, zero-shot — goppi_published

**POST HOC: reviewer-requested baseline comparison, not preregistered; descriptive, uncorrected**

- Domain: proteins (GO/PPI); ontology: GO biological process (exact pruned term Jaccard φ = X)
- Fusion: AZ-X: per-anchor z, w ∈ {0,…,1} by validation global pooled AUC (ties → smaller w)
- Bootstrap: query-level (anchors), B = 2000, the paper's seeds and draw positions
- Score: cosine
- Model `facebook/esm2_t30_150M_UR50D` @ `a695f6045e2e32885fa60af20c13cb35398ce30c`
- Command: `PYTHONHASHSEED=0 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 .venv/bin/python scripts/m3_baselines/goppi_run.py --baseline esm2_150m`
- Seeds: bootstrap rng {"A": [31415, 1], "Bclean": [31415, 2], "huri": [31415, 3]}, B = 2000
- Queries: 1396

## Metrics (test, mean over queries; Δ = fused − text, 95% CI)

| metric | text only | fused | Δ [95% CI] | p | n | CI excludes 0 | text − MPNet zero-shot [95% CI] | Δ − Δ(MPNet) [95% CI] |
|---|---|---|---|---|---|---|---|---|
| pooled AUC | 0.6317 | 0.7980 | +0.1663 [+0.1470, +0.1860] | 0.0010 | 735 | yes | -0.1980 [-0.2219, -0.1735] | +0.1368 [+0.1183, +0.1558] |
| hard AUC (2 vs 1) | 0.5886 | 0.7590 | +0.1704 [+0.1476, +0.1935] | 0.0010 | 729 | yes | -0.1867 [-0.2135, -0.1590] | +0.1352 [+0.1133, +0.1567] |
| easy AUC (2 vs 0) | 0.6712 | 0.8322 | +0.1610 [+0.1427, +0.1800] | 0.0010 | 735 | yes | -0.2059 [-0.2313, -0.1809] | +0.1381 [+0.1201, +0.1573] |
| weak-vs-none AUC (1 vs 0) | 0.6008 | 0.6305 | +0.0296 [+0.0256, +0.0337] | 0.0010 | 1381 | yes | -0.0999 [-0.1110, -0.0883] | +0.0247 [+0.0210, +0.0284] |
| AP | 0.3886 | 0.6197 | +0.2311 [+0.2041, +0.2574] | 0.0010 | 735 | yes | -0.2570 [-0.2848, -0.2270] | +0.1835 [+0.1579, +0.2080] |
| MRR | 0.4298 | 0.6715 | +0.2417 [+0.2107, +0.2723] | 0.0010 | 735 | yes | -0.2621 [-0.2943, -0.2288] | +0.1992 [+0.1714, +0.2284] |
| nDCG@10 | 0.6446 | 0.7218 | +0.0772 [+0.0698, +0.0847] | 0.0010 | 1387 | yes | -0.1237 [-0.1348, -0.1125] | +0.0624 [+0.0553, +0.0696] |
| P@10 | 0.0606 | 0.0713 | +0.0107 [+0.0088, +0.0128] | 0.0010 | 1396 | yes | -0.0141 [-0.0170, -0.0112] | +0.0087 [+0.0067, +0.0108] |

MPNet zero-shot reference on the same queries and draws: pooled AUC text 0.8297, Δ +0.0295 [+0.0214, +0.0376]; hard AUC (2 vs 1) text 0.7753, Δ +0.0352 [+0.0242, +0.0464]; AP text 0.6456, Δ +0.0476 [+0.0319, +0.0640]; nDCG@10 text 0.7683, Δ +0.0148 [+0.0111, +0.0185]

## Reading rule and strength tier (fixed before running)

- pooled AUC: **survives**
- AP: **survives**
- hard AUC (2 vs 1): **survives**
- Strength tier: **not stronger** (trained MPNet head text pooled AUC reference 0.8410)

## Selected fusion weights (validation only)

- A/all: {"AZ-X": 0.9, "AZ-S": 0.0, "GZ-P": 0.7}

## Controls (Δ, 95% CI)

- AZ-S: pooled AUC +0.0000 [+0.0000, +0.0000]; hard AUC (2 vs 1) +0.0000 [+0.0000, +0.0000]; AP +0.0000 [+0.0000, +0.0000]
- AZX-GZP: pooled AUC -0.0142 [-0.0278, -0.0003]; hard AUC (2 vs 1) +0.0045 [-0.0108, +0.0208]; AP +0.0130 [-0.0072, +0.0333]
- GZ-P: pooled AUC +0.1805 [+0.1605, +0.2006]; hard AUC (2 vs 1) +0.1659 [+0.1425, +0.1892]; AP +0.2181 [+0.1908, +0.2454]
- X-S: pooled AUC +0.1663 [+0.1470, +0.1860]; hard AUC (2 vs 1) +0.1704 [+0.1476, +0.1935]; AP +0.2311 [+0.2041, +0.2574]

## Checks

- Smoke (integrity only, validation subset): {"finite": true, "length_equals_stored": true, "not_constant_within_query": true, "selected_w_in_grid": true, "pass": true}
- esm_timing: {"model": "facebook/esm2_t30_150M_UR50D", "revision": "a695f6045e2e32885fa60af20c13cb35398ce30c", "proteins": 15155, "sequences_found": 15155, "n_truncated_1022": 1945, "sample_seconds": 59.3, "projected_hours": 1.25, "limit_hours": 2.0, "pass": true, "device": "mps"}
- embeddings proteins: device check {"device": "mps", "n": 64, "min_cosine": 0.9999998807907104, "pass": true}, encoder {"max_residues": 1022, "pooling": "mean of last hidden layer over residues (BOS/EOS/pad excluded)", "token_budget": 8192}
- Reruns: []
