# Okapi BM25 (k1 0.9, b 0.4) on protein views — goppi_huri

**POST HOC: reviewer-requested baseline comparison, not preregistered; descriptive, uncorrected**

- Domain: proteins (GO/PPI); ontology: GO biological process (exact pruned term Jaccard φ = X)
- Fusion: AZ-X: per-anchor z, w ∈ {0,…,1} by validation global pooled AUC (ties → smaller w); HuRI uses the cohort-A validation weight
- Bootstrap: query-level (anchors), B = 2000, the paper's seeds and draw positions
- Score: BM25 (query = anchor view, document = partner view; IDF and avgdl over the 15,155 per-protein views)
- Command: `PYTHONHASHSEED=0 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 .venv/bin/python scripts/m3_baselines/goppi_run.py --baseline bm25`
- Seeds: bootstrap rng {"A": [31415, 1], "Bclean": [31415, 2], "huri": [31415, 3]}, B = 2000
- Queries: 768

## Metrics (test, mean over queries; Δ = fused − text, 95% CI)

| metric | text only | fused | Δ [95% CI] | p | n | CI excludes 0 | text − MPNet zero-shot [95% CI] | Δ − Δ(MPNet) [95% CI] |
|---|---|---|---|---|---|---|---|---|
| pooled AUC | 0.5636 | 0.5622 | -0.0014 [-0.0046, +0.0024] | 0.4308 | 768 | no | -0.0167 [-0.0341, +0.0017] | -0.0008 [-0.0034, +0.0020] |
| hard AUC (2 vs 1) | 0.4829 | 0.4660 | -0.0170 [-0.0282, -0.0057] | 0.0040 | 395 | yes | +0.0527 [+0.0189, +0.0834] | -0.0080 [-0.0183, +0.0034] |
| easy AUC (2 vs 0) | 0.5741 | 0.5748 | +0.0006 [-0.0025, +0.0043] | 0.7136 | 768 | no | -0.0222 [-0.0402, -0.0030] | +0.0001 [-0.0024, +0.0029] |
| weak-vs-none AUC (1 vs 0) | 0.6308 | 0.6407 | +0.0099 [+0.0035, +0.0168] | 0.0020 | 395 | yes | -0.0597 [-0.0806, -0.0381] | +0.0066 [+0.0008, +0.0128] |
| AP | 0.3261 | 0.3242 | -0.0019 [-0.0085, +0.0049] | 0.6037 | 768 | no | -0.0120 [-0.0281, +0.0038] | -0.0010 [-0.0076, +0.0056] |
| MRR | 0.3976 | 0.3953 | -0.0023 [-0.0152, +0.0105] | 0.7056 | 768 | no | -0.0125 [-0.0337, +0.0090] | -0.0011 [-0.0130, +0.0107] |
| nDCG@10 | 0.4187 | 0.4202 | +0.0015 [-0.0038, +0.0068] | 0.5727 | 768 | no | -0.0291 [-0.0440, -0.0132] | +0.0026 [-0.0023, +0.0075] |
| P@10 | 0.1496 | 0.1499 | +0.0003 [-0.0014, +0.0020] | 0.8116 | 768 | no | -0.0103 [-0.0167, -0.0035] | +0.0014 [-0.0005, +0.0034] |

MPNet zero-shot reference on the same queries and draws: pooled AUC text 0.5803, Δ -0.0006 [-0.0040, +0.0033]; hard AUC (2 vs 1) text 0.4303, Δ -0.0089 [-0.0202, +0.0021]; AP text 0.3382, Δ -0.0009 [-0.0085, +0.0063]; nDCG@10 text 0.4478, Δ -0.0011 [-0.0063, +0.0041]

## Reading rule and strength tier (fixed before running)

- pooled AUC: **vanishes**
- AP: **vanishes**
- hard AUC (2 vs 1): **harms**
- Strength tier: **not stronger** (trained MPNet head text pooled AUC reference 0.5750)

## Selected fusion weights (validation only)

- huri/all (weights from A validation): {"AZ-X": 0.5, "AZ-S": 0.0, "GZ-P": 0.4}

## Controls (Δ, 95% CI)

- AZ-S: pooled AUC +0.0000 [+0.0000, +0.0000]; hard AUC (2 vs 1) +0.0000 [+0.0000, +0.0000]; AP +0.0000 [+0.0000, +0.0000]
- AZX-GZP: pooled AUC -0.0099 [-0.0201, -0.0001]; hard AUC (2 vs 1) +0.0165 [-0.0037, +0.0372]; AP -0.0114 [-0.0211, -0.0016]
- GZ-P: pooled AUC +0.0085 [-0.0015, +0.0193]; hard AUC (2 vs 1) -0.0334 [-0.0551, -0.0111]; AP +0.0096 [-0.0001, +0.0193]
- X-S: pooled AUC -0.0014 [-0.0046, +0.0024]; hard AUC (2 vs 1) -0.0170 [-0.0282, -0.0057]; AP -0.0019 [-0.0085, +0.0049]

## Checks

- Smoke (integrity only, validation subset): {"finite": true, "length_equals_stored": true, "not_constant_within_query": true, "selected_w_in_grid": true, "pass": true}
- embeddings proteins: device check null, encoder null
- Reruns: []
