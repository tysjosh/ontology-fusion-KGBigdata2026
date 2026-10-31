# Okapi BM25 (k1 0.9, b 0.4) on protein views — goppi_disjoint

**POST HOC: reviewer-requested baseline comparison, not preregistered; descriptive, uncorrected**

- Domain: proteins (GO/PPI); ontology: GO biological process (exact pruned term Jaccard φ = X)
- Fusion: AZ-X: per-anchor z, w ∈ {0,…,1} by validation global pooled AUC (ties → smaller w)
- Bootstrap: query-level (anchors), B = 2000, the paper's seeds and draw positions
- Score: BM25 (query = anchor view, document = partner view; IDF and avgdl over the 15,155 per-protein views)
- Command: `PYTHONHASHSEED=0 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 .venv/bin/python scripts/m3_baselines/goppi_run.py --baseline bm25`
- Seeds: bootstrap rng {"A": [31415, 1], "Bclean": [31415, 2], "huri": [31415, 3]}, B = 2000
- Queries: 4942

## Metrics (test, mean over queries; Δ = fused − text, 95% CI)

| metric | text only | fused | Δ [95% CI] | p | n | CI excludes 0 | text − MPNet zero-shot [95% CI] | Δ − Δ(MPNet) [95% CI] |
|---|---|---|---|---|---|---|---|---|
| pooled AUC | 0.8317 | 0.8573 | +0.0256 [+0.0211, +0.0302] | 0.0010 | 2691 | yes | -0.0173 [-0.0239, -0.0105] | +0.0035 [+0.0002, +0.0068] |
| hard AUC (2 vs 1) | 0.7862 | 0.8141 | +0.0279 [+0.0220, +0.0338] | 0.0010 | 2669 | yes | -0.0138 [-0.0217, -0.0057] | +0.0030 [-0.0018, +0.0079] |
| easy AUC (2 vs 0) | 0.8727 | 0.8964 | +0.0237 [+0.0195, +0.0280] | 0.0010 | 2691 | yes | -0.0229 [-0.0298, -0.0161] | +0.0054 [+0.0020, +0.0089] |
| weak-vs-none AUC (1 vs 0) | 0.6705 | 0.6819 | +0.0114 [+0.0098, +0.0129] | 0.0010 | 4887 | yes | -0.0379 [-0.0428, -0.0330] | +0.0032 [+0.0019, +0.0044] |
| AP | 0.6662 | 0.7007 | +0.0345 [+0.0257, +0.0433] | 0.0010 | 2691 | yes | -0.0062 [-0.0148, +0.0026] | -0.0009 [-0.0081, +0.0057] |
| MRR | 0.7091 | 0.7425 | +0.0335 [+0.0241, +0.0434] | 0.0010 | 2691 | yes | -0.0055 [-0.0152, +0.0046] | -0.0005 [-0.0088, +0.0076] |
| nDCG@10 | 0.7572 | 0.7731 | +0.0159 [+0.0137, +0.0181] | 0.0010 | 4909 | yes | -0.0205 [-0.0242, -0.0168] | +0.0022 [+0.0004, +0.0039] |
| P@10 | 0.0794 | 0.0816 | +0.0022 [+0.0017, +0.0027] | 0.0010 | 4942 | yes | -0.0022 [-0.0031, -0.0013] | +0.0005 [-0.0000, +0.0010] |

MPNet zero-shot reference on the same queries and draws: pooled AUC text 0.8490, Δ +0.0221 [+0.0183, +0.0259]; hard AUC (2 vs 1) text 0.8000, Δ +0.0249 [+0.0197, +0.0302]; AP text 0.6724, Δ +0.0354 [+0.0269, +0.0442]; nDCG@10 text 0.7777, Δ +0.0137 [+0.0117, +0.0159]

## Reading rule and strength tier (fixed before running)

- pooled AUC: **survives**
- AP: **survives**
- hard AUC (2 vs 1): **survives**
- Strength tier: **not stronger** (trained MPNet head text pooled AUC reference 0.8620)

## Selected fusion weights (validation only)

- B/fold_0: {"AZ-X": 0.5, "AZ-S": 0.0, "GZ-P": 0.5}
- B/fold_1: {"AZ-X": 0.5, "AZ-S": 0.0, "GZ-P": 0.4}
- B/fold_2: {"AZ-X": 0.5, "AZ-S": 0.1, "GZ-P": 0.4}
- B/fold_3: {"AZ-X": 0.5, "AZ-S": 0.1, "GZ-P": 0.5}
- B/fold_4: {"AZ-X": 0.6, "AZ-S": 0.1, "GZ-P": 0.5}

## Controls (Δ, 95% CI)

- AZ-S: pooled AUC +0.0002 [-0.0004, +0.0008]; hard AUC (2 vs 1) +0.0002 [-0.0004, +0.0009]; AP -0.0005 [-0.0014, +0.0005]
- AZX-GZP: pooled AUC -0.0089 [-0.0136, -0.0044]; hard AUC (2 vs 1) -0.0026 [-0.0084, +0.0030]; AP -0.0025 [-0.0100, +0.0051]
- GZ-P: pooled AUC +0.0344 [+0.0289, +0.0405]; hard AUC (2 vs 1) +0.0305 [+0.0239, +0.0377]; AP +0.0370 [+0.0288, +0.0459]
- X-S: pooled AUC +0.0254 [+0.0210, +0.0300]; hard AUC (2 vs 1) +0.0277 [+0.0218, +0.0336]; AP +0.0350 [+0.0264, +0.0438]

## Checks

- Smoke (integrity only, validation subset): {"finite": true, "length_equals_stored": true, "not_constant_within_query": true, "selected_w_in_grid": true, "pass": true}
- embeddings proteins: device check null, encoder null
- Reruns: []
